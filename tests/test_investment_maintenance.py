import copy
import hashlib
import json
import os
import shutil
from unittest.mock import patch
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from scripts import investment_maintenance as maintenance


class MaintenanceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / 'framework').mkdir()
        for name in ('investment_framework.md', 'investment_framework_compact.md'):
            (self.root / 'framework' / name).write_text('adopted rules: threshold > 3\n')

    def state_doc(self, value=10):
        state = {'schema': 'investment-state/v1', 'as_of': '2026-10-11',
                 'evidence_cutoff': '2026-10-11', 'source_report': None,
                 'observations': [{'id': 'turnover', 'value': value, 'unit': 'trillion',
                                   'observed_at': '2026-10-10', 'source': 'official', 'status': 'verified'}]}
        return ('rule threshold > 3\n' + maintenance.START + '\n```json\n' + json.dumps(state) + '\n```\n' + maintenance.END).encode()

    def package(self, day='2026-10-11', revision=None, status='adopted', supersedes=None):
        methods = maintenance.freeze_methods(self.root, day, revision)
        reports = {}
        for key, kind in [('market_research', 'market-research'), ('change_decision', 'change-decision')]:
            path = maintenance.weekly_path(self.root, day, kind, revision)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(f'{kind} {day} {revision}')
            reports[key] = maintenance.file_ref(self.root, path, as_of=day)
        changes = [{'kind': 'state_refresh', 'summary': 'Latest turnover observation'}]
        return {'schema': maintenance.SCHEMA, 'id': maintenance.weekly_path(self.root, day, 'handoff', revision).stem,
                'as_of': day, 'revision': revision, 'status': status, 'adoption_basis': 'explicit local review',
                'method_status': 'adopted', 'methods': methods, 'reports': reports,
                'classification': maintenance.classify_changes(changes), 'changes': changes,
                'supersedes': supersedes or [], 'reviews': [], 'rule_evaluations': []}

    def live_methods(self):
        return {key: maintenance.file_ref(self.root, 'framework/' + name) for key, name in
                [('canonical', 'investment_framework.md'), ('compact', 'investment_framework_compact.md')]}

    def legacy_handoff(self, record):
        """Simulate a historical file predating continuity checks on new writes."""
        maintenance.validate_handoff(record, self.root)
        path = maintenance.weekly_path(self.root, record['as_of'], 'handoff', record.get('revision'))
        self.assertFalse(path.exists())
        path.write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n')
        self.assertEqual(maintenance.write_handoff(self.root, record), path)

    def test_archive_can_freeze_in_export_without_copying_to_weekly(self):
        from scripts import research_runner as runner
        first = self.package()
        original = maintenance.write_handoff(self.root, first)
        other = self.root / "separate"
        shutil.copytree(self.root / "framework", other / "framework")
        run = other / "output/run"
        shutil.copytree(other / "framework", run / "framework-snapshot")
        with patch.dict(os.environ, INVESTMENT_ARCHIVE_ROOT=str(self.root)):
            selected = maintenance.select_adopted(other, first["as_of"], self.live_methods())
            self.assertEqual(selected["source_root"], str(self.root.resolve()))
            self.assertEqual(maintenance.next_revision(other, first["as_of"]), 2)
            frozen = runner.freeze_maintenance(run, other, first["as_of"])
            self.assertEqual((run / "framework-snapshot" / frozen["handoff"]["path"]).read_bytes(),
                             original.read_bytes())
            self.assertFalse((other / "research").exists())
            self.assertIsNone(maintenance.select_adopted(other, "2026-10-10", self.live_methods()))
            (other / "framework/investment_framework.md").write_text("changed")
            methods = dict(self.live_methods(), canonical=maintenance.file_ref(other,"framework/investment_framework.md"))
            self.assertIsNone(maintenance.select_adopted(other, first["as_of"], methods))

    def test_identical_handoff_uses_one_complete_root_for_diagnosis_selection_and_freeze(self):
        from scripts import research_runner as runner
        row = self.package()
        day = row["as_of"]
        maintenance.write_handoff(self.root, row)
        checkout = self.root / "export"
        shutil.copytree(self.root / "framework", checkout / "framework")
        shutil.copytree(self.root / "research", checkout / "research")
        report = row["reports"]["market_research"]["path"]
        methods = self.live_methods()
        with patch.dict(os.environ, INVESTMENT_ARCHIVE_ROOT=str(self.root)):
            self.assertNotIn("source_root", maintenance.select_adopted(checkout, day, methods))
            (checkout / report).unlink()
            info = maintenance.diagnose_adoption(checkout, day, methods)
            self.assertEqual(info["selected_id"], row["id"])
            selected = maintenance.select_adopted(checkout, day, methods)
            self.assertEqual(selected["source_root"], str(self.root.resolve()))
            run = checkout / "output/run"
            snapshot = run / "framework-snapshot"
            shutil.copytree(checkout / "framework", snapshot)
            frozen = runner.freeze_maintenance(run, checkout, day)
            self.assertEqual((snapshot / "maintenance" / report).read_bytes(), (self.root / report).read_bytes())
            self.assertEqual(frozen["handoff"]["sha256"], selected["sha256"])
            self.assertFalse((checkout / report).exists())

    def test_duplicate_handoffs_cannot_mask_tampering_or_combine_partial_evidence(self):
        row = self.package()
        day = row["as_of"]
        maintenance.write_handoff(self.root, row)
        checkout = self.root / "export"
        shutil.copytree(self.root / "framework", checkout / "framework")
        shutil.copytree(self.root / "research", checkout / "research")
        local = checkout / row["reports"]["market_research"]["path"]
        methods = self.live_methods()
        with patch.dict(os.environ, INVESTMENT_ARCHIVE_ROOT=str(self.root)):
            local.write_text("tampered")
            with self.assertRaisesRegex(ValueError, "Source hash changed"):
                maintenance.select_adopted(checkout, day, methods)
            local.unlink()
            (self.root / row["reports"]["change_decision"]["path"]).unlink()
            with self.assertRaises(FileNotFoundError):
                maintenance.select_adopted(checkout, day, methods)

    def test_archive_duplicate_conflict_and_withdrawal_are_not_silent(self):
        first = self.package()
        original = maintenance.write_handoff(self.root, first)
        other = self.root / "checkout"
        shutil.copytree(self.root / "research", other / "research")
        shutil.copytree(self.root / "framework", other / "framework")
        withdrawal = self.package(revision=2,status="withdrawn",supersedes=[first["id"]])
        maintenance.write_handoff(self.root,withdrawal)
        with patch.dict(os.environ, INVESTMENT_ARCHIVE_ROOT=str(self.root)):
            self.assertIsNone(maintenance.select_adopted(other, first["as_of"], self.live_methods()))
            self.assertEqual(maintenance.check_adoption_lifecycle(other,first["as_of"],first)["status"],"withdrawn")
            (other / original.relative_to(self.root)).write_text(json.dumps(first))
            with self.assertRaisesRegex(ValueError, "Conflicting handoff"):
                maintenance.select_adopted(other, first["as_of"], self.live_methods())

    def test_archive_missing_changed_or_incomplete_is_not_a_new_baseline(self):
        row = self.package(revision=2)
        original = maintenance.write_handoff(self.root,row)
        other = self.root / "export"
        shutil.copytree(self.root / "framework", other / "framework")
        index = other / original.relative_to(self.root).parent / "evidence/investment-2026-10-11-archive.json"
        index.parent.mkdir(parents=True)
        pin = dict(id=row["id"],revision=2,sha256=hashlib.sha256(original.read_bytes()).hexdigest(),
                   methods={k:v["method_sha256"] for k,v in row["methods"].items()})
        index.write_text(json.dumps(dict(schema="investment-archive/v1",as_of=row["as_of"],entries=[pin])))
        info = maintenance.diagnose_adoption(other,row["as_of"],self.live_methods())
        self.assertEqual(info["reason"],"archive_required")
        self.assertIsNone(info["pending_reviews"])
        with self.assertRaisesRegex(ValueError, "archive_required"):
            maintenance.select_adopted(other, row["as_of"],self.live_methods())
        with patch.dict(os.environ, INVESTMENT_ARCHIVE_ROOT=str(self.root)):
            self.assertEqual(maintenance.select_adopted(other,row["as_of"],self.live_methods())["record"],row)
            original.write_text(json.dumps(row))
            with self.assertRaisesRegex(ValueError, "digest mismatch"):
                maintenance.select_adopted(other,row["as_of"],self.live_methods())

    def test_can_repair_legacy_omission_without_making_it_selectable(self):
        first = self.package('2026-10-09', revision=2)
        correction = dict(company='HK-01952', scope='currency', status='invalidated',
                          source=first['reports']['market_research'])
        first['statement_corrections'] = [correction]
        original = maintenance.write_handoff(self.root, first)
        pin = dict(id=first['id'], revision=2, sha256=hashlib.sha256(original.read_bytes()).hexdigest(),
                   methods={k: v['method_sha256'] for k, v in first['methods'].items()},
                   invalidated_statements=[maintenance._scope(correction)])
        index = original.parent / 'evidence/investment-2026-10-09-archive.json'
        index.write_text(json.dumps(dict(schema='investment-archive/v1', as_of=first['as_of'], entries=[pin])))
        self.legacy_handoff(self.package('2026-10-10'))
        with self.assertRaisesRegex(ValueError, 'Archive obligations omitted'):
            maintenance.select_adopted(self.root, '2026-10-11', self.live_methods())
        repaired = self.package()
        with self.assertRaisesRegex(ValueError, 'Missing previously invalidated'):
            maintenance.check_continuity(self.root, repaired)
        repaired['statement_corrections'] = [correction]
        maintenance.write_handoff(self.root, repaired)
        chosen = maintenance.select_adopted(self.root, repaired['as_of'], self.live_methods())
        self.assertEqual(chosen['record']['id'], repaired['id'])

    def test_preserve_statement_scope_without_publishing_private_report(self):
        first = self.package("2026-10-10",revision=2)
        source = self.root / "private.md"
        source.write_text("mistaken inference")
        correction = dict(company="HK-01952",scope="currency",status="invalidated",
                          source=maintenance.file_ref(self.root,source,as_of=first["as_of"]))
        first["statement_corrections"] = [correction]
        path = maintenance.write_handoff(self.root,first)
        index = path.parent / "evidence/investment-2026-10-10-archive.json"
        pin = dict(id=first["id"],revision=2,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                   methods={k:v["method_sha256"] for k,v in first["methods"].items()},
                   invalidated_statements=[maintenance._scope(correction)])
        index.write_text(json.dumps(dict(schema="investment-archive/v1",as_of=first["as_of"],entries=[pin])))
        next_record = self.package()
        with self.assertRaisesRegex(ValueError, "Missing previously invalidated"):
            maintenance.check_continuity(self.root,next_record)
        next_record["statement_corrections"] = [dict(correction,source=dict(
            sha256=correction["source"]["sha256"],scope_index=maintenance.file_ref(self.root,index,as_of=first["as_of"])))]
        maintenance.check_continuity(self.root,next_record)
        source.unlink()
        maintenance.validate_handoff(next_record,self.root)
        next_record["statement_corrections"][0]["scope"]="entire report"
        with self.assertRaisesRegex(ValueError,"Unverified archived statement scope"):
            maintenance.validate_handoff(next_record,self.root)

    def test_state_changes_do_not_require_method_update(self):
        record = self.package()
        self.assertFalse(record['classification']['update_needed'])
        maintenance.write_handoff(self.root, record)
        self.assertEqual(maintenance.select_adopted(self.root, '2026-10-11', self.live_methods())['record']['id'], record['id'])

    def test_correction_replaces_same_day_baseline(self):
        first = self.package()
        maintenance.write_handoff(self.root, first)
        correction = self.package(revision=2, supersedes=[first['id']])
        correction['changes'] = [{'kind': 'evidence_correction', 'summary': 'Correct false execution claim'}]
        correction['classification'] = maintenance.classify_changes(correction['changes'])
        maintenance.write_handoff(self.root, correction)
        self.assertFalse(correction['classification']['update_needed'])
        self.assertEqual(maintenance.select_adopted(self.root, '2026-10-11', self.live_methods())['record']['revision'], 2)
        self.assertEqual(maintenance.next_revision(self.root, '2026-10-11'), 3)

    def test_proposed_latest_does_not_become_adopted(self):
        first = self.package('2026-10-10')
        maintenance.write_handoff(self.root, first)
        newer = self.package(status='proposed')
        maintenance.write_handoff(self.root, newer)
        result = maintenance.select_adopted(self.root, '2026-10-11', self.live_methods())
        self.assertEqual(result['record']['id'], first['id'])

    def test_proposal_cannot_supersede(self):
        proposal = self.package(status='proposed', supersedes=['historical'])
        with self.assertRaisesRegex(ValueError, 'proposal'):
            maintenance.validate_handoff(proposal, self.root)

    def test_legacy_report_requires_explicit_bridge(self):
        record = self.package()
        self.assertIsNone(maintenance.select_adopted(self.root, '2026-10-11', self.live_methods()))
        maintenance.write_handoff(self.root, record)
        self.assertIsNotNone(maintenance.select_adopted(self.root, '2026-10-11', self.live_methods()))

    def test_withdrawal_prevents_old_method_resurrection(self):
        first = self.package('2026-10-09')
        maintenance.write_handoff(self.root, first)
        old_methods = first['methods']
        (self.root / 'framework/investment_framework.md').write_text('changed threshold > 5')
        newer = self.package('2026-10-10', supersedes=[first['id']])
        maintenance.write_handoff(self.root, newer)
        self.assertIsNone(maintenance.select_adopted(self.root, '2026-10-11', old_methods))

    def test_withdrawn_evidence_cannot_reenter_new_package(self):
        first = self.package('2026-10-09')
        maintenance.write_handoff(self.root, first)
        withdrawn = self.package('2026-10-10', status='withdrawn', supersedes=[first['id']])
        withdrawn['withdrawn_sources'] = [first['reports']['market_research']]
        maintenance.write_handoff(self.root, withdrawn)
        mistaken = self.package()
        mistaken['evidence'] = [first['reports']['market_research']]
        with self.assertRaisesRegex(ValueError, 'Missing withdrawn sources'):
            maintenance.write_handoff(self.root, mistaken)
        mistaken['withdrawn_sources'] = withdrawn['withdrawn_sources']
        with self.assertRaisesRegex(ValueError, 'Reused withdrawn source'):
            maintenance.write_handoff(self.root, mistaken)
        old_path = maintenance.weekly_path(self.root, first['as_of'], 'handoff')
        revoked = maintenance.file_ref(self.root, old_path, as_of=first['as_of'])
        with self.assertRaisesRegex(ValueError, 'Reused withdrawn source'):
            maintenance.check_continuity(self.root, dict(mistaken, evidence=[revoked]))
        self.assertEqual(maintenance.check_continuity(self.root, dict(mistaken, evidence=[]))[
            'checked_withdrawn_handoffs'], 1)
        self.legacy_handoff(mistaken)
        self.assertIsNone(maintenance.select_adopted(self.root, '2026-10-11', self.live_methods()))
        info = maintenance.diagnose_adoption(self.root, '2026-10-11', self.live_methods())
        self.assertEqual(info['reason'], 'no_active_adoption')
        self.assertIsNone(info['latest_comparison'])
        self.assertEqual(info['withdrawn_handoffs'], [first['id']])
        self.assertEqual(info['withdrawn_sources'], withdrawn['withdrawn_sources'])

    def test_future_nested_evidence_cannot_claim_asof(self):
        record = self.package()
        record['evidence'] = [dict(record['reports']['market_research'], as_of='2026-10-12')]
        with self.assertRaisesRegex(ValueError, 'future'):
            maintenance.validate_handoff(record, self.root)

    def test_future_compatibility_review_cannot_be_selected(self):
        record = self.package()
        future = dict(record['reports']['change_decision'], as_of='2026-10-12')
        record['compatibility'] = [{'status': 'adopted', 'reason': 'Claimed compatible',
                                    'methods': record['methods'], 'review': future}]
        path = maintenance.weekly_path(self.root, '2026-10-11', 'handoff')
        path.write_text(json.dumps(record))
        with self.assertRaisesRegex(ValueError, 'future'):
            maintenance.select_adopted(self.root, '2026-10-11', self.live_methods())

    def test_future_or_non_iso_rule_evidence_cannot_be_adopted(self):
        for ref_date in ('2026-10-12', '20261011'):
            record = self.package()
            record['rule_evaluations'] = [{'rule_id': 'D5', 'rule_status': 'adopted',
                'as_of': '2026-10-11', 'result': 'triggered', 'affected_objects': ['HK-06886'],
                'evidence': [dict(record['reports']['market_research'], as_of=ref_date)]}]
            with self.subTest(as_of=ref_date), self.assertRaises(ValueError):
                maintenance.write_handoff(self.root, record)

    def test_decision_references_require_dates_in_every_supported_field(self):
        placements = ('evidence', 'withdrawn_sources', 'compatibility.review',
                      'rule_evaluations.evidence', 'reviews.reassessment', 'reviews.compatibility_review')
        for placement in placements:
            for date_kind in ('missing', 'future', 'invalid'):
                with self.subTest(placement=placement, date_kind=date_kind):
                    record = self.complete_record()
                    ref = dict(record['reports']['market_research'])
                    if date_kind == 'missing':
                        ref.pop('as_of')
                    else:
                        ref['as_of'] = '2026-10-12' if date_kind == 'future' else '20261011'
                    if placement in ('evidence', 'withdrawn_sources'):
                        record[placement] = [ref]
                    elif placement == 'compatibility.review':
                        record['compatibility'] = [{'status': 'adopted', 'reason': 'Reviewed clarification',
                                                    'methods': record['methods'], 'review': ref}]
                    elif placement == 'rule_evaluations.evidence':
                        record['rule_evaluations'][0]['evidence'] = [ref]
                    else:
                        record['reviews'][0][placement.split('.')[1]] = ref
                    if placement == 'withdrawn_sources' and date_kind == 'missing':
                        maintenance.validate_handoff(record, self.root)
                    else:
                        with self.assertRaises(ValueError):
                            maintenance.validate_handoff(record, self.root)

    def test_undated_legacy_source_can_be_withdrawn_without_inventing_its_date(self):
        first = self.package('2026-10-09')
        maintenance.write_handoff(self.root, first)
        correction = self.package(status='withdrawn')
        original = first['reports']['market_research']
        correction['withdrawn_sources'] = [{key: original[key] for key in ('path', 'sha256')}]
        maintenance.write_handoff(self.root, correction)
        self.assertEqual(maintenance.check_adoption_lifecycle(self.root, '2026-10-11', first)['status'], 'withdrawn')
        self.assertIsNone(maintenance.select_adopted(self.root, '2026-10-11', self.live_methods()))

    def test_rule_evidence_must_precede_its_own_evaluation_cutoff(self):
        record = self.complete_record()
        record['rule_evaluations'][0]['as_of'] = '2026-10-10'
        with self.assertRaisesRegex(ValueError, 'rule_evaluations.evidence.*decision cutoff'):
            maintenance.validate_handoff(record, self.root)

    def test_method_content_refs_can_remain_undated(self):
        record = self.complete_record()
        self.assertTrue(all('as_of' not in ref for ref in record['methods'].values()))
        maintenance.validate_handoff(record, self.root)

    def test_completion_availability_is_distinct_from_valuation_date(self):
        for artifact in ('report', 'price_map'):
            for availability in ('missing', '2026-10-12'):
                with self.subTest(artifact=artifact, availability=availability):
                    record = self.complete_record()
                    # A valid valuation date does not prove that the finished artifact existed then.
                    ref = record['reviews'][0]['completion'][artifact]
                    if availability == 'missing':
                        ref.pop('as_of')
                    else:
                        ref['as_of'] = availability
                    with self.assertRaises(ValueError):
                        maintenance.validate_handoff(record, self.root)
        record = self.complete_record()
        maintenance.validate_handoff(record, self.root)

    def test_old_company_report_accepts_dated_targeted_reassessment(self):
        record = self.complete_record(valuation_date='2026-10-09')
        review = record['reviews'][0]
        with self.assertRaisesRegex(ValueError, 'dated targeted reassessment'):
            maintenance.validate_handoff(record, self.root)
        targeted = self.root / 'targeted-reassessment.md'
        targeted.write_text('2026-10-11: reviewed the adopted trigger and current company evidence.')
        review['reassessment'] = maintenance.file_ref(self.root, targeted, as_of='2026-10-11')
        maintenance.validate_handoff(record, self.root)
        review['reassessment']['as_of'] = '2026-10-10'
        with self.assertRaisesRegex(ValueError, 'dated targeted reassessment'):
            maintenance.validate_handoff(record, self.root)

    def test_immutable_handoff_and_frozen_sources(self):
        record = self.package()
        maintenance.write_handoff(self.root, record)
        maintenance.write_handoff(self.root, record)
        changed = copy.deepcopy(record)
        changed['adoption_basis'] = 'different'
        with self.assertRaisesRegex(ValueError, 'Immutable'):
            maintenance.write_handoff(self.root, changed)
        (self.root / record['reports']['market_research']['path']).write_text('tampered')
        with self.assertRaisesRegex(ValueError, 'hash changed'):
            maintenance.select_adopted(self.root, '2026-10-11', self.live_methods())
        with self.assertRaisesRegex(ValueError, 'hash changed'):
            maintenance.diagnose_adoption(self.root, '2026-10-11', self.live_methods())

    def test_method_label_cannot_waive_changed_rules(self):
        record = self.package()
        maintenance.write_handoff(self.root, record)
        (self.root / 'framework/investment_framework.md').write_text('adopted rules: threshold > 4\n')
        self.assertIsNone(maintenance.select_adopted(self.root, '2026-10-11', self.live_methods()))
        info = maintenance.diagnose_adoption(self.root, '2026-10-11', self.live_methods())
        self.assertTrue(info['diagnostic_only'])
        self.assertEqual(info['reason'], 'method_mismatch')
        self.assertIsNone(info['selected_id'])
        comparison = info['latest_comparison']
        self.assertEqual(comparison['id'], record['id'])
        self.assertNotIn('record', comparison)
        self.assertNotEqual(comparison['fingerprints']['canonical'], info['requested_fingerprints']['canonical'])
        self.assertEqual(comparison['fingerprints']['compact'], info['requested_fingerprints']['compact'])

    def test_diagnosis_never_promotes_a_proposal_or_reads_future_records(self):
        proposal = self.package(status='proposed')
        maintenance.write_handoff(self.root, proposal)
        with self.assertRaisesRegex(ValueError, 'adopted candidate'):
            maintenance.check_continuity(self.root, proposal)
        for day, reason in [('2026-10-10', 'no_history'), ('2026-10-11', 'no_adoption')]:
            info = maintenance.diagnose_adoption(self.root, day, self.live_methods())
            self.assertEqual(info['reason'], reason)
            self.assertIsNone(info['selected_id'])
            self.assertIsNone(info['latest_comparison'])

    def test_diagnosis_keeps_distinct_triggers_until_evidenced_closure(self):
        first = self.package('2026-10-09')
        first['rule_evaluations'] = [dict(rule_id='D5', rule_status='adopted', result='triggered',
                                         as_of=first['as_of'], affected_objects=['HK-06886'],
                                         evidence=[first['reports']['market_research']])]
        first['reviews'] = [dict(company='HK-06886', trigger_id='D5', trigger_date=day,
                                 evidence_cutoff=first['as_of'], status='pending')
                            for day in ('2026-10-08', '2026-10-09')]
        original = maintenance.write_handoff(self.root, first)
        before = original.read_bytes()
        (self.root / 'framework/investment_framework.md').write_text('changed threshold > 5')
        newer = self.package('2026-10-10', supersedes=[first['id']])
        with self.assertRaisesRegex(ValueError, 'Missing pending reviews'):
            maintenance.write_handoff(self.root, newer)
        self.legacy_handoff(newer)
        info = maintenance.diagnose_adoption(self.root, newer['as_of'], first['methods'])
        self.assertIsNone(info['selected_id'])
        self.assertEqual([row['trigger_date'] for row in info['pending_reviews']], ['2026-10-08', '2026-10-09'])
        self.assertTrue(all(row['last_pending_id'] == first['id'] for row in info['pending_reviews']))
        revision = self.package('2026-10-10', revision=2, supersedes=[newer['id']])
        revision['rule_evaluations'] = first['rule_evaluations']
        revision['reviews'] = [dict(first['reviews'][0], status='cancelled', reason=' '),
                               dict(first['reviews'][1], evidence_cutoff='2026-10-08')]
        with self.assertRaisesRegex(ValueError, 'requires a reason'):
            maintenance.write_handoff(self.root, revision)
        self.legacy_handoff(revision)
        current = maintenance.diagnose_adoption(self.root, revision['as_of'], self.live_methods())
        self.assertEqual(current['pending_reviews'], info['pending_reviews'])
        completed = self.complete_record()
        completed['reviews'][0]['trigger_date'] = '2026-10-09'
        completed['reviews'].append(dict(revision['reviews'][0], reason='Trigger corrected by primary source'))
        self.assertEqual(maintenance.check_continuity(self.root, completed)['checked_pending'], 2)
        maintenance.write_handoff(self.root, completed)
        info = maintenance.diagnose_adoption(self.root, completed['as_of'], self.live_methods())
        self.assertEqual(info['pending_reviews'], [])
        self.assertEqual(original.read_bytes(), before)

    def test_continuity_checks_pending_identity_and_cutoff_even_across_methods(self):
        first = self.package('2026-10-10')
        earlier = self.package('2026-10-08')
        first['rule_evaluations'] = [dict(rule_id='D5', rule_status='adopted', result='triggered',
                                         as_of=earlier['as_of'], affected_objects=['HK-06886'],
                                         evidence=[earlier['reports']['market_research']])]
        row = dict(company='HK-06886', trigger_id='D5', trigger_date='2026-10-08', identified_at='2026-10-09',
                   evidence_cutoff='2026-10-10', status='pending')
        first['reviews'] = [row]
        maintenance.write_handoff(self.root, first)
        (self.root / 'framework/investment_framework.md').write_text('revised adopted rules')
        candidate = self.complete_record()
        candidate['rule_evaluations'] = first['rule_evaluations']
        for change, error in [({'trigger_date': '2026-10-09'}, 'Missing pending'),
                              ({'identified_at': None}, 'retain identified_at'),
                              ({'evidence_cutoff': None}, 'regressed'),
                              ({'evidence_cutoff': '2026-10-09'}, 'regressed'),
                              ({'evidence_cutoff': '2026-10-12'}, 'Future review')]:
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, error):
                maintenance.check_continuity(self.root, dict(candidate, reviews=[dict(row, **change)]))
        with self.assertRaisesRegex(ValueError, 'Duplicate review'):
            maintenance.check_continuity(self.root, dict(candidate, reviews=[row, dict(row, status='cancelled', reason='x')]))
        with self.assertRaisesRegex(ValueError, 'matching scope and trigger date'):
            maintenance.check_continuity(self.root, dict(candidate, reviews=[row], rule_evaluations=[
                dict(first['rule_evaluations'][0], trigger_date='2026-10-07')]))
        self.assertEqual(maintenance.check_continuity(self.root, dict(candidate, reviews=[row]))['checked_pending'], 1)
        # This report passes its own rule date but does not cover the prior evidence cutoff.
        candidate['reviews'][0].update(trigger_date=row['trigger_date'], evidence_cutoff='2026-10-09')
        maintenance.validate_handoff(candidate, self.root)
        with self.assertRaisesRegex(ValueError, 'regressed'):
            maintenance.write_handoff(self.root, candidate)
        candidate['reviews'][0]['evidence_cutoff'] = '2026-10-10'
        maintenance.write_handoff(self.root, candidate)

    def test_completion_prefers_matching_event_date_over_later_and_undated_occurrences(self):
        first = self.package('2026-10-08')
        candidate = self.complete_record(valuation_date=first['as_of'])
        default = candidate['rule_evaluations'][0]
        earlier = dict(default, as_of=first['as_of'], trigger_date=first['as_of'],
                       evidence=[first['reports']['market_research']])
        later = dict(default, trigger_date='2026-10-10')
        candidate['rule_evaluations'] = [default, later, earlier]
        review = candidate['reviews'][0]
        review.update(trigger_date=first['as_of'], evidence_cutoff=first['as_of'])
        maintenance.check_continuity(self.root, candidate)
        review['trigger_date'] = later['trigger_date']
        with self.assertRaisesRegex(ValueError, 'trigger evidence'):
            maintenance.check_continuity(self.root, candidate)
        # A legacy undated evaluation remains usable in the absence of a dated match.
        candidate['rule_evaluations'] = [dict(earlier, trigger_date=None), later]
        review['trigger_date'] = first['as_of']
        maintenance.check_continuity(self.root, candidate)
        candidate['rule_evaluations'].append(dict(earlier, result='invalidated'))
        with self.assertRaisesRegex(ValueError, 'matching scope and trigger date'):
            maintenance.check_continuity(self.root, candidate)

    def test_partial_withdrawal_keeps_independent_pending_without_adopting_old_package(self):
        first = self.package('2026-10-09')
        for day, source in zip(('2026-10-08', '2026-10-09'), first['reports'].values()):
            first['rule_evaluations'].append(dict(rule_id='D5', rule_status='adopted', result='triggered',
                as_of=first['as_of'], trigger_date=day, affected_objects=['HK-06886'], evidence=[source]))
            first['reviews'].append(dict(company='HK-06886', trigger_id='D5', trigger_date=day,
                evidence_cutoff=first['as_of'], status='pending'))
        maintenance.write_handoff(self.root, first)
        correction = self.package('2026-10-10', status='withdrawn')
        correction['withdrawn_sources'] = [first['reports']['market_research']]
        maintenance.write_handoff(self.root, correction)
        info = maintenance.diagnose_adoption(self.root, correction['as_of'], self.live_methods())
        self.assertIsNone(info['selected_id'])
        self.assertEqual([item['trigger_date'] for item in info['pending_reviews']], ['2026-10-09'])
        self.assertTrue(info['pending_reviews'][0]['needs_recheck'])
        candidate = self.package()
        candidate['withdrawn_sources'] = correction['withdrawn_sources']
        with self.assertRaisesRegex(ValueError, 'Missing pending reviews'):
            maintenance.write_handoff(self.root, candidate)
        candidate['reviews'] = first['reviews'][1:]
        candidate['rule_evaluations'] = first['rule_evaluations'][1:]
        maintenance.write_handoff(self.root, candidate)
        renewed = maintenance.diagnose_adoption(self.root, candidate['as_of'], self.live_methods())
        self.assertEqual(renewed['selected_id'], candidate['id'])
        self.assertFalse(renewed['pending_reviews'][0]['needs_recheck'])

    def test_continuity_cli_checks_only_strictly_earlier_revisions_without_writing(self):
        first = self.package(revision=2)
        source = self.package('2026-10-09')['reports']['market_research']
        first['withdrawn_sources'] = [source]
        maintenance.write_handoff(self.root, first)
        candidate = self.package(revision=10, supersedes=[first['id']])
        for day, revision in [(candidate['as_of'], 11), ('2026-10-12', None)]:
            future = maintenance.weekly_path(self.root, day, 'handoff', revision)
            future.parent.mkdir(parents=True, exist_ok=True)
            future.write_text('unreadable future draft')
        draft = self.root / 'output' / 'candidate.json'
        draft.parent.mkdir()
        cmd = [sys.executable, '-B', maintenance.__file__, '--root', str(self.root), 'check-continuity', str(draft)]
        draft.write_text(json.dumps(candidate))
        failed = subprocess.run(cmd, capture_output=True, text=True)
        self.assertNotEqual(failed.returncode, 0)
        self.assertIn('Missing withdrawn sources', failed.stderr)
        candidate['withdrawn_sources'] = [dict(path=source['path'], sha256=source['sha256'])]
        draft.write_text(json.dumps(candidate))
        before = {path: path.read_bytes() for path in self.root.rglob('*') if path.is_file()}
        result = json.loads(subprocess.check_output(cmd, text=True))
        self.assertEqual(result, dict(read_only=True, passed=True, id=candidate['id'], checked_pending=0,
                                      checked_withdrawn_sources=1, checked_withdrawn_handoffs=0))
        self.assertEqual(before, {path: path.read_bytes() for path in self.root.rglob('*') if path.is_file()})
        maintenance.write_handoff(self.root, candidate)
        # Replaying the first adoption must not read its own or later withdrawal lists.
        self.assertEqual(maintenance.check_continuity(self.root, first)['checked_withdrawn_sources'], 0)

    def test_reviewed_compatibility_is_explicit(self):
        record = self.package()
        old = record['methods']
        (self.root / 'framework/investment_framework.md').write_text('wording clarified threshold > 3\n')
        new = maintenance.freeze_methods(self.root, '2026-10-11', 2)
        review = self.root / 'review.md'
        review.write_text('Reviewed definitions, thresholds, actions, exceptions: unchanged')
        record['compatibility'] = [{'status': 'adopted', 'reason': 'Audited pure clarification',
                                    'methods': new, 'review': maintenance.file_ref(self.root, review, as_of='2026-10-11')}]
        maintenance.write_handoff(self.root, record)
        self.assertIsNotNone(maintenance.select_adopted(self.root, '2026-10-11', self.live_methods()))
        self.assertIsNotNone(maintenance.select_adopted(self.root, '2026-10-11', old))
        info = maintenance.diagnose_adoption(self.root, '2026-10-11', self.live_methods())
        self.assertEqual(info['reason'], 'compatible')
        self.assertEqual(info['selected_id'], record['id'])

    def test_only_restricted_observation_block_ignored(self):
        self.assertEqual(maintenance.method_fingerprint(self.state_doc(10)), maintenance.method_fingerprint(self.state_doc(11)))
        self.assertNotEqual(maintenance.method_fingerprint(self.state_doc()), maintenance.method_fingerprint(self.state_doc().replace(b'threshold > 3', b'threshold > 4')))
        legacy = b'rules and old mixed state'
        self.assertEqual(maintenance.method_fingerprint(legacy), hashlib.sha256(legacy).hexdigest())

    def test_bad_state_blocks_cannot_claim_compatibility(self):
        examples = [self.state_doc() + maintenance.END.encode(),
                    self.state_doc().replace(b'"unit": "trillion"', b'"threshold": 4'),
                    self.state_doc().replace(b'"value": 10', b'"value": {"action": "buy"}'),
                    self.state_doc().replace(b'2026-10-10', b'2026-10-12'),
                    self.state_doc().replace(b'"source_report": null', b'"source_report": "../escape"')]
        for example in examples:
            with self.subTest(example=example), self.assertRaises(ValueError):
                maintenance.method_fingerprint(example)

    def test_duplicate_keys_nan_and_unknown_undated_state(self):
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            maintenance.method_fingerprint(self.state_doc().replace(b'"value": 10', b'"value": 10, "value": 11'))
        with self.assertRaisesRegex(ValueError, 'Nonfinite'):
            maintenance.method_fingerprint(self.state_doc().replace(b'"value": 10', b'"value": NaN'))
        undated = self.state_doc().replace(b'"value": 10', b'"value": null').replace(b'"observed_at": "2026-10-10"', b'"observed_at": null').replace(b'"status": "verified"', b'"status": "unknown"')
        self.assertEqual(maintenance.method_fingerprint(undated), maintenance.method_fingerprint(self.state_doc()))

    def test_state_only_current_method_compatible_with_frozen_source(self):
        for path in (self.root / 'framework').glob('*.md'):
            path.write_bytes(self.state_doc(10))
        record = self.package()
        maintenance.write_handoff(self.root, record)
        for path in (self.root / 'framework').glob('*.md'):
            path.write_bytes(self.state_doc(11))
        self.assertIsNotNone(maintenance.select_adopted(self.root, '2026-10-11', self.live_methods()))

    def test_method_proposal_needs_operational_definition_and_cases(self):
        with self.assertRaisesRegex(ValueError, 'lacks'):
            maintenance.classify_changes([{'kind': 'method_change', 'summary': 'Add exit', 'status': 'proposed'}])
        change = {'kind': 'method_change', 'summary': 'Add exit', 'status': 'proposed'}
        change.update({key: 'documented' for key in ('definition', 'economic_reason', 'scope', 'positive_case', 'negative_case', 'boundary_case', 'compatibility_impact')})
        self.assertTrue(maintenance.classify_changes([change])['update_needed'])

    def test_trigger_is_not_completed_without_company_pair(self):
        record = self.package()
        record['rule_evaluations'] = [{'rule_id': 'D5', 'rule_status': 'adopted', 'as_of': '2026-10-11', 'result': 'triggered', 'affected_objects': ['HK-06886'], 'evidence': [record['reports']['market_research']]}]
        record['reviews'] = [{'company': 'HK-06886', 'trigger_id': 'D5', 'status': 'completed'}]
        with self.assertRaisesRegex(ValueError, 'Triggered is not completed'):
            maintenance.validate_handoff(record, self.root)
        record['reviews'][0]['status'] = 'pending'
        maintenance.validate_handoff(record, self.root)

    def test_proposed_rule_cannot_become_a_research_completion(self):
        record = self.package()
        record['rule_evaluations'] = [{'rule_id': 'new-exit', 'rule_status': 'proposed', 'as_of': '2026-10-11', 'result': 'triggered', 'affected_objects': ['HK-06886'], 'evidence': [record['reports']['market_research']]}]
        record['reviews'] = [{'company': 'HK-06886', 'trigger_id': 'new-exit', 'status': 'pending'}]
        with self.assertRaisesRegex(ValueError, 'adopted triggered'):
            maintenance.validate_handoff(record, self.root)

    def complete_record(self, valuation_date='2026-10-11'):
        record = self.package()
        folder = self.root / f'research/investment/companies/{valuation_date}/HK-06886'
        folder.mkdir(parents=True, exist_ok=True)
        report = folder / f'investment-06886-{valuation_date}-research-codex.md'
        price = folder / f'investment-06886-{valuation_date}-price-map-codex.json'
        report.write_text('\n'.join(f'## {number}. 研究章节\n可见的研究内容。' + ('\n' + ' '.join(ref['sha256'] for ref in record['methods'].values()) if number == 0 else '') for number in range(9)))
        price.write_text(json.dumps({
            'meta': {'code': '06886.HK', 'name': '离线样例', 'currency': 'HKD', 'generator': 'codex',
                     'report_path': str(report.relative_to(self.root)), 'schema_version': 'stock-research/v2',
                     'valuation_date': valuation_date},
            'price_map': {'mode': 'frozen', 'reason': '离线测试临时买入限制', 'v50': None, 'p1': None,
                          'p2': {'status': 'cancelled', 'reason': '证据缺口', 'price': None},
                          't1': {'price_condition': '待核', 'events': ['事件复核']},
                          't2': {'price_condition': '待核', 'events': ['逻辑复核']}},
            'monitoring': [{'variable': '经营证据', 'current': '待核', 'as_of': valuation_date,
                            'trigger': '新披露', 'action': '复评', 'source': '离线样例', 'next_check': '待披露'}]
        }))
        completion = {'report': maintenance.file_ref(self.root, report, as_of=valuation_date), 'price_map': maintenance.file_ref(self.root, price, as_of=valuation_date)}
        record['rule_evaluations'] = [{'rule_id': 'D5', 'rule_status': 'adopted', 'as_of': '2026-10-11', 'result': 'triggered', 'affected_objects': ['HK-06886'], 'evidence': [record['reports']['market_research']]}]
        record['reviews'] = [{'company': 'HK-06886', 'trigger_id': 'D5', 'status': 'completed', 'completion': completion, 'evidence_cutoff': '2026-10-11', 'methods': record['methods']}]
        return record

    def test_company_completion_requires_matching_pair(self):
        record = self.complete_record()
        maintenance.validate_handoff(record, self.root)
        record['reviews'][0]['company'] = 'HK-00001'
        with self.assertRaisesRegex(ValueError, 'matching scope'):
            maintenance.validate_handoff(record, self.root)

    def test_company_completion_accepts_v3_point_and_interval_without_reconstruction(self):
        record = self.complete_record()
        completion = record['reviews'][0]['completion']
        price = self.root / completion['price_map']['path']
        document = json.loads(price.read_text())
        document['meta']['schema_version'] = 'stock-research/v3'
        document['price_map']['v50'] = dict(low=10, base=20, high=30)
        for quote in ({'base': 15}, {'base': None, 'low': 10, 'high': 16}):
            with self.subTest(quote=quote):
                document['price_map']['p1'] = quote
                price.write_text(json.dumps(document))
                completion['price_map'] = maintenance.file_ref(self.root, price, as_of='2026-10-11')
                original = price.read_bytes()
                maintenance.validate_handoff(record, self.root)
                self.assertEqual(price.read_bytes(), original)

    def complete_v4_record(self):
        from scripts import research_consistency as checks
        from research_audit_fixture import audit_for
        record = self.complete_record()
        completion = record['reviews'][0]['completion']
        price = self.root / completion['price_map']['path']
        report = self.root / completion['report']['path']
        document = json.loads(price.read_text())
        document['meta']['schema_version'] = 'stock-research/v4'
        document['price_map'].pop('p2')
        document['price_map'].pop('t2')
        document['price_map']['t1'] = dict(price_condition='本轮不提供T1报价')
        document['research_controls'] = dict(entry=dict(status='blocked', refs=['offline_gate']),
                                             add=dict(status='blocked', refs=['offline_gate']),
                                             holding=dict(status='normal', refs=[]))
        document['monitoring'][0].update(id='evidence', kind='general', state='watching')
        audit = audit_for(document)
        audit['valuation'] = dict(kind='unavailable', reason='offline evidence unavailable')
        report.write_text(report.read_text() + '\n' + checks.render_report_block(audit, document))
        price.write_text(json.dumps(document))
        for key, path in (('report', report), ('price_map', price)):
            completion[key] = maintenance.file_ref(self.root, path, as_of='2026-10-11')
        return record

    def test_d5_completion_uses_company_snapshot_not_weekly_or_live_method(self):
        record = self.complete_v4_record()
        review = record['reviews'][0]
        for key, ref in review['completion'].items():
            path = self.root / ref['path']
            path.write_text(path.read_text().replace('offline_gate', 'D5:issuer'))
            review['completion'][key] = maintenance.file_ref(self.root, path, as_of=record['as_of'])
        (self.root / 'framework/investment_framework.md').write_text('<!-- d5-instance-stage: v1 -->\n')
        record['methods'] = maintenance.freeze_methods(self.root, record['as_of'], 2)
        review['compatibility_review'] = record['reports']['change_decision']
        maintenance.validate_handoff(record, self.root)
        # The same incomplete D5 instance cannot pass under a marked company snapshot.
        report = self.root / review['completion']['report']['path']
        review['methods'] = record['methods']
        report.write_text(report.read_text().replace('## 0.', '## 0. ' + review['methods']['canonical']['sha256']))
        review['completion']['report'] = maintenance.file_ref(self.root, report, as_of=record['as_of'])
        with self.assertRaisesRegex(ValueError, 'D5.clearance'):
            maintenance.validate_handoff(record, self.root)

    def test_company_completion_v4_requires_complete_valid_audit_and_visible_view(self):
        from scripts import research_consistency as checks
        for mistake in ('missing', 'legacy_audit', 'wrong_controls', 'visible_view'):
            with self.subTest(mistake=mistake):
                record = self.complete_v4_record()
                completion = record['reviews'][0]['completion']
                report = self.root / completion['report']['path']
                text = report.read_text()
                if mistake == 'missing':
                    text = text[:text.index(checks.START)]
                elif mistake == 'legacy_audit':
                    text = text.replace('stock-research-audit/v2', 'stock-research-audit/v1')
                elif mistake == 'wrong_controls':
                    text = text.replace('"status": "blocking"', '"status": "unknown"')
                else:
                    text = text.replace('| entry | blocked |', '| entry | eligible |')
                report.write_text(text)
                completion['report'] = maintenance.file_ref(self.root, report, as_of='2026-10-11')
                with self.assertRaisesRegex(ValueError, 'audit|contract mismatch|control summary|calculation view'):
                    maintenance.validate_handoff(record, self.root)
        record = self.complete_v4_record()
        report = self.root / record['reviews'][0]['completion']['report']['path']
        original = report.read_bytes()
        maintenance.validate_handoff(record, self.root)
        self.assertEqual(report.read_bytes(), original)

    def test_weekly_completion_accepts_v3_capital_bridge_and_rejects_cash_mismatch(self):
        from scripts import research_consistency as checks, research_acceptance as acceptance
        from tests.test_research_acceptance import fixture
        from research_audit_fixture import audit_for
        record = self.complete_v4_record()
        completion = record['reviews'][0]['completion']
        report = self.root / completion['report']['path']
        price = self.root / completion['price_map']['path']
        document = json.loads(price.read_text())
        document['price_map']['v50'] = dict(low=22, base=26, high=32)
        document['price_map']['p1'] = dict(base=13)
        audit = audit_for(document)
        audit['schema_version'] = 'stock-research-audit/v3'
        audit['valuation']['currency'] = 'HKD'
        for row in audit['valuation']['scenarios'].values():
            row['equity_adjustments'] = [dict(id='cash', amount=20,
                reason='net proceeds not included in operating earnings', source='offline issuer note')]
            row['equity_value'] += 20
        prefix = report.read_text().split(checks.VIEW_START)[0]
        gate = fixture()[2]
        gate['recovery']['scopes'] = copy.deepcopy(audit['release_all_of'])
        report.write_text(prefix + checks.render_report_block(audit, document)
                          + acceptance.render_block(gate, audit))
        price.write_text(json.dumps(document))
        for key, path in (('report', report), ('price_map', price)):
            completion[key] = maintenance.file_ref(self.root, path, as_of='2026-10-11')
        original_report, original_price = report.read_bytes(), price.read_bytes()
        maintenance.write_handoff(self.root, record)
        selected = maintenance.select_adopted(self.root, '2026-10-11', self.live_methods())
        self.assertEqual(selected['record']['reviews'][0]['status'], 'completed')
        self.assertEqual(report.read_bytes(), original_report)
        self.assertEqual(price.read_bytes(), original_price)
        # Fresh source hash cannot make inconsistent cash a valid completion.
        text = report.read_text()
        self.assertIn('"amount": 20', text)
        report.write_text(text.replace('"amount": 20', '"amount": 40', 1))
        completion['report'] = maintenance.file_ref(self.root, report, as_of='2026-10-11')
        with self.assertRaisesRegex(ValueError, 'equity_value'):
            maintenance.validate_handoff(record, self.root)

    def test_weekly_v4_dcf_completion_and_state_only_compatibility(self):
        from scripts import research_consistency as checks, research_acceptance as acceptance
        from tests.test_research_acceptance import fixture
        from test_research_consistency import ValuationAuditTests
        record = self.complete_v4_record()
        completion = record['reviews'][0]['completion']
        report = self.root / completion['report']['path']
        price = self.root / completion['price_map']['path']
        original = json.loads(price.read_text())
        audit, document = ValuationAuditTests().dcf_example()
        document['meta'] = original['meta']
        audit['identity'] = {k:document['meta'][k] for k in audit['identity']}
        audit['valuation']['currency'] = document['meta']['currency']
        audit['valuation_review']['market_check']['as_of'] = document['meta']['valuation_date']
        prefix = report.read_text().split(checks.VIEW_START)[0]
        gate = fixture()[2]
        gate['recovery']['scopes'] = copy.deepcopy(audit['release_all_of'])
        report.write_text(prefix + checks.render_report_block(audit, document)
                          + acceptance.render_block(gate, audit))
        price.write_text(json.dumps(document))
        for key, path in (('report',report), ('price_map',price)):
            completion[key] = maintenance.file_ref(self.root, path, as_of='2026-10-11')
        before = report.read_bytes(), price.read_bytes()
        maintenance.write_handoff(self.root, record)
        selected = maintenance.select_adopted(self.root, '2026-10-11', self.live_methods())
        self.assertEqual(selected['record']['reviews'][0]['status'], 'completed')
        self.assertEqual((report.read_bytes(), price.read_bytes()), before)
        # Rehashing a corrupt DCF does not make it a valid weekly completion.
        text = report.read_text().replace('"capex": 0', '"capex": 1', 1)
        report.write_text(text)
        completion['report'] = maintenance.file_ref(self.root, report, as_of='2026-10-11')
        with self.assertRaisesRegex(ValueError, 'equity_value'):
            maintenance.validate_handoff(record, self.root)

    def test_weekly_capital_and_dcf_contracts_require_acceptance_and_lifecycle(self):
        from scripts import research_consistency as checks, research_acceptance as acceptance
        from tests.research_audit_fixture import valuation_review_for
        from tests.test_research_acceptance import fixture
        for schema in ('stock-research-audit/v3', 'stock-research-audit/v4', 'stock-research-audit/v5', 'stock-research-audit/v6', 'stock-research-audit/v7'):
            for missing in (None, 'acceptance', 'lifecycle'):
                with self.subTest(schema=schema, missing=missing):
                    record = self.complete_v4_record()
                    completion = record['reviews'][0]['completion']
                    report = self.root / completion['report']['path']
                    document = json.loads((self.root / completion['price_map']['path']).read_text())
                    audit = checks.extract_audit(report.read_text())
                    audit['schema_version'] = schema
                    if schema in checks.VALUATION_SCHEMAS:
                        audit['valuation_review'] = valuation_review_for(document)
                    if schema in checks.INPUT_BRIDGES_SCHEMAS:
                        from tests.research_audit_fixture import input_basis_for
                        audit['valuation_review']['input_basis'] = input_basis_for(document)
                        for risk in audit['risks']: risk['economic_key'] = risk['id']
                    if schema == checks.SCHEMA:
                        from tests.research_audit_fixture import neutral_review_for
                        audit['valuation_review']['neutral_review'] = neutral_review_for(audit, document)
                    if schema in checks.AVAILABILITY_SCHEMAS:
                        audit['valuation_review']['availability_review'] = dict(
                            decision_reason='offline missing evidence; no adopted quote',
                            attempts=[dict(inputs=['capital'], method='offline net asset alternative',
                                bounds_or_failure='no claim perimeter in offline source',
                                impact='unbounded claim may exhaust equity', conclusion='unavailable')],
                            diagnostic_summary='offline control-only fixture; no conditional price asserted',
                            next_evidence='offline company thesis review')
                    if missing == 'lifecycle':
                        for row in audit['constraints']:
                            row.pop('lifecycle')
                    body = report.read_text().split(checks.VIEW_START)[0]
                    body += checks.render_report_block(audit, document)
                    if missing != 'acceptance':
                        gate = fixture()[2]
                        gate['recovery']['scopes'] = copy.deepcopy(audit['release_all_of'])
                        body += acceptance.render_block(gate, audit)
                    report.write_text(body)
                    completion['report'] = maintenance.file_ref(self.root, report, as_of='2026-10-11')
                    if missing is None:
                        original = report.read_bytes()
                        maintenance.validate_handoff(record, self.root)
                        self.assertEqual(report.read_bytes(), original)
                    else:
                        with self.assertRaisesRegex(ValueError, missing):
                            maintenance.validate_handoff(record, self.root)

    def test_completion_rejects_meta_only_wrong_identity_and_invisible_sections(self):
        for mistake in ('meta_only', 'wrong_code', 'wrong_generator', 'commented', 'empty_sections'):
            with self.subTest(mistake=mistake):
                record = self.complete_record()
                completion = record['reviews'][0]['completion']
                price = self.root / completion['price_map']['path']
                report = self.root / completion['report']['path']
                document = json.loads(price.read_text())
                if mistake == 'meta_only':
                    document = {'meta': document['meta']}
                elif mistake == 'wrong_code':
                    document['meta']['code'] = '00001.HK'
                elif mistake == 'wrong_generator':
                    document['meta']['generator'] = 'claude'
                elif mistake == 'commented':
                    report.write_text('<!--' + report.read_text() + '-->')
                else:
                    report.write_text('\n'.join(f'## {i}. 空章' for i in range(9)))
                price.write_text(json.dumps(document))
                completion['price_map'] = maintenance.file_ref(self.root, price, as_of='2026-10-11')
                completion['report'] = maintenance.file_ref(self.root, report, as_of='2026-10-11')
                with self.assertRaises(ValueError):
                    maintenance.validate_handoff(record, self.root)

    def test_completed_report_must_cover_trigger_and_method(self):
        record = self.complete_record()
        record['reviews'][0]['evidence_cutoff'] = '2026-10-09'
        with self.assertRaisesRegex(ValueError, 'trigger evidence'):
            maintenance.validate_handoff(record, self.root)
        record['reviews'][0]['evidence_cutoff'] = '2026-10-11'
        (self.root / 'framework/investment_framework.md').write_text('new method')
        record['reviews'][0]['methods'] = maintenance.freeze_methods(self.root, '2026-10-11', 2)
        with self.assertRaisesRegex(ValueError, 'method provenance|method compatibility'):
            maintenance.validate_handoff(record, self.root)

    def test_report_method_hash_cannot_be_relabelled_in_handoff(self):
        record = self.complete_record()
        review = record['reviews'][0]
        report = self.root / review['completion']['report']['path']
        report.write_text(report.read_text().replace(record['methods']['canonical']['sha256'], '0' * 64))
        review['completion']['report'] = maintenance.file_ref(self.root, report, as_of='2026-10-11')
        with self.assertRaisesRegex(ValueError, 'method provenance'):
            maintenance.validate_handoff(record, self.root)

    def test_empty_withdrawal_is_not_a_successful_revocation(self):
        with self.assertRaisesRegex(ValueError, 'explicit target'):
            maintenance.validate_handoff(self.package(status='withdrawn'), self.root)

    def test_explicit_withdrawal_rechecked_during_research(self):
        first = self.package('2026-10-09')
        maintenance.write_handoff(self.root, first)
        unrelated = self.package('2026-10-10')
        maintenance.write_handoff(self.root, unrelated)
        self.assertEqual(maintenance.check_adoption_lifecycle(self.root, '2026-10-11', first)['status'], 'active')
        correction = self.package(supersedes=[first['id']])
        maintenance.write_handoff(self.root, correction)
        self.assertEqual(maintenance.check_adoption_lifecycle(self.root, '2026-10-11', first)['status'], 'superseded')
        withdrawn = self.package(revision=2, status='withdrawn')
        withdrawn['withdrawn_sources'] = [first['reports']['market_research']]
        maintenance.write_handoff(self.root, withdrawn)
        self.assertEqual(maintenance.check_adoption_lifecycle(self.root, '2026-10-11', first)['status'], 'withdrawn')
        self.assertEqual(maintenance.check_adoption_lifecycle(self.root, '2026-10-09', first)['status'], 'active')

    def test_discovery_strict_track_dates_and_revision(self):
        official = maintenance.weekly_path(self.root, '2026-10-11', 'market-research')
        official.parent.mkdir(parents=True)
        for name in (official.name, 'investment-2026-10-11-market-research-r2.md',
                     'investment-2026-10-11-market-research-r10.md', '2026-10-11-market-research.md',
                     'investment-2026-10-11-market-research-r1.md', 'investment-2026-10-12-market-research.md',
                     'investment-2026-10-11-market-research.md.partial'):
            (official.parent / name).write_text('report')
        found = maintenance.discover_reports(self.root, 'market-research')
        self.assertEqual([p.name for p in found], [official.name, 'investment-2026-10-11-market-research-r2.md', 'investment-2026-10-11-market-research-r10.md'])
        self.assertEqual(maintenance.discover_reports(self.root, 'market-research', before='2026-10-11'), [])
        self.assertEqual(maintenance.next_revision(self.root, '2026-10-11'), 11)

    def test_supersession_cannot_point_to_unknown_record(self):
        record = self.package(supersedes=['missing'])
        with self.assertRaisesRegex(ValueError, 'missing'):
            maintenance.write_handoff(self.root, record)
        self.legacy_handoff(record)
        with self.assertRaisesRegex(ValueError, 'missing'):
            maintenance.select_adopted(self.root, '2026-10-11', self.live_methods())


class RepairExitTests(unittest.TestCase):
    days = ['2026-10-09', '2026-10-12', '2026-10-13']

    def rows(self):
        return [{'date': day, 'turnover_trillion': 1.7, 'margin_change_yi': -149,
                 'star50_close': 1516.2, 'margin_basis': 'complete_daily_change',
                 'index_basis': 'official_close'} for day in self.days]

    def test_positive_and_inclusive_index_boundary(self):
        self.assertEqual(maintenance.evaluate_repair_exit(self.rows(), self.days, calendar=self.days), 'met')

    def test_strict_volume_and_margin_boundaries(self):
        for key, value in [('turnover_trillion', 1.6), ('margin_change_yi', -150), ('star50_close', 1516.19)]:
            rows = self.rows()
            rows[0][key] = value
            with self.subTest(key=key):
                self.assertEqual(maintenance.evaluate_repair_exit(rows, self.days, calendar=self.days), 'not_met')

    def test_missing_and_known_failure_do_not_become_pass(self):
        rows = self.rows()
        rows[0]['margin_change_yi'] = None
        self.assertEqual(maintenance.evaluate_repair_exit(rows, self.days, calendar=self.days), 'unknown')
        rows[1]['turnover_trillion'] = 1.5
        self.assertEqual(maintenance.evaluate_repair_exit(rows, self.days, calendar=self.days), 'not_met')
        self.assertEqual(maintenance.evaluate_repair_exit(self.rows()[:2], self.days, calendar=self.days), 'unknown')

    def test_calendar_rejects_skipped_session_and_missing_calendar(self):
        with self.assertRaisesRegex(ValueError, 'calendar required'):
            maintenance.evaluate_repair_exit(self.rows(), self.days)
        days = ['2026-10-09', '2026-10-13', '2026-10-14']
        with self.assertRaisesRegex(ValueError, 'skips'):
            maintenance.evaluate_repair_exit([], days, calendar=['2026-10-09', '2026-10-12', '2026-10-13', '2026-10-14'])

    def test_reject_proxy_intraday_wrong_date_duplicate_nonfinite(self):
        for key, value in [('margin_basis', 'financing_proxy'), ('index_basis', 'intraday'),
                           ('date', '2026-10-08'), ('turnover_trillion', float('nan'))]:
            rows = self.rows()
            rows[0][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                maintenance.evaluate_repair_exit(rows, self.days, calendar=self.days)
        with self.assertRaises(ValueError):
            maintenance.evaluate_repair_exit(self.rows() + self.rows()[:1], self.days, calendar=self.days)


if __name__ == '__main__':
    unittest.main()
