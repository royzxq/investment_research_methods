"""Quality gates for supplementary opinions without independent trading quotes."""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from scripts import research_brief as brief, research_runtime as runtime


class BriefTests(unittest.TestCase):
    def setUp(self):
        self.task = dict(name='示例公司', task_id='SH-600000', code='600000.SH', data_pack_meta={},
                         data_pack=dict(path='pack.txt',sha256='b'*64))
        self.request = dict(batch_id='a'*32, valuation_date='2026-12-24')
        self.bundle = dict(facts=[dict(id='F1')])
        self.digest = 'c'*64
        self.route = dict(review=dict(mode='counter',question='如何验证产能释放？'))

    def example(self, name):
        prompt = brief.prompt(self.request,self.task,name,self.digest,self.route)
        note = json.loads(prompt.decode().splitlines()[-2])
        for key in brief.TEXT:
            note[key] = '按已核公告 F1 的披露检验该项假设 ' + key
        note.update(evidence=['F1'])
        if name == 'grok':
            note['valuation'].update(low=15,base=20,high=25,calculation='每股收益2元乘以10倍')
        return note

    def check(self, note, name='grok'):
        brief.validate(note,Path('.'),self.task,self.bundle,self.digest,self.route,self.request['valuation_date'],name)

    def test_full_when_due_active_controls_or_replacing_grok(self):
        def check(prior=None, controls=None, role='grok', attempt=1, fallback=None):
            return brief.eligible(dict(briefs=True,d5_instances=True,earnings_input=prior,
                                       decision_review=dict(constraints=controls)),role,attempt,fallback,False)
        self.assertTrue(check())
        self.assertTrue(check(role='dsh'))
        self.assertFalse(check(role='codex'))
        for key in ('due','earnings_trigger','unverified_reports'):
            self.assertFalse(check({key:True}))
        self.assertFalse(check(controls=[{'status':'blocking'}]))
        self.assertFalse(check(role='dsh',fallback={'cause':'quota'}))
        self.assertFalse(check(attempt=2))
        self.assertFalse(runtime.brief_enabled(dict(synthesis=runtime.SYNTHESIS)))

    def test_unbound_evidence_new_blocks_or_infeasible_range_force_full(self):
        note = self.example('grok')
        self.check(note)
        for edit in (dict(valuation=None),dict(valuation=dict(note['valuation'],low=30)),
                     dict(valuation=dict(note['valuation'],currency='HKD')),dict(bundle_sha256='wrong'),
                     dict(evidence=[]), dict(evidence=['unbound']),dict(escalate=True),
                     dict(checks=dict(note['checks'],entry='escalate')),dict(counterevidence='无'),
                     dict(p1=12),dict(evidence=[dict(path='../x.txt',sha256='c'*64,url='https://test/a',
                          locator='page 1',as_of='2026-12-24',quote='test')])):
            with self.subTest(edit=edit), self.assertRaises(ValueError):
                self.check(dict(note,**edit))

    def test_filter_only_unused_verified_ids_after_receipt_binding(self):
        for producer in ('dsh', 'grok'):
            with self.subTest(producer=producer), tempfile.TemporaryDirectory() as tmp:
                folder = Path(tmp)
                source = folder/brief.FILES[producer]
                source.parent.mkdir(parents=True)
                ids = [f'F{i}' for i in range(1, 51)]
                facts = folder/'bundle.json'
                facts.write_text(json.dumps(dict(facts=[dict(id=i) for i in ids])))
                digest = hashlib.sha256(facts.read_bytes()).hexdigest()
                note = dict(self.example(producer), bundle_sha256=digest, evidence=ids)
                note['impact'] += ' F20 F15a F30_'
                self.assertEqual(brief.cited_evidence(note, set(ids)), ['F1', 'F20'])
                if producer == 'grok':
                    note['valuation']['calculation'] += ' 与 F24 一致'
                    self.assertEqual(brief.cited_evidence(note, set(ids)), ['F1', 'F20', 'F24'])
                def deliver(value):
                    source.write_text(json.dumps(value))
                    checksum = hashlib.sha256(source.read_bytes()).hexdigest()
                    receipt = dict(brief.identity(self.request,self.task,producer), report_path=None,
                                   price_map_path=None, status='completed', reason=None,
                                   summary=('Grok draft SHA256 ' if producer=='grok' else '') + checksum)
                    result = brief.accepted(folder, folder, self.request, self.task, producer, receipt,
                                            facts, digest, self.route, 'start', 'end')
                    self.assertEqual(result['brief']['sha256'], checksum)
                    self.assertEqual(json.loads(source.read_bytes()), value)
                deliver(note)
                for edit in (dict(evidence=ids+['F999']), dict(evidence=ids+[{}]), dict(evidence=['F2']),
                             dict(impact=' '.join(ids))):
                    with self.assertRaises(ValueError):
                        deliver(dict(note, **edit))
                for edit, cause in [(dict(escalate=True), 'producer_escalation'),
                                    (dict(checks=dict(note['checks'], add='escalate')), 'risk_check')]:
                    with self.assertRaises(brief.ReviewRequired) as exc:
                        deliver(dict(note, **edit))
                    self.assertEqual(exc.exception.outcome, cause)

    def test_local_excerpt_requires_a_permitted_filename_and_frozen_contents(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            evidence = folder/'stock-workspace/agent/evidence'
            evidence.mkdir(parents=True)
            raw = b'issuer disclosure'
            source = dict(path='agent/evidence/1.txt', sha256=hashlib.sha256(raw).hexdigest(),
                          url='https://issuer.example/report', locator='p1', quote=raw.decode(),
                          as_of='2026-12-23')
            note = dict(self.example('grok'), evidence=[source])
            def verify():
                brief.validate(note, folder, self.task, self.bundle, self.digest, None,
                               self.request['valuation_date'], 'grok')
            for name in ('1.txt', '4.txt'):
                (evidence/name).write_bytes(raw)
            verify()
            for key, invalid in [('path', 'agent/evidence/4.txt'), ('as_of', '2026-12-25'),
                                 ('quote', 'unavailable')]:
                note['evidence'] = [dict(source, **{key: invalid})]
                with self.subTest(key=key), self.assertRaises(ValueError):
                    verify()
            note['evidence'] = [source]
            (evidence/'1.txt').write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError, 'hash mismatch'):
                verify()

    def test_dsh_cannot_change_question_mode_or_insert_valuation(self):
        note = self.example('dsh')
        self.check(note,'dsh')
        for edit in (dict(question='改写问题'),dict(mode='independent'),dict(valuation={'base':2})):
            with self.assertRaises(ValueError):
                self.check(dict(note,**edit),'dsh')

    def test_focused_dsh_bounds_require_evidence_and_never_cancel_escalation(self):
        self.route['review'].update(schema_version=runtime.FOCUSED_REVIEW, kind='rebuild',
                                    mode='independent', test='初审不传递的私人目标')
        note = self.example('dsh')
        self.assertEqual(note['resolution'], 'answered')
        self.check(note,'dsh')
        bounded = dict(note, resolution='bounded', impact='按 F1 将本期增量应付全扣作为最差边界。',
                       uncertainty='年报核对期后结算，账期缩短时重算现金压力。')
        self.check(bounded,'dsh')
        self.assertNotIn(self.route['review']['test'],
                         brief.prompt(self.request,self.task,'dsh',self.digest,self.route).decode())
        for change, expected in [(dict(escalate=True), 'producer_escalation'),
                                 (dict(resolution='material_gap'), 'material_gap'),
                                 (dict(resolution='reprice'), 'reprice'),
                                 *((dict(checks=dict(note['checks'], **{scope:'escalate'})), 'risk_check')
                                   for scope in brief.CONTROLS)]:
            with self.subTest(change=change), self.assertRaises(brief.ReviewRequired) as exc:
                self.check(dict(bounded, **change),'dsh')
            self.assertEqual(exc.exception.outcome, expected)
        for change in [dict(resolution=None), dict(resolution='ignore'), dict(evidence=[]),
                       dict(evidence=['F999']), dict(valuation={}), dict(uncertainty='待核')]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.check(dict(bounded, **change),'dsh')
        self.route['review']['kind'] = 'hard_risk'
        self.assertFalse(brief.eligible(dict(briefs=True),'dsh',1,None,False,self.route))
        with self.assertRaisesRegex(ValueError, 'full research'):
            self.check(bounded,'dsh')
