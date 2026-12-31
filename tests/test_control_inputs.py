"""Offline publication, per-seat preparation, restart and validation boundaries."""
import json
import sys
import unittest
from unittest.mock import patch

import test_research_runner as fixtures
from scripts import research_runner as runner, research_consistency as audit, research_authoring as authoring


def report(rule, role='codex', code='600066.SH'):
    data = dict(identity=dict(generator=role, code=code, valuation_date='2026-10-05'), constraints=[rule])
    return audit.START + '\n```json\n' + json.dumps(data) + '\n```\n' + audit.END


class ControlInputs(unittest.TestCase):
    sha = staticmethod(fixtures.ResearchRunnerTests.sha)
    write_request = fixtures.ResearchRunnerTests.write_request

    def setUp(self):
        fixtures.ResearchRunnerTests.setUp(self)
        self.task = self.request['tasks'][0]
        self.request['schema_version'] = 'stock-research-request/v2'
        self.request['generators'] = ['codex', 'dsh']
        self.write_request()
        self.rule = dict(id='R9', action='freeze', scope=['entry','add'], status='blocking',
                         reason='原传导缺口', release_conditions=['新披露'], lifecycle='persistent')
        self.claim = audit.constraint_claim_sha256(self.rule)
        self.rows = [dict(id='R9', scope=s, action='freeze', status='blocking', stage=None,
                          claims=[self.claim], covered=[]) for s in self.rule['scope']]
        self.ai = self.root/'ai_investment'
        (self.ai/'myenv/bin').mkdir(parents=True)
        (self.ai/'myenv/bin/python').symlink_to(sys.executable)
        (self.ai/'scripts').mkdir()
        self.script = self.ai/'scripts/research_control_prior.py'
        self.base = self.methods/'research/investment/companies/2026-10-05/SH-600066'
        self.base.mkdir(parents=True)
        self.old = self.base/'investment-600066-2026-10-05-research-codex.md'
        self.old.write_text(report(self.rule))
        pm = self.base/'investment-600066-2026-10-05-price-map-codex.json'
        pm.write_text(json.dumps(dict(meta=dict(report_path=self.old.relative_to(self.methods).as_posix()))))
        original = runner.company_runs
        def history(*args, **kw):
            return [pm] if kw.get('generator') == 'codex' else original(*args, **kw)
        patched = patch.object(runner, 'company_runs', history)
        patched.start()
        self.addCleanup(patched.stop)

    def enable(self, *, code='600066.SH', available='2026-10-05T08:00:00+08:00', synthesis=None, **extra):
        data = dict(schema='research-control-prior/v1', code=code, synthesis=synthesis, constraints=self.rows,
            publication=dict(available_at=available, evidence_ref=dict(path='file.json',sha256='b'*64),
                             seal_sha256='a'*64), **extra)
        self.script.write_text("import json, sys\nprint(json.dumps(dict("+repr(data)+
            ",cutoff=sys.argv[sys.argv.index('--cutoff')+1])))")

    def prepare(self):
        profiles = [runner.research_runtime.default_profile(g) for g in self.request['generators']]
        config = dict(schema_version=runner.research_runtime.CONFIG_SCHEMA, profiles=profiles,
                      active={p['producer']:p['profile_id'] for p in profiles})
        self.run = runner.prepare_request(self.request_path, self.methods, runtime_config=config)
        self.folder = self.run/'framework-snapshot'
        self.manifest = json.loads((self.folder/'manifest.json').read_bytes())
        return self.verify()

    def verify(self):
        return runner.verify_prepared(self.run, self.request_path.read_bytes(), self.methods)[3]

    def test_prior_frozen_once_same_seat_only_and_legacy_unchanged(self):
        self.enable()
        frozen = self.prepare()
        codex = frozen['SH-600066','codex']
        self.assertEqual(codex['control_catalog']['baseline'], {'R9':self.rule})
        self.assertNotIn('原传导缺口', str(frozen['SH-600066','dsh']['control_catalog']))
        self.assertNotIn('原传导缺口', str(runner.control_catalog(self.run,self.manifest,self.task,'synthesis')))
        self.script.write_text('raise AssertionError()')
        self.old.write_text('later edit')
        self.assertEqual(self.verify()['SH-600066','codex']['control_catalog'], codex['control_catalog'])
        with self.assertRaises(ValueError):
            audit.published_control_review(report(self.rule), root=self.methods,
                request=self.request, task=self.task, role='codex')
        marker = self.manifest['control_reviews']
        path = self.folder/marker['entries']['SH-600066']['path']
        path.chmod(0o600)
        path.write_bytes(b'{}')
        with self.assertRaises(ValueError):
            self.verify()

    def r6(self):
        self.rule['id'] = 'R6_CPI_20261014'
        self.old.write_text(report(self.rule))
        self.claim = audit.constraint_claim_sha256(self.rule)
        for row in self.rows:
            row.update(id=self.rule['id'], claims=[self.claim, 'a'*64, 'b'*64])
        return dict(id=self.rule['id'], scope='entry', conflict=True,
                    groups=[['b'*64], [self.claim, 'a'*64]])

    def test_freeze_grouped_review_is_local_to_scope_and_seat_and_survives_retry(self):
        hint = self.r6()
        self.enable(review_groups=[hint])
        self.script.write_text("import sys\nassert '--review-groups' in sys.argv\n" + self.script.read_text())
        prepared = self.prepare()
        profile = prepared['SH-600066','codex']
        cat = profile['control_catalog']
        entry, add = cat['obligations']
        self.assertEqual(entry['claims'], self.rows[0]['claims'])
        self.assertEqual(entry['review_groups'], dict(positions=[[3],[1,2]], conflict=True))
        self.assertEqual(add, self.rows[1])
        self.assertEqual(cat['baseline'], {self.rule['id']:self.rule})
        other = prepared['SH-600066','dsh']['control_catalog']
        self.assertEqual(other['coverage'], [{k:r[k] for k in ('id','scope','claims','covered')} for r in self.rows])
        self.assertNotIn('review_groups', str(other))
        self.assertNotIn('review_groups', str(runner.control_catalog(self.run,self.manifest,self.task,'synthesis')))
        dest = self.run/'test'
        guide = authoring.prepare(dest, self.methods, self.run, dest, self.request, self.task, 'codex', profile, runner.write_new)
        self.assertIn('evidence_by_scope', guide)
        self.assertIn('evidence_by_scope', runner.research_grok_draft.draft_guide(profile, scoped=False))
        other_guide = runner.research_grok_draft.draft_guide(dict(control_catalog=other))
        self.assertIn('evidence_by_scope', other_guide)
        self.assertNotIn('review_groups', other_guide)
        self.assertTrue(other['require_r6_evidence'])
        self.script.write_text('raise AssertionError()')
        self.assertEqual(self.verify()['SH-600066','codex']['control_catalog'], cat)

    def test_invalid_optional_group_does_not_erase_frozen_obligations(self):
        hint = self.r6()
        self.enable(review_groups=[dict(hint, groups=[[self.claim, 'a'*64], ['a'*64]])])
        cat = self.prepare()['SH-600066','codex']['control_catalog']
        self.assertEqual(cat['obligations'], self.rows)
        self.assertNotIn('gap',cat)
        self.assertTrue(cat['require_r6_evidence'])

    def test_scoped_proof_required_even_without_shared_conditions(self):
        self.r6()
        self.enable(review_groups=[])
        cat = self.prepare()['SH-600066','dsh']['control_catalog']
        self.assertTrue(cat['require_r6_evidence'])
        self.assertNotIn('review_groups', str(cat))

    def test_publication_rebuilds_scoped_evidence_even_for_another_seat(self):
        from scripts import research_control_review as review
        hint = self.r6()
        self.enable(review_groups=[hint])
        cat = self.prepare()['SH-600066','dsh']['control_catalog']
        rule = dict(self.rule, status='clear', clearance=dict(evidence=['本轮披露'], covers=[self.claim]))
        item = dict(mode='clear', observation='核实', evidence_by_scope={s:{self.claim:[1]} for s in rule['scope']})
        draft = dict(constraints=[rule], control_review={rule['id']:item})
        def publish(block):
            return audit.published_control_review(report(rule, 'dsh') + '\n' + block,
                root=self.methods, task=self.task, request=self.request, role='dsh')
        self.assertEqual(publish(review.assemble(draft, cat)), {rule['id']:item})
        # A locally downgraded authoring catalog cannot change the frozen verifier.
        del item['evidence_by_scope']
        draft['control_review'] = {rule['id']:item}
        with self.assertRaisesRegex(ValueError, 'evidence_by_scope'):
            publish(review.assemble(draft, dict(cat, require_r6_evidence=False)))

    def test_private_baseline_release_cannot_clear_a_late_publication(self):
        from scripts import research_control_review as review
        self.r6()
        self.rows = []
        self.enable(review_groups=[])
        cat = self.prepare()['SH-600066','codex']['control_catalog']
        rule = dict(self.rule, status='clear', clearance=dict(evidence=['本轮披露'], covers=[self.claim]))
        item = dict(mode='clear', observation='核实本端历史意见')
        draft = dict(constraints=[rule], control_review={rule['id']:item})
        block = review.assemble(draft,cat)
        bound = audit.published_control_review(report(rule) + '\n' + block, root=self.methods,
            task=self.task, request=self.request, role='codex')
        self.assertEqual(bound[rule['id']], dict(item, evidence_by_scope={}))
        self.assertNotIn('evidence_by_scope', block)

    def test_older_investment_query_without_group_flag(self):
        self.enable()
        self.script.write_text("import argparse\np=argparse.ArgumentParser()\np.add_argument('--code')\n"
                               "p.add_argument('--cutoff')\np.parse_args()\n" + self.script.read_text())
        self.assertEqual(self.prepare()['SH-600066','codex']['control_catalog']['obligations'], self.rows)

    def test_legacy_snapshot_never_retrofits_live_prior(self):
        prepared = self.prepare()
        self.enable()
        self.assertEqual(self.verify(), prepared)
        self.assertIsNone(audit.published_control_review(report(self.rule), root=self.methods,
            request=self.request, task=self.task, role='codex'))

    def test_no_reuse_when_one_scope_covered(self):
        self.rows[0]['covered'] = [self.claim]
        self.enable()
        cat = self.prepare()['SH-600066','codex']['control_catalog']
        self.assertEqual(cat['baseline'], {})
        self.assertEqual(cat['prior_ids'], ['R9'])

    def test_wrong_listing_or_late_metadata_never_authorizes_continuation(self):
        for n, kwargs in enumerate([dict(code='600036.SH'),dict(available='2026-10-06T08:00:01+08:00')]):
            self.request['batch_id'] = str(n)*32
            self.write_request()
            self.enable(**kwargs)
            self.assertEqual(self.prepare()['SH-600066','codex']['control_catalog']['baseline'], {})

    def test_only_verified_synthesis_baseline_and_earliest_cutoff(self):
        self.task['data_pack_meta']['evidence_cutoff'] = '2026-10-05T23:59:59+08:00'
        self.write_request()
        final = self.base/'synthesis'/('a'*32)/self.old.name
        final.parent.mkdir(parents=True)
        final.write_text(report(self.rule))
        self.enable(synthesis=dict(path=final.relative_to(self.methods).as_posix(),sha256=self.sha(final)))
        self.prepare()
        final.write_text('later edit')
        cat = runner.control_catalog(self.run,self.manifest,self.task,'synthesis')
        self.assertEqual(cat['baseline'], {'R9':self.rule})
        frozen = self.folder/self.manifest['control_reviews']['entries']['SH-600066']['path']
        self.assertIn('2026-10-05T23:59:59+08:00', frozen.read_text())

    def test_authoring_and_consumer_recheck_materialized_definition(self):
        from scripts import research_control_review as review
        self.enable()
        frozen = self.prepare()['SH-600066','codex']
        dest = self.run/'test'
        authoring.prepare(dest, self.methods, self.run, dest, self.request, self.task, 'codex', frozen, runner.write_new)
        forms = dest/'runner/authoring'
        for action in ('claims', 'render', 'check'):
            command = next(line for line in (forms/'format.md').read_text().splitlines()
                           if 'research_consistency.py '+action in line)
            self.assertIn('--control-catalog', command)
        self.assertIn('control_review', json.loads((forms/'audit.json').read_bytes()))
        items = dict(R9=dict(mode='continue', ref='baseline', observation='复核原渠道，尚无新披露。'))
        draft = dict(constraints=[dict(id='R9')], control_review=items)
        block = review.assemble(draft, frozen['control_catalog'])
        def validate(rule, role):
            return audit.published_control_review(report(rule)+ '\n\n' + block,
                root=self.methods, task=self.task, request=self.request, role=role)
        self.assertEqual(validate(self.rule,'codex'), items)
        with self.assertRaises(ValueError):
            validate(dict(self.rule,reason='changed'), 'codex')
        with self.assertRaises(ValueError):
            validate(self.rule,'synthesis')

    def test_legacy_effect_rule_requires_full_review_without_becoming_a_template(self):
        self.enable()
        legacy = dict(id='R9', status='blocking', effect='freeze',
                      reason='legacy', release_conditions=['review'])
        self.old.write_text(report(legacy))
        cat = self.prepare()['SH-600066','codex']['control_catalog']
        self.assertEqual(cat['prior_ids'], ['R9'])
        self.assertEqual(cat['baseline'], {})

    def test_derived_method_isolation_keeps_one_consistent_review(self):
        from test_research_acceptance import fixture, report_for
        from scripts import research_control_review as review
        doc, source, gate = fixture()
        catalog = dict(baseline={}, peers={}, prior_ids=[])
        source['control_review'] = {}
        block = review.assemble(source, catalog)
        original = report_for(doc, source, gate) + '\n\n' + block
        doc['price_map'].update(mode='frozen', reason='compatibility pending')
        for scope in ('entry','add'):
            doc['research_controls'][scope] = dict(status='blocked', refs=['METHOD_COMPATIBILITY'])
        derived = audit.isolate_report(original, doc)
        items = review.validate(derived, audit.extract_audit(derived), catalog)
        self.assertEqual(items['METHOD_COMPATIBILITY']['mode'], 'new')
        self.assertEqual(review.validate(original, source, catalog), {})

    def test_persistent_default_is_materialized_without_rehashing(self):
        self.enable()
        legacy = dict(self.rule)
        del legacy['lifecycle']
        self.old.write_text(report(legacy))
        cat = self.prepare()['SH-600066','codex']['control_catalog']
        self.assertEqual(cat['baseline']['R9'], self.rule)
        self.assertEqual(audit.constraint_claim_sha256(legacy),self.claim)

    def test_dsh_continuation_reuses_the_parent_freeze(self):
        self.enable()
        parent = self.prepare()['SH-600066','dsh']['control_catalog']
        self.script.write_text('raise AssertionError()')
        self.request.update(generators=['dsh'], batch_id='b'*32)
        self.write_request()
        with patch.object(runner.research_control_inputs, '_query', side_effect=AssertionError()):
            child = runner.prepare_recovery_request(self.request_path, self.run, self.methods)
            verified = runner.verify_recovery_prepared(child, self.run, self.methods)[3]
            self.assertEqual(verified['SH-600066','dsh']['control_catalog'], parent)
            self.assertEqual(set(verified), {('SH-600066','dsh')})

    def test_first_synthesis_cannot_reactivate_covered_peer_by_reference(self):
        from scripts import research_control_review as review
        self.rows[1]['covered'] = [self.claim]
        self.enable()
        self.prepare()
        cat = runner.control_catalog(self.run, self.manifest, self.task, 'synthesis')
        self.assertEqual(cat['prior_ids'], [])
        self.assertEqual(cat['baseline'], {})
        self.assertNotIn('原传导缺口', str(cat))
        cat['peers'] = {'peer-1':self.rule}
        items = dict(R9=dict(mode='continue', ref='peer-1', observation='仍有限制'))
        with self.assertRaisesRegex(ValueError, 'reassert'):
            review.assemble(dict(constraints=[dict(id='R9')], control_review=items), cat)
        review.assemble(dict(constraints=[self.rule], control_review=dict(R9=dict(
            mode='reassert', observation='出现原风险重新成立的直接证据'))), cat)
        review.assemble(dict(constraints=[], control_review={}),cat)

    def test_unscoped_grok_receives_only_its_own_material(self):
        self.enable()
        cat = self.prepare()['SH-600066','dsh']['control_catalog']
        guide = runner.research_grok_draft.draft_guide(
            dict(decision_review=dict(delivery_preflight='v1'), control_catalog=cat), scoped=False)
        self.assertIn('prior_ids', guide)
        self.assertNotIn('原传导缺口', guide)


class ReviewRun(unittest.TestCase):
    def publish(self):
        import test_research_shared_evidence as shared
        case = shared.SharedEvidenceTests()
        self.addCleanup(case.doCleanups)
        case.setUp()
        case.request['tasks'] = case.request['tasks'][:1]
        case.request_path.write_bytes(runner.encode(case.request))
        ai = case.methods.parent/'ai_investment'
        (ai/'myenv/bin').mkdir(parents=True)
        (ai/'myenv/bin/python').symlink_to(sys.executable)
        (ai/'scripts').mkdir()
        (ai/'scripts/research_control_prior.py').write_text(
            "import sys,json\nprint(json.dumps(dict(schema='research-control-prior/v1',"
            "code=sys.argv[2],cutoff=sys.argv[4],publication=None,synthesis=None,constraints=[])))")
        old = 'block=render_report_block(audit,doc,root=Path.cwd())'
        new = """from scripts import research_control_review as review
forms=Path(re.search(r'本轮底稿目录 (.*?)。',payload.decode())[1])
catalog=json.loads((forms/'control-catalog.json').read_bytes())
audit['control_review']={r['id']:dict(mode='new' if r['status'] in ['blocking','unknown'] else r['status'],observation='本轮独立复查') for r in audit['constraints']}
marker=review.assemble(audit,catalog)
block=render_report_block(audit,doc,root=Path.cwd())+'\\n\\n'+marker"""
        fake = shared.parallel.FAKE_CLI.replace(old, new)
        self.assertNotEqual(fake, shared.parallel.FAKE_CLI)
        case.fake.write_text(fake)
        case.dsh_cli.write_text(shared.dsh.build_fake_dsh_cli(fake))
        result = case.tick()
        self.assertEqual(result['failures'], [])
        case.prepare()
        return case

    def test_real_codex_dsh_runner_and_publication_hook_use_the_frozen_mark(self):
        case = self.publish()
        task = case.request['tasks'][0]
        for role in ('codex','dsh'):
            entry = runner.execution_folder(case.run, task, role)/'entry.json'
            data = json.loads(entry.read_bytes())
            self.assertEqual(data['status'], 'completed', data.get('reason'))
            text = (case.methods/data['report']['path']).read_text()
            items = audit.published_control_review(text, root=case.methods, task=task,
                                                   request=case.request, role=role)
            self.assertEqual(set(items), {r['id'] for r in audit.extract_audit(text)['constraints']})

    def test_weekly_and_pending_reviews_revalidate_frozen_controls(self):
        from datetime import timedelta
        from scripts import investment_review_reconcile as pending, investment_weekly_feedback as weekly

        case = self.publish()
        task_id = case.request['tasks'][0]['task_id']
        reviews = [dict(company=task_id, trigger_date=case.day)]
        after, by = case.now - timedelta(days=1), case.now + timedelta(days=1)

        def replay():
            report = weekly.collect(case.methods, after, by)
            return ((report['deliveries'], report['gaps']), pending._inventory(case.methods, reviews, by, set()))

        def check_gaps(reason):
            for rows, gaps in replay():
                self.assertEqual(rows, [])
                self.assertEqual(len(gaps), 2)
                for gap in gaps:
                    self.assertIn(reason, gap['reason'])

        for rows, gaps in replay():
            self.assertEqual(gaps, [])
            self.assertCountEqual([r['generator'] for r in rows], ['codex', 'dsh'])

        manifest = case.run/'framework-snapshot/manifest.json'
        original = manifest.read_bytes()
        manifest.chmod(0o600)
        for marker in (None, []):
            with self.subTest(marker=marker):
                manifest.write_bytes(runner.encode(dict(json.loads(original), control_reviews=marker)))
                check_gaps('unsupported control review snapshot')
        manifest.write_bytes(original)

        prior = case.run/'framework-snapshot/control-priors'/f'{task_id}.json'
        prior.chmod(0o600)
        prior.write_bytes(prior.read_bytes() + b' ')
        check_gaps('control prior.sha256')
