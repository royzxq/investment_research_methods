"""Provider-native usage counters, including unavailable data and failed attempts."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from scripts import research_token_usage as usage


class TokenUsageTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.run = Path(folder.name) / '2026-12-24' / ('a'*32)
        self.stock = self.run/'execution/HK-00123'

    def write(self, relative, *rows):
        path = self.stock/relative
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(''.join(json.dumps(row)+'\n' for row in rows))
        return path

    def codex(self, relative, cached=80):
        self.write(relative, dict(type='turn.completed',usage=dict(
            input_tokens=100, cached_input_tokens=cached, output_tokens=8, reasoning_output_tokens=6)))

    def test_only_terminal_grok_and_no_double_counting_of_cache_or_reasoning(self):
        self.codex('codex/events.jsonl')
        self.codex('codex/runner/t1-events.jsonl')
        self.codex('synthesis/triage-1-events.jsonl')
        self.codex('synthesis/triage-2-events.jsonl')
        self.codex('synthesis/decision/attempt-1/events.jsonl')
        self.codex('synthesis/decision/attempt-2/events.jsonl')
        self.codex('synthesis/decision/attempt-2/t1-events.jsonl')
        grok = dict(input_tokens=100,cache_read_input_tokens=200,cache_creation_input_tokens=9,output_tokens=21)
        self.write('grok/events.jsonl', dict(type='assistant',usage=grok),dict(type='result',usage=grok))
        self.write('grok/runner/t1-review.json',dict(status='no_quote'))
        data = usage.summarize(self.run)
        self.assertEqual(data['attempts'],8)
        self.assertEqual(data['total']['uncached_plus_output'], 7*28+121)
        self.assertEqual(data['total']['input_including_cache'], 7*100+309)
        self.assertNotIn('independent_t1',data['by_stage'])
        self.assertEqual(data['by_stage']['triage']['attempts'],2)
        self.assertEqual(data['by_stage']['final']['total']['output'],16)
        self.assertEqual(data['by_stage'], data['stocks'][0]['by_stage'])

    def test_missing_legacy_and_failed_attempts_preserve_known_totals(self):
        self.write('grok/events.jsonl',dict(type='result',is_error=True))
        self.write('grok/retry-1/events.jsonl',dict(type='result',usage={
            'input_tokens':12,'cache_read_input_tokens':2,'cache_creation_input_tokens':0,'output_tokens':4}))
        self.write('synthesis/triage.json',dict(review={}))
        self.write('codex/runner/t1-review.json',dict(status='holding_return'))
        self.codex('codex/events.jsonl',cached=101)
        data = usage.summarize(self.run)
        self.assertIsNone(data['total'])
        self.assertEqual(data['missing'],4)
        self.assertEqual(data['known']['uncached_plus_output'],16)
        self.assertEqual(data['by_stage']['independent']['attempts'],2)

    def test_missing_streams_do_not_disappear_or_hide_later_reviews(self):
        self.write('codex/process.json', dict(pid=101, status='completed'))
        self.codex('codex/runner/t1-events.jsonl')
        self.write('grok/process.json', dict(pid=102, status='failed'))
        self.codex('synthesis/triage-2-events.jsonl')
        self.codex('synthesis/triage-notes-events.jsonl')
        self.write('synthesis/decision/attempt-1/completion.json', dict(exit_code=0))
        data = usage.summarize(self.run)
        self.assertEqual(data['attempts'], 6)
        self.assertEqual(data['missing'], 4)
        self.assertIsNone(data['total'])
        self.assertEqual(data['known']['uncached_plus_output'], 56)
        for stage in ('primary', 'independent', 'triage', 'final'):
            self.assertEqual(data['by_stage'][stage]['missing'], 1)

    def test_prelaunch_failure_with_empty_stream_is_not_a_model_call(self):
        self.codex('codex/events.jsonl')
        self.write('dsh/process.json', dict(pid=None, status='failed'))
        self.write('dsh/events.jsonl')
        self.write('dsh/runner/dsh-metrics.json', dict(sessions=[]))
        data = usage.summarize(self.run)
        self.assertEqual(list(data['by_stage']), ['primary'])
        self.assertEqual(data['total']['uncached_plus_output'], 28)

    def test_dsh_bound_main_and_child_sessions_and_incomplete_counters(self):
        session = dict(usage_samples=1,assistant_records_without_usage=0,invalid_records=0,
                       tokens={k:dict(missing_samples=0,known_samples=1,known_sum=v)
                               for k,v in zip(('inputTokens','cacheReadTokens','cacheWriteTokens','outputTokens'),
                                              (10,30,5,3))})
        metrics = dict(issues=[],sessions=[session,session])
        def bind():
            path = self.write('dsh/runner/dsh-metrics.json',metrics)
            self.write('dsh/process.json',dict(quota_fallback={'reason':'quota'},
                       dsh_metrics=dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest())))
            return path
        path = bind()
        report = usage.summarize(self.run)
        self.assertEqual(report['by_stage']['replacement']['total']['uncached_plus_output'],26)
        path.write_bytes(path.read_bytes()+b' ')
        self.assertIsNone(usage.summarize(self.run)['total'])
        session['tokens']['inputTokens']['missing_samples'] = 1
        bind()
        self.assertIsNone(usage.summarize(self.run)['total'])

    def test_resumed_dsh_counts_only_delta_and_requires_matching_parent(self):
        def bind(folder, amount, session_id='s', child=0, **more):
            counters = {k:dict(missing_samples=0,known_samples=1,known_sum=amount)
                        for k in ('inputTokens','cacheReadTokens','cacheWriteTokens','outputTokens')}
            session = dict(session_id=session_id, role='main', usage_samples=1, assistant_records_without_usage=0,
                           invalid_records=0, tokens=counters)
            sessions = [session]
            if child:
                sessions.append(dict(session, session_id='sub', role='child_or_unattributed',
                                     tokens={k:dict(v,known_sum=child) for k,v in counters.items()}))
            path = self.write(folder+'/runner/dsh-metrics.json', dict(issues=[],sessions=sessions))
            return self.write(folder+'/process.json',dict(
                dsh_metrics=dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest()), **more))
        first = bind('dsh/retry-1', 30)
        def resume(total, **extra):
            bind('dsh/retry-1/continuation', total, resume_session_id='s', **extra,
                 original_process_sha256=hashlib.sha256(first.read_bytes()).hexdigest())
        resume(41)
        result = usage.summarize(self.run)
        self.assertEqual(result['total']['output'], 41)
        self.assertEqual(result['stocks'][0]['stages'][-1]['counts']['output'], 11)
        resume(20)
        self.assertIsNone(usage.summarize(self.run)['total'])
        resume(41)
        first.write_bytes(first.read_bytes()+b' ')
        self.assertIsNone(usage.summarize(self.run)['total'])
        first = bind('dsh/retry-1', 30, session_id='unrelated')
        resume(41)
        self.assertIsNone(usage.summarize(self.run)['total'])
        first = bind('dsh/retry-1', 30, child=8)
        resume(41, child=2)
        self.assertIsNone(usage.summarize(self.run)['total'])
        resume(41, child=10)
        self.assertEqual(usage.summarize(self.run)['total']['output'], 51)
