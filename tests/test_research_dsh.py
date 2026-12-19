"""DSH production adapter boundaries, without billable model requests."""
import ast
from copy import deepcopy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import research_harness as harness
from scripts import research_dsh as dsh
from scripts.research_exchange import _strict_json


# The existing shared artifact fixture remains the sole report/audit builder;
# this wrapper adds only the native DSH CLI protocol. The source can be supplied
# by consumer tests after applying their existing valuation substitutions.
FAKE_DSH_CLI = r'''#!/usr/bin/env python3
import io,json,os,sys
from contextlib import redirect_stdout
from pathlib import Path
args=sys.argv[1:]
if '--help' in args:
 print('  --profile <name>\n  --patch <file>\n  --json')
 sys.exit(0)
folder=Path(args[args.index('--patch')+1]).parent
rows=json.loads((folder/'dsh-runtime.patch.json').read_text())
delivery=next(row['config']['personaPrefix'] for row in rows if row.get('id')=='system-prompt')
sys.argv=[sys.argv[0],'-p','--json-schema',(folder/'receipt-schema.json').read_text(),'--append-system-prompt',delivery]
source=__LEGACY_SOURCE_REPR__
capture=io.StringIO()
with redirect_stdout(capture):
 exec(compile(source,'offline-shared-artifact-fixture','exec'),{'__name__':'__main__'})
result=json.loads(capture.getvalue().strip().splitlines()[-1])
success=result.get('subtype')=='success' and result.get('is_error') is False
session='session-offline-dsh'
events=[{'type':'session','sessionId':session,'cwd':str(Path.cwd())},
 {'type':'status','phase':'turn_start','turn':1},
 {'type':'status','phase':'turn_end','turn':1,'reason':{'kind':'completed' if success else 'error'}},
 {'type':'final','text':json.dumps(result.get('structured_output',{}))}]
for event in events: print(json.dumps(event))
persist=folder/'dsh-sessions'/'offline-namespace'/session/'session.v4.jsonl'
persist.parent.mkdir(parents=True,exist_ok=True)
persist.write_text(json.dumps({'type':'session','version':4,'id':session,'cwd':str(Path.cwd())})+'\n'+json.dumps({'type':'request/header','data':{'header':{'config':{'model':'offline-dsh-observed'}}}})+'\n')
sys.exit(0 if success else 1)
'''


def build_fake_dsh_cli(legacy_source=None):
    if legacy_source is None:
        tree = ast.parse((ROOT / 'tests/test_research_runner.py').read_text())
        node = next(node for node in tree.body if isinstance(node, ast.Assign)
                    and any(isinstance(name, ast.Name) and name.id == 'FAKE_CLI' for name in node.targets))
        value = node.value.func.value if isinstance(node.value, ast.Call) else node.value
        legacy_source = ast.literal_eval(value).replace('__RESEARCH_TEST_ROOT__', str(ROOT))
    return FAKE_DSH_CLI.replace('__LEGACY_SOURCE_REPR__', repr(legacy_source))


def profile():
    return dict(profile_id='dsh-production', revision=1, producer='dsh', harness='dsh-cli',
                models=dict(main=dict(model='deepseek-flash', effort='high'),
                            subagent=dict(model='deepseek-flash')))


def neon_profile():
    item = profile()
    for role in item['models'].values():
        role['model'] = 'gemini-4-neon'
    item['tools'] = dict(search='deepseek-search-api', fetch='http')
    return item


def encode(value):
    return (json.dumps(value, ensure_ascii=False, allow_nan=False) + '\n').encode()


def write_new(path, raw):
    path.write_bytes(raw)


class ResearchDSHTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.folder = self.root / 'execution'
        self.folder.mkdir()
        (self.folder / 'receipt-schema.json').write_text('{"type":"object"}')
        self.adapter = harness.get_adapter('dsh-cli')
        self.context = harness.LaunchContext(self.folder, self.root, 'dsh', {}, 'frozen delivery')
        self.adapter.command('/local/dsh', self.context, profile())
        self.receipt = {'status': 'completed', 'generator': 'dsh'}

    def events(self, rows):
        (self.folder / 'events.jsonl').write_text(''.join(json.dumps(row) + '\n' for row in rows))

    def success(self):
        return [dict(type='session', sessionId='session-test', cwd=str(self.root)),
                dict(type='status', phase='turn_start', turn=1),
                dict(type='status', phase='turn_end', turn=1, reason=dict(kind='completed')),
                dict(type='final', text=json.dumps(self.receipt))]

    def parse(self):
        return self.adapter.receipt(self.folder, _strict_json, write_new, encode)

    def test_registry_and_legacy_defaults(self):
        self.assertEqual(harness.default_harness('claude'), 'claude-code-cli')
        self.assertEqual(harness.default_harness('dsh'), 'dsh-cli')
        self.assertEqual(self.adapter.producer, 'dsh')

    def test_profile_keeps_model_flexibility_and_explicit_capabilities(self):
        value = profile()
        value['models']['main'].update(model='deepseek-pro', effort='max')
        value['models']['subagent']['model'] = 'deepseek-flash'
        self.adapter.validate_profile(value)
        for role, key, value in (('main', 'effort', 'medium'), ('main', 'model', None),
                                 ('subagent', 'model', None)):
            item = profile()
            item['models'][role][key] = value
            with self.subTest(role=role, key=key), self.assertRaises(ValueError):
                self.adapter.validate_profile(item)

    def test_launch_homes_and_official_routes_are_per_attempt(self):
        original = {'DEEPSEEK_API_KEY': 'unit-test-placeholder', 'DSH_HOME': '/shared/home',
                    'DEEPSEEK_BASE_URL': 'https://untrusted.invalid', 'DSH_PERMISSION_MODE': 'danger-full-access'}
        env = self.adapter.launch_environment(original, profile(), self.context)
        self.assertEqual(env['DEEPSEEK_BASE_URL'], dsh.BASE_URL)
        self.assertEqual(env['DEEPSEEK_SEARCH_BASE_URL'], dsh.SEARCH_URL)
        self.assertNotIn('DSH_PERMISSION_MODE', env)
        for name in ('HOME', 'DSH_HOME', 'DSH_AGENTS_HOME', 'XDG_CONFIG_HOME'):
            self.assertTrue(Path(env[name]).is_relative_to(self.folder.resolve()))
        self.assertEqual(original['DSH_HOME'], '/shared/home')
        self.assertEqual(env['DSH_TELEMETRY_DISABLED'], '1')

    def test_neon_is_explicit_for_both_roles_and_requires_the_environment_key(self):
        item = neon_profile()
        self.adapter.validate_profile(item)
        for role in ('main', 'subagent'):
            mixed = deepcopy(item)
            mixed['models'][role]['model'] = 'deepseek-flash'
            with self.assertRaises(ValueError):
                self.adapter.validate_profile(mixed)
        legacy = {'DEEPSEEK_API_KEY': 'test-search-only'}
        with self.assertRaisesRegex(ValueError, 'GEMINI_API_KEY'):
            self.adapter.environment(legacy, item)
        ambient = dict(legacy, GEMINI_API_KEY='test-neon-only', DSH_NEON_RESEARCH='1',
                       DSH_NEON_ONLY_IF_CONNECTED='1')
        flash = self.adapter.environment(ambient, profile())
        for key in ('GEMINI_API_KEY', 'DSH_NEON_RESEARCH', 'DSH_NEON_ONLY_IF_CONNECTED'):
            self.assertNotIn(key, flash)
            self.assertIn(key, ambient)
        env = self.adapter.launch_environment(dict(legacy, GEMINI_API_KEY='test-neon-only'), item, self.context)
        self.assertEqual(env['DSH_NEON_RESEARCH'], '1')
        self.assertEqual(env['GEMINI_API_KEY'], 'test-neon-only')
        self.assertEqual(env['DEEPSEEK_API_KEY'], 'test-search-only')
        self.assertEqual(Path(env['HOME']), self.folder.resolve() / 'dsh-private-home')

    def test_neon_launch_preserves_search_and_verifies_actual_model_and_plugin(self):
        self.folder = self.root / 'neon'
        self.folder.mkdir()
        (self.folder / 'receipt-schema.json').write_text('{"type":"object"}')
        context = harness.LaunchContext(self.folder, self.root, 'dsh', {}, 'delivery')
        with patch.object(dsh, '_neon_sources', return_value={'provider.mjs': b'provider', 'network.py': b'net'}):
            self.adapter.command('/local/dsh', context, neon_profile())
        patch_raw = (self.folder / 'dsh-runtime.patch.json').read_text()
        rows = {r['id']: r['config'] for r in json.loads(patch_raw) if 'config' in r}
        for actual in (rows['agent-default-model'], rows['tool-subagent']['agentOptions'],
                       rows['tool-subagent-fork']['agentOptions']):
            self.assertEqual((actual['provider'], actual['model'], actual['reasoningEffort']),
                             ('google-neon', 'gemini-4-neon', 'high'))
        self.assertIn((self.folder.resolve() / 'dsh-neon/provider.mjs').as_uri(), patch_raw)
        self.assertEqual(rows['web']['searchProvider'], 'deepseek-search-api')
        self.assertEqual(rows['web-search-deepseek']['model'], 'deepseek-flash')
        self.events(self.success())
        session = self.folder / 'dsh-sessions/session-test/session.v4.jsonl'
        session.parent.mkdir(parents=True)
        def persist(*configs):
            header = dict(type='session', id='session-test', cwd=str(self.root))
            session.write_bytes(encode(header) + b''.join(encode(dict(type='request/header',
                                data=dict(header=dict(config=c)))) for c in configs))
        expected = dict(model='gemini-4-neon', provider='google-neon', reasoningEffort='high')
        for change in (dict(model='deepseek-flash'), dict(provider='other'), dict(reasoningEffort='low')):
            persist(expected, dict(expected, **change))
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, 'request header'):
                self.parse()
        persist(expected, expected)
        self.assertEqual(self.parse(), self.receipt)
        (self.folder / 'dsh-neon/network.py').write_text('edited')
        with self.assertRaisesRegex(ValueError, 'Neon runtime changed'):
            self.parse()

    def test_explicit_web_providers_are_frozen_and_legacy_patch_is_unchanged(self):
        from scripts import research_runtime
        legacy_rows = json.loads((self.folder / 'dsh-runtime.patch.json').read_text())
        self.assertNotIn('web', {row.get('id') for row in legacy_rows})
        item = profile()
        item['tools'] = dict(search='deepseek-search-api', fetch='http')
        frozen = research_runtime._validate_profile(item)
        item['tools']['search'] = 'deepseek-official'
        self.assertEqual(frozen['tools']['search'], 'deepseek-search-api')
        folder = self.root / 'candidate'; folder.mkdir()
        (folder / 'receipt-schema.json').write_text('{"type":"object"}')
        context = harness.LaunchContext(folder, self.root, 'dsh', {}, 'delivery')
        self.adapter.command('/local/dsh', context, frozen)
        rows = json.loads((folder / 'dsh-runtime.patch.json').read_text())
        self.assertEqual(next(r['config'] for r in rows if r.get('id') == 'web'),
                         dict(searchProvider='deepseek-search-api', fetchProvider='http'))
        for invalid in ({'search': 'deepseek-search-api'}, {'search': 'unknown', 'fetch': 'http'},
                        {'search': 'deepseek-search-api', 'fetch': 'http', 'api_key': 'PRIVATE'}, None):
            bad = profile(); bad['tools'] = invalid
            with self.subTest(invalid=invalid), self.assertRaises(ValueError) as caught:
                research_runtime._validate_profile(bad)
            self.assertNotIn('PRIVATE', str(caught.exception))
        other = research_runtime.default_profile('codex'); other['tools'] = frozen['tools']
        with self.assertRaises(ValueError):
            research_runtime._validate_profile(other)

    def test_aktools_is_opt_in_pinned_and_optional_at_mcp_startup(self):
        item = profile()
        item['tools'] = dict(search='deepseek-search-api', fetch='http', aktools='aktools-0.1.4-r1')
        folder = self.root / 'aktools'; folder.mkdir()
        (folder / 'receipt-schema.json').write_text('{"type":"object"}')
        context = harness.LaunchContext(folder, self.root, 'dsh', {}, 'delivery')
        with patch.object(dsh, '_aktools_runtime', return_value=('/locked/python', 'a' * 64)):
            self.adapter.command('/local/dsh', context, item)
        rows = json.loads((folder / 'dsh-runtime.patch.json').read_text())
        inserted = [entry for row in rows for entry in row.get('insert', [])]
        mcp = next(r['config'] for r in inserted if r['id'] == 'research-mcp-aktools')
        self.assertEqual(mcp['command'], '/locked/python')
        self.assertEqual(mcp['args'], ['-I', '-B', '-m', 'aktools.mcp_server'])
        self.assertFalse(mcp['failOnStartupError'])
        self.assertEqual(Path(mcp['cwd']), (folder/'dsh-aktools').resolve())
        self.assertEqual(mcp['toolCallTimeoutMs'], 90000)
        self.assertEqual(set(mcp['env']), {'AKTOOLS_TIMEOUT', 'AKTOOLS_CACHE_TTL', 'PYTHONUNBUFFERED'})
        self.assertIn('total_rows/offset/returned_rows/truncated', (folder/'dsh-delivery-instruction.txt').read_text())
        metadata = json.loads((folder/'dsh-runtime.json').read_text())
        self.assertEqual(metadata['aktools_lock_sha256'], 'a' * 64)
        item['tools']['aktools'] = 'latest'
        with self.assertRaises(ValueError):
            self.adapter.validate_profile(item)

    def test_tushare_is_opt_in_and_binds_the_nonsecret_bridge(self):
        item = profile()
        item['tools'] = dict(search='deepseek-search-api', fetch='http', tushare=dsh.TUSHARE_MCP_VERSION)
        legacy_patch = (self.folder / 'dsh-runtime.patch.json').read_text()
        self.assertNotIn('tushareMcp', legacy_patch)
        folder = self.root / 'tushare'
        folder.mkdir()
        (folder / 'receipt-schema.json').write_text('{"type":"object"}')
        context = harness.LaunchContext(folder, self.root, 'dsh', {}, 'delivery')
        with patch.dict(os.environ, {'TUSHARE_TOKEN': 'private-mcp-fixture'}):
            with patch.object(dsh, '_aktools_runtime', return_value=('/locked/python', 'a' * 64)):
                self.adapter.command('/local/dsh', context, item)
        raw = (folder / 'dsh-runtime.patch.json').read_text()
        self.assertNotIn('private-mcp-fixture', raw)
        config = next(entry['config'] for row in json.loads(raw) for entry in row.get('insert', [])
                      if entry['id'] == 'research-mcp-tushare')
        self.assertEqual(config['serverName'], 'tushareMcp')
        self.assertIn('TUSHARE_TOKEN', config['env'])
        self.assertFalse(config['failOnStartupError'])
        self.assertEqual(Path(config['args'][-1]), folder.resolve() / dsh.TUSHARE_MCP_SCRIPT)
        (folder / dsh.TUSHARE_MCP_SCRIPT).write_text('changed')
        with self.assertRaisesRegex(ValueError, 'Tushare MCP runtime changed'):
            self.adapter.receipt(folder, _strict_json, write_new, encode)
        item['tools']['tushare'] = 'https://untrusted.invalid'
        with self.assertRaises(ValueError):
            self.adapter.validate_profile(item)

    def test_missing_or_drifted_aktools_installation_fails_closed(self):
        with self.assertRaisesRegex(ValueError, 'missing or differs'):
            dsh._aktools_runtime(self.root)
        (self.root/'config').mkdir()
        (self.root/'config/dsh_aktools-0.1.4-r1.lock.json').write_text(json.dumps(
            dict(python='3.11', packages={'aktools': '0.1.4'}, source_sha256={})))
        result = subprocess.CompletedProcess([], 0, json.dumps(dict(python='3.11', packages={'aktools': '9'}, source_sha256={})), '')
        with patch.object(dsh.subprocess, 'run', return_value=result), self.assertRaisesRegex(ValueError, 'missing or differs'):
            dsh._aktools_runtime(self.root)

    def test_data_health_is_opt_in_frozen_and_tamper_checked(self):
        old_patch = (self.folder / 'dsh-runtime.patch.json').read_bytes()
        item = profile()
        item['tools'] = dict(search='deepseek-search-api', fetch='http', data_health='data-health-v1')
        folder = self.root / 'health'; folder.mkdir()
        (folder / 'receipt-schema.json').write_text(json.dumps(
            {'properties': {'valuation_date': {'enum': ['2026-11-08']}}}))
        context = harness.LaunchContext(folder, self.root, 'dsh', {}, 'delivery')
        self.adapter.command('/local/dsh', context, item)
        rows = json.loads((folder / 'dsh-runtime.patch.json').read_text())
        inserted = [entry for row in rows for entry in row.get('insert', [])]
        health = next(r for r in inserted if r['id'] == 'research-data-health')
        self.assertEqual(health['config']['asOf'], '2026-11-08')
        self.assertEqual(Path(health['config']['directory']), (folder / 'data-health').resolve())
        self.assertEqual((folder / 'dsh-data-health.mjs').read_bytes(), dsh._data_health_source())
        self.adapter.command('/local/dsh', context, item)  # Exact repeat is idempotent.
        self.assertEqual((self.folder / 'dsh-runtime.patch.json').read_bytes(), old_patch)
        self.assertFalse((self.folder / 'dsh-data-health.mjs').exists())
        (folder / 'events.jsonl').write_text(''.join(json.dumps(row) + '\n' for row in self.success()))
        self.assertEqual(self.adapter.receipt(folder, _strict_json, write_new, encode), self.receipt)
        (folder / 'dsh-data-health.mjs').write_text('tampered')
        with self.assertRaisesRegex(ValueError, 'data health runtime changed'):
            self.adapter.receipt(folder, _strict_json, write_new, encode)
        for value in (None, 'latest', {'command': 'bad'}):
            item['tools']['data_health'] = value
            with self.assertRaises(ValueError):
                self.adapter.validate_profile(item)

    def test_data_health_requires_frozen_valid_date(self):
        item = profile()
        item['tools'] = dict(search='deepseek-search-api', fetch='http', data_health='data-health-v1')
        for i, dates in enumerate((None, ['2026-02-30'], ['2026-11-07', '2026-11-08'])):
            folder = self.root / f'bad-date-{i}'; folder.mkdir()
            (folder / 'receipt-schema.json').write_text(json.dumps({'properties': {'valuation_date': {'enum': dates}}}))
            with self.assertRaises(ValueError):
                self.adapter.command('/local/dsh', harness.LaunchContext(folder, self.root, 'dsh', {}, 'delivery'), item)

    def test_evidence_recovery_freezes_both_sources_and_preserves_legacy_profile(self):
        old_patch = (self.folder / 'dsh-runtime.patch.json').read_bytes()
        item = profile()
        item['tools'] = dict(search='deepseek-search-api', fetch='http', data_health='data-health-v1',
                             evidence_recovery='evidence-recovery-v1')
        folder = self.root / 'recovery'; folder.mkdir()
        (folder / 'receipt-schema.json').write_text(json.dumps({'properties': {'valuation_date': {'enum': ['2026-11-08']}}}))
        context = harness.LaunchContext(folder, self.root, 'dsh', {}, 'delivery')
        self.adapter.command('/local/dsh', context, item)
        self.adapter.command('/local/dsh', context, item)
        rows = json.loads((folder / 'dsh-runtime.patch.json').read_text())
        inserted = [entry for row in rows for entry in row.get('insert', [])]
        plugin = next(r for r in inserted if r['id'] == 'research-evidence-recovery')
        self.assertEqual(Path(plugin['config']['directory']), (folder / 'evidence-recovery').resolve())
        self.assertEqual(plugin['config']['asOf'], '2026-11-08')
        self.assertEqual(Path(plugin['config']['worker']), (folder / 'dsh-document-recovery.py').resolve())
        (folder / 'events.jsonl').write_text(''.join(json.dumps(row) + '\n' for row in self.success()))
        self.assertEqual(self.adapter.receipt(folder, _strict_json, write_new, encode), self.receipt)
        for name, original in dsh._evidence_recovery_sources().items():
            self.assertEqual((folder / name).read_bytes(), original)
            (folder / name).write_text('tampered')
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, 'evidence recovery runtime changed'):
                self.adapter.receipt(folder, _strict_json, write_new, encode)
            (folder / name).write_bytes(original)
        self.assertEqual((self.folder / 'dsh-runtime.patch.json').read_bytes(), old_patch)
        self.assertFalse((self.folder / 'evidence-recovery').exists())

    def test_evidence_recovery_rejects_unknown_versions_and_requires_health(self):
        for value, health in [('latest', 'data-health-v1'), (None, 'data-health-v1'), ('evidence-recovery-v1', None)]:
            item = profile()
            item['tools'] = dict(search='deepseek-search-api', fetch='http', evidence_recovery=value)
            if health:
                item['tools']['data_health'] = health
            with self.subTest(value=value, health=health), self.assertRaises(ValueError):
                self.adapter.validate_profile(item)

    def test_evidence_context_freezes_source_and_runs_audit_on_final_report(self):
        item = profile()
        item['tools'] = dict(search='deepseek-search-api', fetch='http', data_health='data-health-v1',
            evidence_recovery='evidence-recovery-v1', evidence_context='evidence-context-v1')
        folder = self.root / 'context'; folder.mkdir()
        (folder / 'receipt-schema.json').write_text(json.dumps({'properties': {'valuation_date': {'enum': ['2026-11-08']}}}))
        self.adapter.command('/local/dsh', harness.LaunchContext(folder, self.root, 'dsh', {}, 'delivery'), item)
        self.assertEqual((folder / 'dsh-evidence-context.mjs').read_bytes(), dsh._evidence_context_source())
        self.assertFalse((self.folder / 'dsh-evidence-context.mjs').exists())
        (folder / 'events.jsonl').write_text(''.join(json.dumps(row) + '\n' for row in self.success()))
        self.assertEqual(self.adapter.receipt(folder, _strict_json, write_new, encode), self.receipt)
        self.assertEqual(self.adapter.evidence_citation_audit(folder, b'# No registered evidence')['status'], 'not_exercised')
        bad = self.adapter.evidence_citation_audit(folder, b'<!-- evidence-cite:invented -->')
        self.assertEqual(bad['status'], 'failed')
        self.assertEqual(bad['issues'][0]['code'], 'unknown_citation')
        (folder / 'dsh-evidence-context.mjs').write_text('tampered')
        with self.assertRaisesRegex(ValueError, 'context runtime changed'):
            self.adapter.evidence_citation_audit(folder, b'# report')
        with self.assertRaisesRegex(ValueError, 'context runtime changed'):
            self.adapter.receipt(folder, _strict_json, write_new, encode)

    def test_evidence_context_requires_known_version_and_recovery(self):
        for version, recovery in [('latest', 'evidence-recovery-v1'), (None, 'evidence-recovery-v1'), ('evidence-context-v1', None)]:
            item = profile()
            item['tools'] = dict(search='deepseek-search-api', fetch='http', data_health='data-health-v1', evidence_context=version)
            if recovery:
                item['tools']['evidence_recovery'] = recovery
            with self.subTest(version=version, recovery=recovery), self.assertRaises(ValueError):
                self.adapter.validate_profile(item)

    def test_fallback_key_requires_exact_official_cc_provider(self):
        cc = self.root / '.claude'
        cc.mkdir()
        settings = cc / 'settings.json'
        value = {'env': {'ANTHROPIC_BASE_URL': dsh.BASE_URL, 'ANTHROPIC_AUTH_TOKEN': 'unit-fallback'}}
        settings.write_text(json.dumps(value))
        with patch.object(dsh.Path, 'home', return_value=self.root):
            self.assertEqual(dsh._key({}), 'unit-fallback')
            self.assertEqual(dsh._key({'DEEPSEEK_API_KEY': 'unit-direct'}), 'unit-direct')
            with self.assertRaises(ValueError):
                dsh._key({'ANTHROPIC_BASE_URL': 'https://different.invalid'})
            for url in ('https://api.deepseek.com/anthropic/', 'https://api.deepseek.com.evil/anthropic',
                        'https://api.anthropic.com', None):
                value['env']['ANTHROPIC_BASE_URL'] = url
                settings.write_text(json.dumps(value))
                with self.subTest(url=url), self.assertRaises(ValueError):
                    dsh._key({})

    def test_patch_has_native_mcp_sandbox_and_only_nonsecret_key_reference(self):
        folder = self.root / 'with-mcp'
        folder.mkdir()
        (folder / 'receipt-schema.json').write_text('{"type":"object"}')
        context = harness.LaunchContext(folder, self.root, 'dsh',
            {'jev_research': {'command': '/trusted/python', 'args': ['serve', '--config', '/public/path']}}, 'delivery')
        self.adapter.command('/local/dsh', context, profile())
        rows = json.loads((folder / 'dsh-runtime.patch.json').read_text())
        by_id = {row['id']: row for row in rows if 'id' in row}
        self.assertEqual(by_id['sandbox-policy']['config']['mode'], 'workspace-write')
        self.assertEqual(by_id['approval']['config']['policy'], 'never')
        self.assertEqual(by_id['llm-deepseek']['config']['maxTokens'], 32768)
        self.assertEqual(by_id['llm-deepseek']['config']['streamIdleTimeoutMs'], 180000)
        inserted = [entry for row in rows for entry in row.get('insert', [])]
        mcp = next(row for row in inserted if row['id'] == 'research-mcp-jev_research')
        self.assertEqual(mcp['name'], '@deepseek-ai/dsh-mcp-client')
        self.assertEqual(set(mcp['config']['env']), {'JEV_KEY_FILE'})
        self.assertTrue(mcp['config']['env']['JEV_KEY_FILE'].endswith('/.config/typesafe/key'))
        self.assertNotIn('unit-test-placeholder', (folder / 'dsh-runtime.patch.json').read_text())
        self.assertFalse(json.loads((folder / 'dsh-runtime.json').read_text())['auto_review'])

    def test_receipt_requires_ordered_completed_terminal(self):
        self.events(self.success())
        self.assertEqual(self.parse(), self.receipt)
        self.assertEqual(json.loads((self.folder / 'cli-receipt.json').read_text()), self.receipt)

    def test_failed_cancelled_missing_and_misordered_terminations_fail_closed(self):
        base = self.success()
        cases = [base[:-1], base[1:], [base[0], *base[2:]], [base[0], base[2], base[1], base[3]],
                 base + [dict(type='status', phase='step_start')],
                 [*base[:-1], dict(type='error', message='failure'), base[-1]],
                 [base[0], base[1], base[1], base[2], base[3]]]
        for reason in ('error', 'aborted', 'cancelled', 'max_tokens', 'max-tokens', 'max_steps'):
            rows = deepcopy(base)
            rows[-2]['reason']['kind'] = reason
            cases.append(rows)
        for rows in cases:
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                self.events(rows)
                self.parse()

    def test_final_receipt_must_be_exact_strict_json_object(self):
        # Already prepared v1 attempts retain the original transport contract.
        metadata = json.loads((self.folder / 'dsh-runtime.json').read_text())
        metadata['schema_version'] = 'research-dsh-runtime/v1'
        metadata.pop('receipt_encoding', None)
        (self.folder / 'dsh-runtime.json').write_text(json.dumps(metadata))
        for final in ('```json\n{}\n```', 'done {}', '[1]', '{"status":1,"status":2}', '{"value":NaN}'):
            rows = self.success()
            rows[-1]['text'] = final
            self.events(rows)
            with self.subTest(final=final), self.assertRaises(ValueError):
                self.parse()

    def test_new_runtime_accepts_only_one_complete_json_fence(self):
        for final in (json.dumps(self.receipt), '```json\n' + json.dumps(self.receipt) + '\n```',
                      '\n```json\r\n' + json.dumps(self.receipt) + '\r\n```\n'):
            rows = self.success(); rows[-1]['text'] = final
            self.events(rows)
            self.assertEqual(self.parse(), self.receipt)
        for final in ('```\n{}\n```', '```JSON\n{}\n```', 'done\n```json\n{}\n```',
                      '```json\n{}\n```\ndone', '```json\n{}\n```\n```json\n{}\n```',
                      '```json\n{"status":1,"status":2}\n```', '```json\n{"x":NaN}\n```',
                      '```json\n{"x":1e999}\n```', '```json\n[]\n```',
                      '```json\n{', '```json\n```json\n{}\n```\n```'):
            rows = self.success(); rows[-1]['text'] = final
            self.events(rows)
            with self.subTest(final=final), self.assertRaises(ValueError):
                self.parse()

    def test_receipt_encoding_requires_known_runtime_version_and_policy(self):
        self.events(self.success())
        original = json.loads((self.folder / 'dsh-runtime.json').read_text())
        for updates in ({'schema_version':'unknown'}, {'receipt_encoding':'permissive'},
                        {'schema_version':'research-dsh-runtime/v1'}):
            metadata = dict(original, **updates)
            (self.folder / 'dsh-runtime.json').write_text(json.dumps(metadata))
            with self.subTest(updates=updates), self.assertRaises(ValueError):
                self.parse()

    def test_invalid_lines_or_truncated_terminal_cannot_be_ignored(self):
        self.events(self.success())
        with (self.folder / 'events.jsonl').open('a') as stream:
            stream.write('not-json\n')
        with self.assertRaises(ValueError):
            self.parse()
        for i in (1, 2, 3):
            rows = self.success()
            rows[i]['truncated'] = True
            self.events(rows)
            with self.subTest(index=i), self.assertRaises(ValueError):
                self.parse()

    def test_runtime_patch_changes_are_rejected(self):
        self.events(self.success())
        (self.folder / 'dsh-runtime.patch.json').write_text('[]')
        with self.assertRaisesRegex(ValueError, 'runtime changed'):
            self.parse()

    def test_observed_model_uses_only_matching_persisted_main_session(self):
        self.events(self.success())
        self.assertIsNone(self.adapter.observed_model(self.folder, _strict_json))
        root = self.folder / 'dsh-sessions' / 'workspace-namespace' / 'session-test'
        root.mkdir(parents=True)
        path = root / 'session.v4.jsonl'
        path.write_text(json.dumps({'type': 'session', 'id': 'session-test', 'cwd': str(self.root)}) + '\n'
                        + json.dumps({'type': 'request/header', 'data': {'header': {'config': {'model': 'observed-actual'}}}}) + '\n')
        self.assertEqual(self.adapter.observed_model(self.folder, _strict_json), 'observed-actual')
        path.unlink()
        path.symlink_to(self.folder / 'receipt-schema.json')
        self.assertIsNone(self.adapter.observed_model(self.folder, _strict_json))

    def test_capability_preflight_is_local_and_catches_missing_flags(self):
        cli = self.root / 'dsh'
        cli.write_text('#!/bin/sh\nexit 0\n')
        cli.chmod(0o700)
        with patch.dict(os.environ, {'DEEPSEEK_API_KEY': 'unit-placeholder'}):
            output = subprocess.CompletedProcess([], 0, '  --profile <p>\n  --patch <f>\n  --json\n', '')
            with patch.object(dsh.subprocess, 'run', return_value=output) as run:
                self.adapter.preflight(str(cli), self.root, profile())
                self.assertEqual(run.call_count, 2)
                self.assertEqual(run.call_args.kwargs['stdin'], subprocess.DEVNULL)
            with patch.object(dsh.subprocess, 'run', return_value=subprocess.CompletedProcess([], 0, '  --json\n', '')):
                with self.assertRaises(ValueError):
                    self.adapter.preflight(str(cli), self.root, profile())

    def test_data_env_bridge_is_a_narrow_in_memory_forwarder(self):
        # Node executes only the fixed plugin against a fake service; no DSH or API.
        node = '/Users/xinquanzhou/.local/share/dsh-runtime/node_modules/node/bin/node'
        if not Path(node).is_file():
            self.skipTest('bundled Node unavailable')
        script = self.root / 'test-bridge.mjs'
        script.write_text('''import {apply} from './execution/dsh-data-environment.mjs';
const runtime={spawn(spec){return spec}};
const ctx={subprocess:runtime,on(){}};
apply(ctx);
const got=runtime.spawn({env:{PUBLIC_FLAG:'yes',GEMINI_API_KEY:'fake',DEEPSEEK_API_KEY:'fake',DSH_NEON_RESEARCH:'1'}});
if(got.env.GEMINI_API_KEY!==undefined||got.env.DSH_NEON_RESEARCH!==undefined)process.exit(3);
if(got.env.TUSHARE_TOKEN!=='fake-data-token'||got.env.PUBLIC_FLAG!=='yes'||got.env.DEEPSEEK_API_KEY!==undefined)process.exit(2);
''')
        env = dict(os.environ, TUSHARE_TOKEN='fake-data-token', DEEPSEEK_API_KEY='fake-model-key')
        result = subprocess.run([node, str(script)], env=env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_pdf_python_preserves_virtual_environment_launcher(self):
        venv = self.root / 'venv/bin'
        venv.mkdir(parents=True)
        launcher = venv / 'python3'
        launcher.symlink_to(sys.executable)
        dsh._pdf_python.cache_clear()
        self.addCleanup(dsh._pdf_python.cache_clear)
        def probe(args, **kwargs):
            return subprocess.CompletedProcess(args, 0 if args[0] == str(launcher) else 1, b'', b'')
        with patch.object(dsh.sys, 'executable', str(launcher)), patch.object(dsh.subprocess, 'run', side_effect=probe):
            self.assertEqual(dsh._pdf_python(), str(launcher))


if __name__ == '__main__':
    unittest.main()
