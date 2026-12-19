import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts import research_sol_pilot as pilot, research_sol_pilot_metrics as metrics
from scripts.research_scheduler import atomic_json


class SolPilotTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.day = '2026-12-12'
        self.run = self.root/'output/runs/investment'/self.day/('a'*32)
        self.plan = self.run/'framework-snapshot/execution-plan.json'
        profile = {'models':{'main':{'model':pilot.ASTRA,'effort':'xhigh'}},
                   'tools':{'stock_disclosures':'stock-analysis-v1'}}
        atomic_json(self.plan, {'profiles':{'codex':profile}})
        self.tasks = [dict(task_id='SH-60000'+str(i),data_pack_meta={'research_route':{'strategy':'dividend'}})
                      for i in range(5)]
        self.request = dict(valuation_date=self.day,tasks=self.tasks)
        self.raw = json.dumps(self.request).encode()
        (self.run/'request.json').write_bytes(self.raw)
        self.jobs = [(t,'codex',self.request,self.raw,self.run) for t in self.tasks]
        self.state = self.root/pilot.STATE

    def arm(self):
        atomic_json(self.state,dict(schema=pilot.SCHEMA,start_on=self.day,status='armed'))

    def test_claims_once_from_the_scheduled_batch_only(self):
        pilot.bind(self.root,self.jobs,self.day,atomic_json)
        self.assertFalse(self.state.exists())
        self.arm()
        pilot.bind(self.root,self.jobs,'2026-12-11',atomic_json)
        self.assertEqual(pilot.read(self.state)['status'],'armed')
        (self.run/'execution'/self.tasks[0]['task_id']/'codex').mkdir(parents=True)
        (self.run/'execution'/self.tasks[0]['task_id']/'codex/launched.json').touch()
        pilot.bind(self.root,self.jobs,self.day,atomic_json)
        raw=self.state.read_bytes()
        state=pilot.read(self.state)
        self.assertEqual(list(state['groups'].values()).count('sol_astra'),2)
        self.assertEqual(list(state['groups'].values()).count('astra'),2)
        self.assertNotIn(self.tasks[0]['task_id'],state['groups'])
        self.assertIsNone(pilot.group_for(self.root,self.run,b'changed',self.tasks[1]))
        pilot.bind(self.root,[],self.day,atomic_json)
        self.assertEqual(raw,self.state.read_bytes())

    def test_filing_selection_uses_cutoff_and_preserves_adverse_older_items(self):
        rows=[dict(title=t,date=d,document_url=str(i)) for i,(t,d) in enumerate(
              [('处罚',self.day)]+[('普通公告','2026-12-11')]*7+[('担保','2026-11-22'),('年度报告','2026-11-01')])]
        selected=pilot.choose_filings({'filings':rows},self.day)
        self.assertEqual(len(selected),6)
        self.assertIn(rows[-2],selected)
        self.assertIn(rows[-1],selected)
        self.assertNotIn(rows[0],selected)

    def test_meeting_pairs_keep_adverse_filing_accounts_and_recent_business_updates(self):
        def filing(date, title):
            return dict(date=date, title=title, document_url='https://static.cninfo.com.cn/' + title)

        rows = [
            filing('2026-12-11', '律师关于2026年第三次临时股东会的法律意见'),
            filing('2026-12-11', '获得房地产项目公告'),
            filing('2026-12-11', '2026年第三次临时股东会决议公告'),
            filing('2026-12-11', '11月销售简报'),
            filing('2026-12-10', '2026年第二次股东会会议资料'),
            filing('2026-12-09', '2025年第三次股东会会议资料'),
            filing('2026-12-05', '2026年第三次股东会会议资料'),
            filing('2026-10-29', '第三季度提供担保情况公告'),
            filing('2026-10-29', '2026年第三季度报告'),
            filing(self.day, '2026年第三次临时股东会会议资料（更正）'),
        ]
        selected = pilot.choose_filings({'filings': rows + [rows[2]]}, self.day)
        self.assertCountEqual(selected, [rows[k] for k in (1, 2, 3, 6, 7, 8)])

    def test_meeting_pairs_exclude_ambiguous_titles_and_legal_opinions(self):
        annual = dict(date='2026-05-12', title='2025年年度股东大会决议公告')
        material = dict(date='2026-05-01', title='2025年度股东会会议资料')
        opinion = dict(date='2026-05-02', title='关于2025年度股东会会议资料的法律意见书')
        self.assertEqual(pilot.meeting_materials(annual, [opinion, material]), material)
        for title in ('2025年临时股东会决议公告', '2025年股东大会决议公告',
                      '律师关于2025年年度股东大会决议的法律意见书'):
            with self.subTest(title=title):
                self.assertIsNone(pilot.meeting_materials(dict(annual, title=title), [material]))

    def test_legacy_quote_repair_is_local_and_does_not_relax_json_contract(self):
        path = self.root/'answer.json'
        raw = b'{"quote":"first\\n\\"line\\"\nsecond\tcolumn","value":1}'
        path.write_bytes(raw)
        answer, repaired = pilot.read_answer(path)
        self.assertTrue(repaired)
        self.assertEqual(answer['quote'], 'first\n"line"\nsecond\tcolumn')
        self.assertEqual(path.read_bytes(), raw)
        with self.assertRaises(ValueError):
            pilot.read(path)
        for invalid in (b'{"statement":"a\nb"}', b'{"quote":"a\x00b"}',
                        b'{"quote":"a\nb","quote":"again"}', b'{"quote":"a\nb","x":NaN}',
                        b'{"quote":"a\nb","x":1e999}', b'{"quote":"a\nb"'):
            path.write_bytes(invalid)
            with self.assertRaises(ValueError):
                pilot.read_answer(path)

    def test_layout_and_qualitative_units_preserve_exact_page_and_numeric_contract(self):
        source = self.root/'documents/D01.txt'
        source.parent.mkdir()
        earnings = '归母净利润' + ' ' * 1300 + '233,240.93 -16.03%'
        source.write_text(earnings + '\f比较期间追溯调整。\f' + '甲' * 1201)
        sources = {'D01': dict(text_sha256=pilot.recovery.digest(source.read_bytes()))}
        amount = dict(source='D01', page=1, quote=earnings, kind='disclosed', period='前三季度',
                      statement='归母利润同比下降', unit='万元', value=233240.93)
        change = dict(amount, quote='-16.03%', value=-16.03, unit='%')
        note = dict(amount, page=2, quote='比较期间追溯调整。', statement='比较期已调整',
                    unit=None, value='追溯调整')
        bad = [dict(amount, unit=None), dict(amount, unit=None, value='233240.93'),
               dict(amount, quote=earnings.replace('-', '+')), dict(note, page=1),
               dict(note, page=3, quote='甲' * 1201), dict(note, source='D02'),
               dict(amount, quote=earnings + ' 比较期间追溯调整。')]
        bad.extend(dict(amount, quote=q) for q in ('16.03%', '33,240.93', '240.93', '233,240.9', '-16.03'))
        result = pilot.validated(self.root, dict(facts=[amount, change, note, *bad]), sources)
        self.assertEqual(result['rejected'], len(bad))
        self.assertEqual([f['quote'] for f in result['facts']], [earnings, '-16.03%', note['quote']])
        source.write_text('文件已变更')
        with self.assertRaisesRegex(ValueError, 'source text changed'):
            pilot.validated(self.root, dict(facts=[note]), sources)

    def test_single_extraction_then_reuses_validated_pages_on_retry(self):
        folder=self.run/'execution'/self.tasks[0]['task_id']/'codex'
        base=folder/'runner/sol-facts'
        base.mkdir(parents=True)
        index=folder/'runner/stock-announcements.json'
        pilot.write(index,dict(status='indexed',code='600000.SH',filings=[dict(date='2026-12-11',title='测试公告',
                                      document_url='https://static.cninfo.com.cn/example.pdf')]))
        fact=dict(source='D01',page=2,quote='按上限 测算',statement='这是测算值',kind='disclosed',
                  period='2026年',unit='元',value=None)
        def fake_run(args,**kw):
            if args[0]=='pdftotext':
                Path(args[-1]).write_text('首页\f按上限  测算。\f预计不能按期偿付时，不向股东分配\n利润。\f')
            else:
                self.assertIn(pilot.MODEL,args)
                self.assertEqual(kw['cwd'],base/'documents')
                self.assertNotIn(b'research_route',kw['input'])
                schema = pilot.read(Path(args[args.index('--output-schema')+1]))
                row = schema['properties']['facts']['items']
                self.assertFalse(row['additionalProperties'])
                self.assertCountEqual(row['required'], fact.keys())
                self.assertEqual(row['properties']['source']['enum'], ['D01'])
                self.assertEqual(pilot.read(kw['cwd']/'index.json')['D01']['restriction_pages'], [3])
                self.assertIn('触发条件', kw['input'].decode())
                pilot.write(base/'answer.json',dict(facts=[fact,dict(fact,page=1)],gaps=[]))
        with patch.object(pilot.recovery,'download',return_value=(b'%PDF-fixture',dict(final_url='https://static.cninfo.com.cn/example.pdf'))),patch.object(pilot.subprocess,'run',side_effect=fake_run):
            pilot.extract(base,index,self.day,'fake-codex')
        self.assertEqual(pilot.read(base/'candidates.json')['rejected'],1)
        self.assertFalse(pilot.read(base/'candidates.json')['quote_layout_repaired'])
        note=pilot.instructions(self.run,folder/'retry-1',self.tasks[0],self.day,'never',2,60,None,None,None)
        self.assertIn(str(base/'candidates.json'),note)
        self.assertIn('restriction_pages',note)
        with contextlib.redirect_stdout(io.StringIO()) as output:
            pilot.recheck(folder,['F001'])
        self.assertIn('按上限  测算。',output.getvalue())
        self.assertEqual(len((folder/'agent/sol-page-visits.jsonl').read_text().splitlines()),1)
        (base/'documents/D01.txt').write_text('changed')
        with self.assertRaises(ValueError):
            pilot.recheck(folder,['F001'])

    def test_failed_worker_is_visible_and_retry_does_not_launch_sol_again(self):
        task = self.tasks[0]
        folder = self.run/'execution'/task['task_id']/'codex'
        (folder/'runner').mkdir(parents=True)
        with patch.object(pilot.subprocess, 'Popen') as launch:
            launch.return_value.returncode = 1
            with self.assertRaisesRegex(ValueError, 'Sol extraction failed'):
                pilot.instructions(self.run, folder, task, self.day, 'fake', 1, 60, None,
                                   lambda *args: None, lambda proc: None)
            self.assertEqual(pilot.instructions(self.run, folder/'retry-1', task, self.day,
                                                'fake', 2, 60, None, None, None), '')
            launch.assert_called_once()
        self.assertFalse((folder/'agent/sol-page-visits.jsonl').exists())

    def test_counts_both_ends_retries_t1_and_rechecks_missing_usage_stays_unknown(self):
        self.arm();pilot.bind(self.root,self.jobs[:2],self.day,atomic_json)
        state=pilot.read(self.state)
        def events(path,total):
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_text(json.dumps({'type':'turn.started'})+'\n'+json.dumps(dict(type='turn.completed',
                              usage=dict(input_tokens=total+15,cached_input_tokens=15)))+'\n')
        for t,g in state['groups'].items():
            first=self.run/'execution'/t/'codex'
            for folder in ([first,first/'retry-1'] if g=='sol_astra' else [first]):
                folder.mkdir(parents=True,exist_ok=True)
                (folder/'launched.json').touch()
                pilot.write(folder/'process.json',dict(sol_candidates_supplied=g=='sol_astra'))
                events(folder/'events.jsonl',110)
                events(folder/'runner/t1-events.jsonl',10)
                pilot.write(folder/'queue-result.json',dict(batch_id=state['batch_id'], request_sha256=state['request_sha256'],
                                        results=[{'status':'completed', 'task_id':t, 'generator':'codex'}]))
                if g=='sol_astra':
                    (folder/'agent').mkdir()
                    pilot.write(folder/'agent/sol-rechecks.json',[])
                    (folder/'agent/sol-page-visits.jsonl').touch()
            if g=='sol_astra':
                treated=first
                base=first/'runner/sol-facts'
                events(base/'events.jsonl',25)
                pilot.write(base/'invocation.json',{'model':pilot.MODEL})
                pilot.write(base/'candidates.json',{'facts':[{'id':'F001','source':'D01'}]})
                (first/'agent/sol-page-visits.jsonl').write_text('{"visit_id":"visit-1","source":"D01","fact_ids":["F001"]}\n')
        r=metrics.collect(self.root)
        arms={row['group']:row for row in r['companies']}
        self.assertEqual(arms['sol_astra']['combined_uncached'],265)
        self.assertEqual(arms['sol_astra']['astra_rechecks'],1)
        self.assertEqual(arms['astra']['combined_uncached'],120)
        self.assertIsNone(arms['sol_astra']['counterevidence'])
        (treated/'retry-1/events.jsonl').write_text('{"type":"turn.started"}\n{"type":"turn.failed"}\n')
        (treated/'agent/sol-rechecks.json').unlink()
        row=next(x for x in metrics.collect(self.root)['companies'] if x['group']=='sol_astra')
        self.assertIsNone(row['combined_uncached'])
        self.assertEqual(row['measured_uncached_subtotal'], 155)
        self.assertIsNone(row['astra_rechecks'])

    def test_two_documents_one_command_and_one_document_multiple_fields(self):
        folder = self.run/'execution'/'SH-600000'/'codex'
        base = folder/'runner/sol-facts'
        sources = {}
        for sid in ('D01', 'D02'):
            path = base/'documents'/(sid+'.txt')
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b'first page\fsecond page')
            sources[sid] = {'text_sha256': pilot.recovery.digest(path.read_bytes())}
        facts = [{'id':'F1','source':'D01','page':1}, {'id':'F2','source':'D01','page':2},
                 {'id':'F3','source':'D02','page':1}]
        pilot.write(base/'candidates.json', dict(sources=sources, facts=facts))
        retry = folder/'retry-1'
        retry.mkdir()
        with contextlib.redirect_stdout(io.StringIO()):
            pilot.recheck(folder, ['F1','F2','F1','F3'])
            pilot.recheck(retry, ['F1'])
        ledger = folder/'agent/sol-page-visits.jsonl'
        entries = [json.loads(line) for line in ledger.read_text().splitlines()]
        self.assertEqual([r['source'] for r in entries], ['D01', 'D02'])
        # A copied row from the first attempt is not a new opening. A genuine retry is.
        with (retry/'agent/sol-page-visits.jsonl').open('a') as stream:
            stream.write(json.dumps(entries[0])+'\n')
        by_id = {f['id']:f for f in facts}
        self.assertEqual(metrics.native_rechecks([folder, retry], by_id), 3)
        ledger.write_text('{')
        self.assertIsNone(metrics.native_rechecks([folder, retry], by_id))
        ledger.unlink()
        self.assertIsNone(metrics.native_rechecks([folder], by_id))

    def test_external_counts_trace_items_and_originals_not_fact_rows(self):
        folder = self.root/'codex'
        url = 'https://example.test/filing.pdf'
        sources = {'D01': {'document_url':url}}
        facts = {'F1':{'source':'D01'}, 'F2':{'source':'D01'}}
        local_file = folder/'runner/sol-facts/documents/D01.txt'
        items = [
            dict(id='local',type='command_execution',exit_code=0,command='python3 scripts/research_sol_pilot.py recheck attempt F1'),
            dict(id='web-1',type='web_search',action={'type':'open_page','url':url}),
            dict(id='web-2',type='web_search',action={'type':'open_page','url':url}),
            dict(id='direct',type='command_execution',exit_code=0,command='cat '+str(local_file)),
            dict(id='search',type='web_search',action={'type':'search'}),
            dict(id='sheet',type='command_execution',exit_code=0,command='cat candidates.json')]
        folder.mkdir()
        (folder/'events.jsonl').write_text(''.join(json.dumps(dict(type='item.completed',item=i))+'\n' for i in items))
        def row(event, source, fact):
            return dict(event_id=event,source=source,fact_ids=[fact],reason='检查口径',finding='已核')
        rows = [row('local','D01','F1'), row('web-1',url+'#p1','F1'), row('web-1','D01','F2'),
                row('web-2',url,'F1'), dict(row('direct',str(local_file),'F1'),purpose='other')]
        log = folder/'agent/sol-rechecks.json'
        atomic_json(log, rows)
        self.assertEqual(metrics.external_rechecks(folder, facts, sources), 2)
        for invalid in (rows[:-1], rows+[row('missing',url,'F1')], rows+[row('search',url,'F1')], rows+[row('sheet',url,'F1')]):
            atomic_json(log, invalid)
            self.assertIsNone(metrics.external_rechecks(folder, facts, sources))

    def test_failed_and_prelaunch_attempts_and_lost_t1_telemetry(self):
        self.arm()
        pilot.bind(self.root,self.jobs[:1],self.day,atomic_json)
        state = pilot.read(self.state)
        tid = self.tasks[0]['task_id']
        folder = self.run/'execution'/tid/'codex'
        def current():
            return metrics.collect(self.root)['companies'][0]
        receipt = dict(batch_id=state['batch_id'], request_sha256=state['request_sha256'],
                       results=[dict(status='failed',generator='codex',task_id=tid)])
        atomic_json(folder/'queue-result.json', receipt)
        self.assertEqual(current()['combined_uncached'], 0)  # Preflight failed before the durable claim.
        plan = pilot.read(self.plan)
        plan['profiles']['codex']['t1_reviewer'] = {'model':pilot.ASTRA,'effort':'xhigh'}
        atomic_json(self.plan, plan)
        (folder/'launched.json').touch()
        process = dict(status='failed',pid=1234,retryable=False,sol_pilot_t1_requested=True)
        atomic_json(folder/'process.json', process)
        def terminal(path, kind, total):
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_text('{"type":"turn.started"}\n' + json.dumps(dict(
                type=kind,usage=dict(input_tokens=total+3,cached_input_tokens=3))) + '\n')
        terminal(folder/'events.jsonl','turn.completed',20)
        terminal(folder/'runner/sol-facts/events.jsonl','turn.failed',9)  # No invocation marker, usage exists.
        self.assertIsNone(current()['combined_uncached'])
        terminal(folder/'runner/t1-events.jsonl','turn.completed',4)
        self.assertEqual(current()['combined_uncached'], 33)
        atomic_json(folder/'entry.json',receipt['results'][0])
        atomic_json(folder/'process.json',dict(process,retryable=True))
        self.assertEqual(current()['status'],'retry_pending')
        self.assertIsNone(current()['combined_uncached'])
        # Second attempt failed preflight, without launching another model.
        retry = folder/'retry-1'
        atomic_json(retry/'queue-result.json',receipt)
        self.assertEqual(current()['combined_uncached'],33)
        t1 = folder/'runner/t1-events.jsonl'
        t1.write_text(t1.read_text()*2)
        self.assertIsNone(current()['combined_uncached'])

    def test_history_uses_latest_matching_completion_and_compares_core_without_t1(self):
        self.arm()
        pilot.bind(self.root, self.jobs[:1], self.day, atomic_json)
        state = pilot.read(self.state)
        tid = self.tasks[0]['task_id']
        plan = pilot.read(self.plan)
        profile = plan['profiles']['codex']
        profile['t1_reviewer'] = {'model':pilot.ASTRA, 'effort':'xhigh'}
        atomic_json(self.plan, plan)

        def record(run, at, tokens):
            folder = run/'execution'/tid/'codex'
            atomic_json(folder/'process.json', dict(status='completed',pid=42,completed_at=at,execution_profile=profile))
            (folder/'launched.json').touch()
            (folder/'events.jsonl').write_text(json.dumps({'type':'turn.started'})+'\n'+json.dumps(
                dict(type='turn.completed',usage=dict(input_tokens=tokens,cached_input_tokens=0)))+'\n')
            return folder

        day = self.run.parent.parent/'2026-12-11'
        for name, time, cost in [('f'*32,'07:30',75), ('0'*32,'08:30',60)]:
            old = day/name
            record(old, '2026-12-11T'+time+':00+08:00', cost)
            (old/'request.json').write_bytes(self.raw)
        folder = record(self.run,'2026-12-12T08:30:00+08:00',30)
        receipt = dict(status='completed',task_id=tid,generator='codex',t1_review={'status':'holding_return'})
        atomic_json(folder/'queue-result.json',dict(batch_id=state['batch_id'],
                                                  request_sha256=state['request_sha256'],results=[receipt]))
        row = metrics.collect(self.root)['companies'][0]
        self.assertIsNone(row['combined_uncached'])
        self.assertEqual(row['measured_uncached_subtotal'],30)
        self.assertEqual(row['prior_same_company']['astra_main_uncached'],60)
        self.assertEqual(row['vs_prior_excluding_t1_pct'],-50.0)

    def test_t1_logs_exist_before_verdict_and_failed_review_retains_usage(self):
        from scripts import research_quote_review as review
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'t1-events.jsonl'
            cli = Path(tmp)/'fake-cli'
            cli.write_text(
                '#!/usr/bin/env python3\nfrom pathlib import Path\nimport json\n'
                f'assert Path({str(path)!r}).is_file()\n'
                'print(json.dumps({"type":"turn.started"}))\n'
                'print(json.dumps({"type":"turn.completed","usage":{"input_tokens":17,"cached_input_tokens":5}}))\n')
            cli.chmod(0o700)
            # Deliberately omit the verdict to reproduce a failure after the model has used tokens.
            result = review.review_t1_purpose('codex',40,'condition','report',str(cli),10,None,{},usage_log=path)
            self.assertEqual(result['status'],'review_failed')
            self.assertEqual(metrics.uncached(path),12)

    def test_partial_review_is_not_equivalent_to_zero_misses(self):
        f=self.root/'audit.json'
        self.assertIsNone(metrics.evidence_score(f,'batch','task'))
        pilot.write(f,dict(batch_id='batch',task_id='task',coverage='partial',sources_checked=['source A'],items=[
            dict(source='source A',locator='p1',quote='负增长',impact='影响收入桥',sol='missing',astra='present'),
            dict(source='source B',locator='p7',quote='损失',impact='影响资本',sol='out_of_scope',astra='missing')]))
        s=metrics.evidence_score(f,'batch','task')
        self.assertEqual([s['sol_in_scope_missed'],s['outside_sol_corpus'],s['final_missed']],[1,1,1])
        audit = pilot.read(f)
        audit['items'][0]['sol'] = 'unassessed'
        atomic_json(f, audit)
        score = metrics.evidence_score(f, 'batch', 'task')
        self.assertEqual(score['sol_in_scope_assessed'], 0)
        self.assertIsNone(score['sol_in_scope_missed'])
        self.assertEqual(score['final_assessed'], 2)
        for item in audit['items']:
            item['astra'] = 'unassessed'
        atomic_json(f, audit)
        score = metrics.evidence_score(f, 'batch', 'task')
        self.assertEqual(score['final_assessed'], 0)
        self.assertIsNone(score['final_missed'])
        with self.assertRaises(ValueError):
            metrics.evidence_score(f,'other','task')
