"""Unpriced reports only require a disposition for verified holdings."""
from datetime import date, datetime, timedelta
import json
import os
import shutil
import subprocess
import sys
from unittest import TestCase
from unittest.mock import patch
from zoneinfo import ZoneInfo

from scripts import research_decision_review as review, research_runner as runner
import test_research_runner as fixture

DAY = '2026-10-06'
NOTE = dict(status='review_required', reason='估值缺少现金回收参数', thesis='利润增长尚需回款支持',
            evidence='半年报未披露期后到账', reduce_if='下一季应收继续高增',
            exit_if='客户违约使核心订单失效', next_review='下一份季报', counterevidence='期后全额回款')
LABELS = dict(normal='继续持有', review_required='复核持仓', unknown='补证后复核',
              invalidated='持有逻辑失效，评估减仓或退出', exit_required='要求退出')


def render(note=None):
    header = '' if not note else '已有持仓处置｜' + LABELS[note['status']] + '\n' + '\n'.join(map(str, note.values()))
    sheet = {} if note is None else {'holding_disposition': note}
    return '\n'.join(f'## {n}. 公司\n证据\n' + (header if n == 1 else '') +
                     (review.FENCE + '\n' + json.dumps(sheet) + '\n```' if n == 7 else '') for n in range(9))


class DispositionTests(TestCase):
    def setUp(self):
        self.doc = dict(meta=dict(code='600066.SH', valuation_date=DAY, currency='CNY'),
                        price_map=dict(p1=None, t1=dict(price_condition='当前不适用')),
                        research_controls=dict(holding=dict(status='review_required', refs=['CASH'])))

    def check(self, note=NOTE, *, held=DAY, report=None):
        text = render(note)
        return review.holding_disposition(text if report is None else report, self.doc, held_as_of=held)

    def test_condition_uses_either_missing_price_not_mode(self):
        for p1 in (None, dict(base=None, low=1, high=3), dict(base=2)):
            for t1 in ('本轮不提供T1报价', '股价≥3元/股'):
                self.doc['price_map'].update(mode='frozen', p1=p1, t1=dict(price_condition=t1))
                with self.subTest(p1=p1, t1=t1):
                    if (p1 or {}).get('base') and t1.startswith('股价'):
                        self.assertIsNone(self.check(None))
                        with self.assertRaises(ValueError):
                            self.check()
                    else:
                        self.assertEqual(self.check(), NOTE)
                        with self.assertRaisesRegex(ValueError, 'holding_disposition'):
                            self.check(None)
                    self.assertIsNone(self.check(None, held=None))
                    with self.assertRaises(ValueError):
                        self.check(held=None)

    def test_status_dates_and_visibility(self):
        for status in LABELS:
            self.doc['research_controls']['holding'] = dict(status=status, refs=[] if status == 'normal' else ['R'])
            note = dict(NOTE, status=status)
            self.assertEqual(self.check(note, held='2026-09-29'), note)
            with self.assertRaises(ValueError):
                self.check(dict(note, status='normal' if status != 'normal' else 'exit_required'))
        for held in ('2026-09-28', '2026-10-07', 1):
            with self.assertRaises(ValueError):
                self.check(dict(NOTE, status='exit_required'), held=held)
        note = dict(NOTE, status='exit_required')
        with self.assertRaisesRegex(ValueError, 'visible'):
            self.check(report=render(note).replace('已有持仓处置｜要求退出', '<!-- 已有持仓处置｜要求退出 -->'))
        with self.assertRaisesRegex(ValueError, 'visible'):
            self.check(report=render(note).replace(note['reduce_if'], '', 1))
        with self.assertRaisesRegex(ValueError, 'section 7'):
            self.check(report=render(note).replace('## 7.', '## 7. 价格\n证据\n## 8.').rsplit('## 8.', 1)[0])
        for bad in (dict(note, shares=50), dict(note, thesis=' '), dict(note, exit_if='待补'),
                    dict(note, counterevidence=None), dict(note, next_review='N/A')):
            with self.assertRaises(ValueError):
                self.check(bad)

    def test_placeholder_explanations_cannot_satisfy_a_disposition(self):
        keys = sorted(review.DISPOSITION_FIELDS - {'status'})
        for texts in (['持'] * len(keys), ['继续观察'] * len(keys), list('持仓等待季报出')):
            with self.subTest(texts=texts), self.assertRaisesRegex(ValueError, 'holding_disposition'):
                self.check(dict(NOTE, **dict(zip(keys, texts))))
        # One event may legitimately invalidate the thesis and trigger an exit.
        self.assertEqual(self.check(dict(NOTE, reduce_if=NOTE['exit_if']))['reduce_if'], NOTE['exit_if'])

    def test_no_visible_opinion_without_proof_and_invalid_t1_is_not_an_omission(self):
        with self.assertRaises(ValueError):
            self.check(None, held=None, report=render().replace('## 2.', '已有持仓处置｜要求退出\n## 2.'))
        self.doc['price_map']['t1']['price_condition'] = '无法解析'
        with self.assertRaises(ValueError):
            self.check()

    def test_old_contract_stays_unchanged(self):
        canonical = (runner.ROOT/'framework/investment_framework.md').read_bytes()
        old = canonical.replace(review.HOLDING_MARKER, b'').replace(b'-common-v14-', b'-common-v13-')
        prior = review.bind_method(old, dict(constraints=[]))
        self.assertNotIn('holding_disposition', review.instructions(prior))
        for bad in (canonical.replace(review.HOLDING_MARKER, b''), canonical + b'\n' + review.HOLDING_MARKER,
                    canonical.replace(review.PREFLIGHT_MARKER, b'')):
            with self.assertRaises(ValueError):
                review.bind_method(bad, dict(constraints=[]))


class FrozenTests(TestCase):
    def setUp(self):
        case = fixture.ResearchRunnerTests()
        case.setUp()
        self.addCleanup(case.doCleanups)
        self.case = case
        for name, raw in runner.framework_bytes(runner.ROOT).items():
            (case.methods/'framework'/name).write_bytes(raw)
        self.task = case.request['tasks'][0]
        day = datetime.now(ZoneInfo('Asia/Shanghai')).date().isoformat()
        case.request.update(valuation_date=day, created_at=day + 'T00:00:00+08:00')
        self.proof = dict(code=self.task['code'], held_as_of=day)
        self.task['data_pack_meta'].update(holding_proof=self.proof, sample_yield=0.1)
        case.write_request()
        ai = case.root/'ai_investment'
        (ai/'myenv/bin').mkdir(parents=True)
        (ai/'myenv/bin/python').symlink_to(sys.executable)
        (ai/'scripts').mkdir()
        self.cli = ai/'scripts/research_holding.py'
        self.set_ledger(self.proof)

    def set_ledger(self, output):
        self.cli.write_text("import sys\nassert sys.argv[1:] == " + repr(
            ['--code', self.task['code'], '--as-of', self.case.request['valuation_date']]) +
            "\nprint(" + repr(json.dumps(output)) + ")\n")

    def prepare(self):
        return runner.prepare_request(self.case.request_path, self.case.methods)

    def frozen(self, run):
        verified = runner.verify_prepared(run, self.case.request_path.read_bytes(), self.case.methods)[3]
        return verified[(self.task['task_id'], 'claude')]['decision_review']

    def test_an_unrecognized_hash_is_not_a_legacy_snapshot(self):
        import hashlib
        batch = self.case.request['batch_id']
        root = self.case.methods
        legacy = b'old framework v1'
        header = ' '.join((batch, hashlib.sha256(legacy).hexdigest(), '1'*64, '2'*64))
        report = render().replace('## 1.', header + '\n## 1.')
        meta = dict(code=self.task['code'], valuation_date=self.case.request['valuation_date'])
        self.assertTrue(review.manual_holding_method(root, report, meta))
        folder = root/'output/runs/investment'/meta['valuation_date']/batch/'framework-snapshot'
        folder.mkdir(parents=True)
        (folder/'investment_framework.md').write_bytes(legacy)
        shutil.copytree(self.case.exchange, folder.parent, dirs_exist_ok=True)
        self.assertFalse(review.manual_holding_method(root, report, meta))

    def test_identity_recheck_and_replay(self):
        run = self.prepare()
        self.cli.unlink()
        self.assertEqual(self.frozen(run)['holding_proof'], self.proof)
        self.assertEqual(self.prepare(), run)
        manifest = run/'framework-snapshot/manifest.json'
        data = json.loads(manifest.read_text())
        data['holding_proofs'][self.task['task_id']]['code'] = '000001.SZ'
        manifest.chmod(0o644)
        manifest.write_text(json.dumps(data))
        with self.assertRaises(ValueError):
            self.frozen(run)

    def test_no_position_or_missing_proof_skips_the_new_work(self):
        self.set_ledger(dict(self.proof, held_as_of=None))
        prior = self.frozen(self.prepare())
        self.assertIsNone(prior['holding_proof'])
        self.assertNotIn('reduce_if', review.instructions(prior))
        self.case.request['batch_id'] = 'b'*32
        self.task['data_pack_meta'].pop('holding_proof')
        self.case.write_request()
        self.set_ledger(self.proof)
        self.assertIsNone(self.frozen(self.prepare())['holding_proof'])

    def test_stale_or_wrong_request_does_not_authorize_work(self):
        day = date.fromisoformat(self.case.request['valuation_date'])
        for i, update in enumerate((dict(code='600066.SZ'), dict(held_as_of=(day-timedelta(days=8)).isoformat()),
                                    dict(held_as_of=(day+timedelta(days=1)).isoformat()), dict(shares=5))):
            self.case.request['batch_id'] = str(i)*32
            self.task['data_pack_meta']['holding_proof'] = dict(self.proof, **update)
            self.case.write_request()
            with self.assertRaises(ValueError):
                self.prepare()

    def test_sold_since_freeze_cannot_launch_held_research(self):
        self.prepare()
        self.set_ledger(dict(self.proof, held_as_of=None))
        entry = json.loads(self.case.execute().read_text())['results'][0]
        self.assertEqual(entry['status'], 'failed')
        self.assertIn('holding', entry['reason'])
        self.assertFalse(self.case.capture.exists())

    def test_runner_refuses_omission_then_accepts_corrected_report(self):
        with patch.dict(os.environ, MOCK_MODE='control_only'):
            result = self.case.execute()
            entry = json.loads(result.read_text())['results'][0]
            self.assertEqual(entry['status'], 'failed')
            self.assertIn('holding_disposition', entry['reason'])
            note = dict(NOTE, status='exit_required')
            self.case.fake.write_text(fixture.FAKE_CLI.replace(
                "  block+='\\n\\n'+fence(sheet)+'\\n'",
                "  sheet['holding_disposition']=" + repr(note) + "\n"
                "  body=body.replace('## 2. section'," + repr('已有持仓处置｜要求退出\n'+'\n'.join(note.values())+'\n## 2. section') + ")\n"
                "  body=body.replace('## 8. section',fence(sheet)+'\\n## 8. section')"))
            request, raw, _ = runner.read_request(self.case.request_path)
            entry = runner.run_provider(result.parent, request, raw, self.task, 'claude', str(self.case.fake),
                                        self.case.methods, 10, fixture.threading.Event(), attempt=2)
        self.assertEqual(entry['status'], 'completed', entry.get('reason'))
        doc = json.loads((self.case.methods/entry['price_map']['path']).read_text())
        report = (self.case.methods/entry['report']['path']).read_text()
        check = [sys.executable, '-B', str(runner.ROOT/'scripts/research_consistency.py'), 'check',
                 '--root', str(self.case.methods), '--report', str(self.case.methods/entry['report']['path']),
                 '--price-map', str(self.case.methods/entry['price_map']['path']), '--holding-check',
                 '--d5-instances', '--require-acceptance', '--require-lifecycle']
        for strategy in ([], ['--dividend']):
            verified = subprocess.run(check + strategy, capture_output=True, text=True)
            self.assertEqual(verified.returncode, 0, verified.stderr)
        self.set_ledger(dict(self.proof, held_as_of=None))
        self.assertNotEqual(subprocess.run(check, capture_output=True).returncode, 0)
        check.remove('--holding-check')
        for strategy in ([], ['--dividend']):
            refused = subprocess.run(check + strategy, capture_output=True, text=True)
            self.assertIn('without a verified holding', refused.stderr)
        self.cli.unlink()
        replay = subprocess.run(check + ['--decision-request', str(result.parent/'request.json')],
                                capture_output=True, text=True)
        self.assertEqual(replay.returncode, 0, replay.stderr)
        opts = dict(task=self.task, methods=self.case.methods, batch_id=request['batch_id'], generator='claude')
        self.assertEqual(review.published_disposition(report, doc, **opts), note)
        for wrong in (dict(generator='codex'), dict(task=dict(self.task, code='600066.SZ'))):
            with self.assertRaises(ValueError):
                review.published_disposition(report, doc, **dict(opts, **wrong))
