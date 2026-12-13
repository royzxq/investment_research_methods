"""Restore a completed staged delivery without relaunching or rewriting history."""
import errno
from datetime import timedelta
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tests'))
import test_research_runner as fixture
import test_research_dsh as dsh_fixture
from scripts import research_runner as runner, research_recovery as recovery, earnings_scorecard as scores
from scripts import research_runtime as runtime, research_coze as coze
from scripts import investment_review_reconcile as reconcile, investment_weekly_feedback as feedback


class PublicationRestoreTests(unittest.TestCase):
    def setUp(self):
        f=self.f=fixture.ResearchRunnerTests('runTest');f.setUp();self.addCleanup(f.doCleanups)
        for name in ('root','methods','exchange','pack','request_path','fake'):
            setattr(f,name,getattr(f,name).resolve())
        f.request.update(schema_version='stock-research-request/v2',generators=['codex','dsh'])
        f.request['tasks'][0]['data_pack_meta']['research_trigger']={'event_key':'original-event'}
        f.write_request()
        config=runtime.load_config();profile=runtime.default_profile('dsh')
        config['profiles'].append(profile);config['active']['dsh']=profile['profile_id']
        original=runner.write_new
        def collide(path,raw):
            if path.as_posix().endswith('/runner/research-validation.json'):
                agent=path.parent.parent/'research-validation.json'
                agent.write_text('{"agent_self_check":true}')
                raise FileExistsError(errno.EEXIST,'File exists',str(agent))
            original(path,raw)
        # Reproduce an already-frozen historical parallel batch: Codex publication
        # failed while the other seat independently completed before sequencing.
        snapshot_writer=runner.write_framework_snapshot
        def legacy_snapshot(*args,**kwargs):
            kwargs['evidence_workflow']=None
            return snapshot_writer(*args,**kwargs)
        with patch.object(runner,'write_new',side_effect=collide), \
                patch.object(runner,'write_framework_snapshot',side_effect=legacy_snapshot):
            result=runner.run_batch(f.request_path,f.methods,generator='codex',cli=str(f.fake),timeout=5,runtime_config=config)
        self.run=result.parent;self.folder=self.run/'execution/SH-600066/codex'
        self.assertEqual(recovery.read(result)['results'][0]['status'],'failed')
        dsh=f.root/'fake-dsh';dsh.write_text(dsh_fixture.build_fake_dsh_cli());dsh.chmod(0o700)
        with patch.dict(os.environ,{'DEEPSEEK_API_KEY':'offline-fixture'}):
            other=runner.run_batch(f.request_path,f.methods,generator='dsh',cli=str(dsh),timeout=5,runtime_config=config)
        self.assertEqual(recovery.read(other)['results'][0]['status'],'completed')
        native=self.folder/'queue-result.json';runner.write_new(native,result.read_bytes())
        self.base=f.methods/'output/research_queue/sealed'/('a'*32+'-SH-600066.json')
        seal=dict(schema_version='research-sealed/v2',task_id='SH-600066',batch_id='a'*32,
            event_key='original-event',request=str(f.request_path),request_sha256=f.sha(f.request_path),
            budget_date=f.request['valuation_date'],results=[dict(generator=g,
                manifest=p.relative_to(f.methods).as_posix(),manifest_sha256=f.sha(p),actual_model=None)
                for g,p in [('codex',native),('dsh',other)]])
        runner.write_new(self.base,runner.encode(seal))
        self.protected={p:p.read_bytes() for p in f.methods.rglob('*') if p.is_file()}

    def restore(self):
        return recovery.restore_publication(self.base,self.f.exchange,self.f.methods,
            authorization='Human requested restore of exact staged Codex bytes, without new research')

    def test_restore_rechecks_monitoring_quality_of_original_bound_artifact(self):
        malformed = fixture.FAKE_CLI.replace('receipt_price=price',
            "doc['monitoring'][0]['source']='; ;'\nreceipt_price=price")
        other = PublicationRestoreTests('runTest')
        try:
            # Simulate a previous process that reached publication with a weak
            # monitor. All original artifact hashes and native receipts agree.
            with patch.object(fixture, 'FAKE_CLI', malformed), \
                    patch.object(dsh_fixture, 'build_fake_dsh_cli',
                                 return_value=dsh_fixture.build_fake_dsh_cli(malformed)), \
                    patch.object(runner, 'validate_monitoring_delivery', return_value=None):
                other.setUp()
            with self.assertRaisesRegex(ValueError, 'source'):
                other.restore()
            candidate = recovery.read(other.folder/'candidate-result.json')['results'][0]
            self.assertFalse((other.f.methods/candidate['price_map']['path']).exists())
            context = recovery.load_base(other.base, other.f.methods, other.f.exchange)
            with self.assertRaisesRegex(ValueError, 'source'):
                recovery.validate_completed(context, other.f.methods,
                    other.run/'execution/SH-600066/dsh')
        finally:
            other.doCleanups()

    def test_recovery_rechecks_frozen_audit_version_lifecycle_and_acceptance(self):
        cases = [('publisher_control', 'PUBLICATION_PRICE_UNAVAILABLE is publisher-owned'),
                 ('frozen_v3_audit', 'frozen audit contract'),
                 ('frozen_v4_audit', 'frozen audit contract'),
                 ('missing_lifecycle', 'explicit lifecycle'),
                 ('missing_acceptance', 'acceptance')]
        for mode, error in cases:
            other = PublicationRestoreTests('runTest')
            try:
                # All hashes and native receipts bind these exact invalid bytes.
                # Simulate a prior process that failed to enforce its v8 gates;
                # recovery must independently reject it on both actual paths.
                malformed = fixture.FAKE_CLI.replace("mode=os.environ.get('MOCK_MODE','success')", f'mode={mode!r}')
                with patch.object(fixture, 'FAKE_CLI', malformed), \
                        patch.object(dsh_fixture, 'build_fake_dsh_cli',
                                     return_value=dsh_fixture.build_fake_dsh_cli(malformed)), \
                        patch.object(runner.research_consistency, 'validate_report',
                                     return_value={'status': 'passed'}):
                    other.setUp()
                context = recovery.load_base(other.base, other.f.methods, other.f.exchange)
                with self.subTest(mode=mode, path='completed'), self.assertRaisesRegex(ValueError, error):
                    recovery.validate_completed(context, other.f.methods,
                        other.run/'execution/SH-600066/dsh')
                with self.subTest(mode=mode, path='publication'):
                    with self.assertRaisesRegex(ValueError, error):
                        other.restore()
                    candidate = recovery.read(other.folder/'candidate-result.json')['results'][0]
                    self.assertFalse((other.f.methods/candidate['report']['path']).exists())
            finally:
                other.doCleanups()

    def test_older_frozen_contracts_restore_without_version_upgrade(self):
        for contract in (runner.VALUATION_CONTROLS_CONTRACT, runner.CAPITAL_CONTROLS_CONTRACT, runner.QUALITY_CONTROLS_CONTRACT):
            other = PublicationRestoreTests('runTest')
            try:
                with patch.object(runner, 'NEW_CONTRACT', contract):
                    other.setUp()
                context = recovery.load_base(other.base, other.f.methods, other.f.exchange)
                recovery.validate_completed(context, other.f.methods,
                    other.run/'execution/SH-600066/dsh')
                with patch.object(runner, 'run_provider', side_effect=AssertionError('no new research')):
                    other.restore()
                self.assertEqual({p: p.read_bytes() for p in other.protected}, other.protected)
                self.assertEqual(recovery.read(other.run/'framework-snapshot/manifest.json')['research_validation'],
                                 contract['audit_schema'])
            finally:
                other.doCleanups()

    def test_restore_preserves_history_existing_opinion_and_native_bytes_then_replays(self):
        with patch.object(runner,'run_provider',side_effect=AssertionError('no research launch')):
            wrapper=self.restore()
            self.assertEqual(self.restore(),wrapper)
        base,private,value=recovery.load_supplement(wrapper,self.f.methods,self.f.exchange)
        self.assertEqual(base,self.base)
        before=recovery.read(base);after=recovery.read(private)
        self.assertEqual(after['results'][1],before['results'][1])
        self.assertEqual(value['results'],before['results'])
        self.assertEqual(value['recovered_generators'],['codex'])
        context=coze.load_base(wrapper,self.f.methods,self.f.exchange)
        self.assertEqual(set(context['documents']),{'codex','dsh'})
        self.assertEqual({p:p.read_bytes() for p in self.protected},self.protected)
        candidate=recovery.read(self.folder/'candidate-result.json')['results'][0]
        for key in ('report','price_map'):
            self.assertEqual(recovery.sha(self.f.methods/candidate[key]['path']),candidate[key]['sha256'])
        all_bytes={p:p.read_bytes() for p in self.f.methods.rglob('*') if p.is_file()}
        self.restore()
        self.assertEqual({p:p.read_bytes() for p in all_bytes},all_bytes)
        # A sealed historical acceptance must survive later OS PID reuse.
        with patch.object(runner,'group_alive',return_value=True):
            self.assertEqual(self.restore(),wrapper)

    def test_staged_tamper_fails_before_publication(self):
        candidate=recovery.read(self.folder/'candidate-result.json')['results'][0]
        staged=runner.staging_root(self.f.methods,self.f.request,self.f.request['tasks'][0],'codex')
        report=staged/candidate['report']['path'];report.write_bytes(report.read_bytes()+b'\ntampered')
        with self.assertRaisesRegex(ValueError,'hash|sha256'):
            self.restore()
        self.assertFalse((self.f.methods/candidate['report']['path']).exists())

    def test_forecast_receipt_dates_restored_bytes_at_publication(self):
        candidate = recovery.read(self.folder/'candidate-result.json')['results'][0]
        later = scores.cutoff(candidate['completed_at']) + timedelta(days=2)
        with patch.object(runner, 'stamp', return_value=later.isoformat()):
            wrapper = self.restore()
        report = self.f.methods/candidate['report']['path']
        card = scores.extract(report.read_text())
        digest = candidate['report']['sha256']
        self.assertEqual(scores.completion(self.f.methods, report, digest, card), later.isoformat())
        self.assertIsNone(scores.completion(self.f.methods, report, '0'*64, card))
        _, _, _, result = recovery.publication_seals(wrapper, self.f.methods)
        doc = recovery.read(result)
        doc['created_at'] = candidate['completed_at']
        result.write_bytes(runner.encode(doc))
        with self.assertRaisesRegex(ValueError, 'result binding'):
            scores.completion(self.f.methods, report, digest, card)
        with self.assertRaisesRegex(ValueError, 'result binding'):
            feedback._receipt(self.run, self.f.methods, 'SH-600066', 'codex',
                              candidate['report'], candidate['price_map'], later)

    def test_weekly_and_reconcile_use_sealed_restoration_at_publication(self):
        root = self.f.methods
        candidate, = recovery.read(self.folder / 'candidate-result.json')['results']
        published_at = scores.cutoff(candidate['completed_at']) + timedelta(days=2)
        with patch.object(runner, 'stamp', return_value=published_at.isoformat()):
            wrapper = self.restore()
        _, _, _, receipt = recovery.publication_seals(wrapper, root)
        self.assertFalse((self.folder / 'accepted.json').exists())
        self.assertFalse((self.folder / 'retry-1' / 'accepted.json').exists())

        after = scores.cutoff('2026-10-05')
        before_publication = published_at - timedelta(microseconds=1)
        early = feedback.collect(root, after, before_publication)
        self.assertEqual([row['generator'] for row in early['deliveries']], ['dsh'])
        self.assertEqual(early['gaps'], [])

        weekly = feedback.collect(root, after, published_at)
        self.assertEqual(weekly['gaps'], [])
        self.assertEqual((weekly['new_reports'], weekly['new_forecasts'], weekly['comparable_groups']),
                         (2, 4, 1))
        self.assertEqual(weekly['groups'][0]['generators'], ['codex', 'dsh'])
        codex, = (row for row in weekly['deliveries'] if row['generator'] == 'codex')
        self.assertEqual(codex['receipt'], receipt.relative_to(root).as_posix())
        self.assertEqual(codex['research_at'], published_at.isoformat())
        self.assertEqual((codex['report'], codex['price_map']), (candidate['report'], candidate['price_map']))

        price = root / candidate['price_map']['path']
        with self.assertRaisesRegex(ValueError, 'found 0'):
            reconcile._delivery(root, price, before_publication, {})
        delivery = reconcile._delivery(root, price, published_at, {})
        self.assertEqual(delivery['receipt'], recovery.descriptor(receipt, root))
        self.assertEqual(delivery['research_at'], published_at.isoformat())

        with self.assertRaises(feedback.NoPairedReceipt):
            feedback._receipt(self.run, root, 'SH-600066', 'codex', candidate['report'],
                              dict(candidate['price_map'], sha256='0' * 64), published_at)

        wrapper.unlink()
        with self.assertRaises(feedback.NoPairedReceipt):
            feedback._receipt(self.run, root, 'SH-600066', 'codex',
                              candidate['report'], candidate['price_map'], published_at)

    def test_changed_native_runtime_or_occupied_target_is_rejected(self):
        runtime_path=self.folder/'jev-runtime-prompt.txt';original=runtime_path.read_bytes()
        runtime_path.write_bytes(original+b'changed')
        with self.assertRaisesRegex(ValueError,'execution inputs'):
            self.restore()
        runtime_path.write_bytes(original)
        candidate=recovery.read(self.folder/'candidate-result.json')['results'][0]
        target=self.f.methods/candidate['report']['path'];target.parent.mkdir(parents=True,exist_ok=True)
        target.write_text('other existing report')
        with self.assertRaisesRegex(ValueError,'hash|sha256'):
            self.restore()
        self.assertEqual(target.read_text(),'other existing report')

    def test_live_or_nonzero_original_cannot_be_restored(self):
        with patch.object(runner,'group_alive',return_value=True),self.assertRaisesRegex(ValueError,'stopped'):
            self.restore()
        process=self.folder/'process.json';value=recovery.read(process);value['exit_code']=3
        process.write_bytes(runner.encode(value))
        with self.assertRaisesRegex(ValueError,'exit-zero'):
            self.restore()
