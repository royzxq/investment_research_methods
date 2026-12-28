"""Offline replay of the eight refresh requests at the 2026-12-28 Shanghai check."""
from contextlib import nullcontext
from datetime import datetime, timedelta
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from threading import Event
from unittest.mock import patch

from scripts import research_scheduler as scheduler

CONTROLS = dict(event_id='csv:1:test', evidence_ref=dict(sha256='f'*64))
CHECK = datetime.fromisoformat('2026-12-28T05:00:06.034445+08:00')
# Last actual launch. Synthetic requests below omit prices, positions and model content.
STARTS = {
    'SZ-300750': '2026-12-23T08:34:23.018308+08:00',
    'HK-00700': '2026-12-21T05:00:21.879431+08:00',
    'HK-02318': '2026-12-21T05:00:23.839168+08:00',
    'SH-601899': '2026-12-27T05:00:18.225043+08:00',
    'SH-600875': '2026-12-22T05:00:18.727847+08:00',
}


def save(path, data):
    scheduler.atomic_json(path, data)
    return sha256(path.read_bytes()).hexdigest()


class Replay(unittest.TestCase):
    def setUp(self):
        base = TemporaryDirectory()
        self.addCleanup(base.cleanup)
        self.methods = Path(base.name)/'methods'
        self.queue = self.methods/'output/research_queue'
        self.ai = self.methods.parent/'ai_investment'
        self.exchange = self.ai/'investment_rawdata/data_packs/research_exchange'
        self.state = scheduler.new_state()
        self.entries = self.state['entries']
        for task, started in STARTS.items():
            self.add(task, '2026-12-28', ['sell_agent'])
            self.state['last_started'][task] = dict(started_at=started, batch_id='e'*32, request_sha256='f'*64)
        self.entries['HK-02318']['admission'] = dict(date='2026-12-28', requires_fresh_input=False,
            decisions=[dict(disposition='waiting', valid_until='2027-01-04')])
        self.add('SZ-002439', '2026-12-10', ['candidate_review'], status='failed')
        self.add('HK-00788', '2026-11-09', ['monitor_stale'])
        self.add('HK-09992', '2026-12-10', ['candidate_review'])
        self.receipt = self.publish('SZ-002439', '2026-12-11')
        self.publish('HK-00788')
        self.pause = self.ai/'paused_stocks.csv'
        self.pause.write_text('stock_name, code, paused_date, reason\n中国铁塔, 00788, 2026-11-09, test\n')
        self.snapshot = self.ai/'candidate_review_snapshots.json'
        self.review = dict(stock_code='09992', market='HK', last_review_date='2026-12-11',
                           prediction_update_time='2026-12-03', research_controls=CONTROLS,
                           ai_response=json.dumps(dict(needs_reanalysis=False, action='维持',
                              research_followup=dict(stock_code='09992', valuation_date='2026-12-03', route='reuse'))))
        save(self.snapshot, [self.review])
        save(self.queue/'state.json', self.state)

    def add(self, task, day, sources, status='pending'):
        batch = ('%032x' % (len(self.entries)+1))
        created = day+'T04:32:00+08:00'
        key = sha256(task.encode()).hexdigest()
        trigger = dict(event_key=key, evidence={s:{} for s in sources})
        if 'candidate_review' in sources:
            trigger['evidence']['candidate_review']['holding_controls'] = CONTROLS
        row = dict(task_id=task, sources=sources, data_pack_meta=dict(research_trigger=trigger))
        path = self.exchange/'requests'/batch/'request.json'
        digest = save(path, dict(batch_id=batch, valuation_date=day, created_at=created, tasks=[row]))
        self.entries[task] = dict(task_id=task, event_key=key, batch_id=batch, valuation_date=day,
             created_at=created, first_seen=created, priority=3, status=status, request=str(path), request_sha256=digest)

    def publish(self, task, day=None):
        entry = self.entries[task]
        batch = 'a'*32 if day else entry['batch_id']
        path = Path(entry['request'])
        if day:
            path = self.methods/'output/manual/request.json'
            save(path, dict(batch_id=batch, valuation_date=day, created_at=day+'T04:33:00+08:00',
                            tasks=[dict(task_id=task)]))
        seal = self.queue/'sealed'/f'{batch}-{task}.json'
        digest = save(seal, dict(task_id=task, batch_id=batch, request=str(path),
                                  request_sha256=sha256(path.read_bytes()).hexdigest()))
        folder = self.ai/'investment_results/research_writeback'/seal.stem
        save(folder/'preview.json', dict(task_id=task, valuation_date=day or entry['valuation_date'],
             sealed=str(seal), seal_sha256=digest, control_only=False, status='ready'))
        save(folder/'completion.json', dict(status='completed', csv_status='committed',
             csv_path=str(self.ai/'investment_prediction.csv'), seal_sha256=digest))
        return folder

    def view(self, apply=False):
        save(self.queue/'state.json', self.state)
        return scheduler.refresh_view(self.exchange, self.methods, self.queue, CHECK, apply=apply)

    def test_eight_and_idempotent_rebuild(self):
        before = (self.queue/'state.json').read_bytes()
        view = self.view()
        self.assertFalse((self.queue/'refresh-needed.json').exists())
        rows = {r['task_id']: r for r in view['items']}
        self.assertEqual(len(rows), 8)
        self.assertEqual(rows['SZ-002439']['reason'], 'newer_publication')
        self.assertEqual(rows['HK-00788']['reason'], 'same_publication')
        self.assertEqual(rows['HK-09992']['reason'], 'review_reuse')
        self.assertEqual(rows['HK-02318']['category'], 'admission_wait')
        for task, started in STARTS.items():
            self.assertEqual(rows[task]['next_eligible_at'],
                             (datetime.fromisoformat(started)+timedelta(days=7)).isoformat())
            if task != 'HK-02318':
                self.assertEqual(rows[task]['category'], 'cooldown')
        self.assertEqual(view, self.view(True))
        self.assertEqual(view, self.view(True))
        pending = json.loads((self.queue/'refresh-needed.json').read_text())
        self.assertEqual({r['task_id'] for r in pending}, set(STARTS))
        self.assertEqual(json.loads((self.queue/'refresh-audit/2026-12-28.json').read_text()), view)
        self.assertEqual((self.queue/'state.json').read_bytes(), before)
        self.assertFalse((self.queue/'daily-check.json').exists())

    def test_stale_unverified_and_failed_stay_visible(self):
        (self.receipt/'completion.json').write_text('{}')
        save(self.snapshot, [dict(self.review, last_review_date='2026-12-09')])
        self.add('SH-600036', '2026-12-10', ['earnings_disclosure'])
        self.add('SH-600011', '2026-12-10', ['candidate_review'], status='failed')
        Path(self.entries['SH-600011']['request']).write_text('{}')
        view = self.view(True)
        rows = {r['task_id']:r['category'] for r in view['items']}
        self.assertEqual(rows['SZ-002439'], 'failed')
        self.assertEqual(rows['HK-09992'], 'stale_input')
        self.assertEqual(rows['SH-600011'], 'failed')
        self.assertIn('SH-600036', {r['task_id'] for r in json.loads((self.queue/'refresh-needed.json').read_text())})

    def test_pause_reversible_but_never_masks_failure_or_held_disclosure(self):
        self.pause.write_text(self.pause.read_text()+'泡泡玛特,09992,2026-12-12,test\n'
                              '启明星辰,002439,2026-12-12,test\n测试,600011,2026-12-12,test\n')
        self.add('SH-600011', '2026-12-10', ['earnings_disclosure','candidate_review'])
        (self.receipt/'completion.json').unlink()
        self.snapshot.unlink()
        rows = {r['task_id']:r['category'] for r in self.view(True)['items']}
        self.assertEqual(rows['HK-09992'], 'paused')
        self.assertEqual(rows['SZ-002439'], 'failed')
        self.assertEqual(rows['SH-600011'], 'stale_input')
        self.pause.unlink()
        self.assertIn('HK-09992', [r['task_id'] for r in self.view(True)['items'] if r['category']=='stale_input'])

    def test_invalid_review_evidence_never_retires_an_event(self):
        for rec in [dict(self.review, market='A'), dict(self.review, last_review_date='2027-01-01'),
                    dict(self.review, ai_response='{}'), dict(self.review, ai_response='bad json'),
                    dict(self.review, last_review_date='2026-12-10')]:
            with self.subTest(rec=rec):
                save(self.snapshot, [rec])
                self.assertIn('HK-09992', [r['task_id'] for r in self.view()['items'] if r['category']=='stale_input'])

    def test_snapshot_reuse_must_match_original_research_version(self):
        for controls in (None, dict(CONTROLS, evidence_ref=dict(sha256='1'*64))):
            with self.subTest(controls=controls):
                save(self.snapshot, [dict(self.review, research_controls=controls)])
                rows = {r['task_id']: r for r in self.view()['items']}
                self.assertEqual(rows['HK-09992']['category'], 'stale_input')

    def test_unlaunched_failure_is_not_a_normal_wait_or_a_pause(self):
        self.entries['HK-09992']['error'] = 'preparation failed'
        self.pause.write_text(self.pause.read_text()+'泡泡玛特,09992,2026-12-12,test\n')
        rows = {r['task_id']: r for r in self.view()['items']}
        self.assertEqual(rows['HK-09992']['category'], 'failed')

    def test_new_signal_is_independent_and_no_live_queue_edits(self):
        self.add('HK-09992', '2026-12-28', ['candidate_review'])
        self.assertIn('HK-09992', [r['task_id'] for r in self.view()['items'] if r['category']=='pending'])
        with scheduler.queue_lock(self.queue), self.assertRaises(BlockingIOError):
            self.view(True)
        self.state['days']['2026-12-28'] = {'HK-09992':'x'}
        self.entries['HK-09992'].update(status='running', budget_date='2026-12-28')
        with self.assertRaisesRegex(ValueError, 'active'):
            self.view(True)

    def test_changed_seal_and_preview_only_cannot_clear_failure(self):
        preview = json.loads((self.receipt/'preview.json').read_text())
        path = Path(preview['sealed'])
        original = path.read_bytes()
        path.write_bytes(original + b' ')
        for stage in ('changed_seal', 'preview_only', 'wrong_market'):
            with self.subTest(stage=stage):
                if stage == 'preview_only':
                    path.write_bytes(original)
                    (self.receipt/'completion.json').unlink()
                if stage == 'wrong_market':
                    self.publish('SZ-002439', '2026-12-11')
                    save(self.receipt/'preview.json', dict(preview, task_id='SH-002439'))
                self.assertIn('SZ-002439', [r['task_id'] for r in self.view()['items'] if r['category']=='failed'])

    def test_missing_ledger_cannot_erase_existing_demand(self):
        dest = self.queue/'refresh-needed.json'
        save(dest, ['previous'])
        (self.queue/'state.json').unlink()
        with self.assertRaisesRegex(ValueError, 'ledger missing'):
            scheduler.refresh_view(self.exchange, self.methods, self.queue, CHECK, apply=True)
        self.assertEqual(json.loads(dest.read_text()), ['previous'])

    def simulate(self, *, cancel=False, advance=True, scheduled=True, block=False, replacement=None, elapsed=0):
        # Exercise the real marker, queue lock, admission snapshot and reservation
        # path. Stop at the handoff to providers, never spawn a CLI.
        decision = dict(source='sell_agent', disposition='waiting', valid_until='2027-01-04',
                        review_sha256='d'*64, reason='等待披露', reopen_when='新财报')
        rows = []
        def hold(task):
            rows.append(dict(task_id=task, original_sources=['sell_agent'], effective_sources=[],
                             original_event_key=self.entries[task]['event_key'], decisions=[decision]))
            save(self.exchange/'admission/latest.json', dict(schema_version='research-admission/v1',
                 date='2026-12-28', observed_at='2026-12-28T04:34:00+08:00',
                 created_at='2026-12-28T04:35:00+08:00', listings=rows))
        hold('HK-02318')
        event = Event()
        records = []

        def scan(*args):
            return list(records), []

        def fail_before_cli(*args):
            clock.now.return_value += timedelta(seconds=elapsed)
            raise ValueError('stop before CLI')

        def wake(seconds):
            self.assertAlmostEqual(seconds, 15.844986)
            self.assertFalse(scheduler.load_state(self.queue/'state.json')['days'])
            if advance:
                clock.now.return_value += timedelta(seconds=seconds)
            if replacement:
                records.append(replacement)
            if block:
                hold('HK-00700')
            if cancel:
                event.set()
            return event.is_set()
        with patch.object(scheduler, 'datetime', wraps=datetime) as clock, \
             patch.object(scheduler, 'scan_requests', side_effect=scan), \
             patch.object(scheduler, 'cancellation_scope', return_value=nullcontext(event)), \
             patch.object(event, 'wait', side_effect=wake) as wait, \
             patch.object(scheduler, 'admission_profiles', return_value=([], {})), \
             patch.object(scheduler, 'prepare_entry', side_effect=fail_before_cli) as prepare:
            clock.now.return_value = CHECK
            result = scheduler.tick(self.exchange, self.methods, execute=True, once_daily=scheduled,
                                    event_log=self.queue/'log.jsonl')
            self.assertEqual(wait.call_count, int(scheduled))
            if scheduled:
                again = scheduler.tick(self.exchange, self.methods, execute=True, once_daily=True)
                self.assertEqual(again['status'], 'already_checked')
            return result, prepare

    def test_scheduled_wake_replays_eight_with_exactly_one_reservation(self):
        result, prepare = self.simulate()
        self.assertEqual(prepare.call_count, 1)
        self.assertEqual(prepare.call_args.args[0]['task_id'], 'HK-00700')
        self.assertEqual(result['deferred'], 5)
        log = [json.loads(line) for line in (self.queue/'log.jsonl').read_text().splitlines()]
        self.assertEqual([r['details']['used'] for r in log if r['event']=='quota_reserved'], [1])
        self.assertEqual(len([r for r in log if r['event']=='cooldown_wait']), 1)

    def test_newer_pack_arriving_during_wait_replaces_old_signal(self):
        replacement = dict(self.entries['HK-00700'], event_key='b'*64, request_sha256='9'*64,
                           batch_id='1'*32, created_at=(CHECK+timedelta(seconds=1)).isoformat())
        _, prepare = self.simulate(replacement=replacement)
        prepare.assert_called_once()
        self.assertEqual(prepare.call_args.args[0]['batch_id'], replacement['batch_id'])

    def test_post_cutoff_failure_is_dated_when_observed_and_remains_visible(self):
        self.simulate(elapsed=3*3600)
        audit = json.loads((self.queue/'refresh-audit/2026-12-28.json').read_text())
        self.assertGreater(datetime.fromisoformat(audit['as_of']), CHECK.replace(hour=8))
        rows = {r['task_id']: r for r in audit['items']}
        self.assertEqual(rows['HK-00700']['category'], 'failed')
        self.assertEqual(rows['HK-00700']['status'], 'pending')  # Reservation refunded.

    def test_cancel_during_wait_never_claims_quota(self):
        result, prepare = self.simulate(cancel=True)
        self.assertEqual(result['status'], 'cancelled')
        prepare.assert_not_called()
        self.assertEqual(scheduler.load_state(self.queue/'state.json'), self.state)

    def test_early_wake_never_advances_the_business_clock(self):
        result, prepare = self.simulate(advance=False)
        prepare.assert_not_called()
        self.assertEqual(result['used'], 0)
        self.assertEqual(result['deferred'], 5)

    def test_new_admission_during_wait_blocks_dispatch(self):
        result, prepare = self.simulate(block=True)
        prepare.assert_not_called()
        self.assertEqual(result['used'], 0)

    def test_manual_and_plan_never_sleep(self):
        _, prepare = self.simulate(scheduled=False)
        prepare.assert_not_called()
        with patch.object(scheduler, 'wait_until', side_effect=AssertionError('plan must not wait')), \
             patch.object(scheduler, 'datetime', wraps=datetime) as clock:
            clock.now.return_value = CHECK
            self.assertEqual(scheduler.tick(self.exchange, self.methods)['mode'], 'plan')


class Boundary(unittest.TestCase):
    def test_one_wait_for_tencent_without_admitting_ping_an(self):
        state = scheduler.new_state()
        for task, started in STARTS.items():
            state['entries'][task] = dict(task_id=task, event_key=task, priority=3, status='pending',
                                         first_seen=started, valuation_date='2026-12-28')
            state['last_started'][task] = dict(started_at=started)
        state['entries']['HK-02318']['admission'] = dict(date='2026-12-28')
        until = scheduler.wait_until(state, CHECK, set(), [])
        self.assertEqual(until, datetime.fromisoformat('2026-12-28T05:00:21.879431+08:00'))
        self.assertEqual(scheduler.pending_admissions(state, until-timedelta(microseconds=1)), [])
        self.assertEqual([r['task_id'] for r in scheduler.reserve(state, until)], ['HK-00700'])
        self.assertIsNone(scheduler.wait_until(state, CHECK, set(), []))

    def test_wait_is_bounded_and_respects_capacity_holds_and_priority(self):
        state = scheduler.new_state()
        day = CHECK.date().isoformat()
        task = 'HK-00700'
        entry = dict(task_id=task, event_key='x', priority=3, first_seen=day, status='pending', valuation_date=day)
        state['entries'][task] = entry
        until = CHECK + scheduler.MAX_COOLDOWN_WAIT
        state['last_started'][task] = dict(started_at=(until - timedelta(days=7)).isoformat())
        self.assertEqual(scheduler.wait_until(state, CHECK, set(), []), until)
        self.assertIsNone(scheduler.wait_until(state, CHECK-timedelta(microseconds=1), set(), []))
        self.assertIsNone(scheduler.wait_until(state, CHECK, {(task, 'x')}, []))
        state['days'][day] = {str(i): 'test' for i in range(4)}
        state['entries']['SH-600011'] = dict(entry, task_id='SH-600011', priority=1)
        self.assertIsNone(scheduler.wait_until(state, CHECK, set(), []))
        due = [dict(code='00700.HK', order=0)]
        self.assertEqual(scheduler.wait_until(state, CHECK, set(), due), until)
        state['days'][day]['5'] = 'test'
        self.assertIsNone(scheduler.wait_until(state, CHECK, set(), due))
