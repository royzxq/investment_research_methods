"""Offline SH-601899 replay. The broker fill after the snapshot is hypothetical."""
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts import research_scheduler as scheduler
from scripts import research_position_exits as exits


TASK = 'SH-601899'
MORNING = '2026-12-28T04:32:16.945761+08:00'
NEXT = datetime.fromisoformat('2026-12-29T05:00:06+08:00')
CLOSE = '2026-12-28'
SOURCE = 'statement:broker'
DIGEST = 'a'*64


def position(qty, day, source=SOURCE, account='broker'):
    return dict(account=account, market='CN', currency='CNY', as_of=day, source=source,
                holdings=[dict(code='601899', quantity=qty)] if qty else [])


class ExitTests(unittest.TestCase):
    def setUp(self):
        self.before = [position(300, '2026-12-27')]
        self.formal = [position(0, CLOSE)]
        self.live = [position(0, CLOSE, '快照暂定')]
        self.fills = [dict(account='broker', currency='CNY', market='CN', code='601899',
                           date='20261228', quantity=-300, action='sell', raw_sha256=DIGEST)]
        self.unsettled = set()

    def proof(self):
        return exits.confirmed_exit(TASK, NEXT, self.fills, self.formal, self.live,
                                    self.unsettled, lambda day: self.before)

    def test_confirmed_sale_only(self):
        proof = self.proof()
        self.assertEqual(proof['closed_on'], CLOSE)
        self.assertIn(DIGEST, proof['statement_sha256'])
        self.assertNotIn('broker', json.dumps(proof))
        self.fills.clear()
        self.assertIsNone(self.proof())

    def test_snapshot_only_partial_or_unverified_never_suffice(self):
        for change in [dict(quantity=-200), dict(raw_sha256=None), dict(code='601898'),
                       dict(account='other'), dict(currency='HKD'), dict(market='HK'),
                       dict(date='20270101'), dict(quantity=300, action='buy')]:
            with self.subTest(change=change), patch.dict(self.fills[0], change):
                self.assertIsNone(self.proof())
        self.formal = self.before
        self.assertIsNone(self.proof())

    def test_multiple_fills_must_exhaust_each_selling_account(self):
        self.fills[0]['quantity'] = -100
        self.fills.append(dict(self.fills[0], quantity=-200))
        self.assertTrue(self.proof())
        self.fills[-1]['account'] = 'second'
        self.assertIsNone(self.proof())
        self.before[:] = [position(100, '2026-12-27'), position(200, '2026-12-27', account='second')]
        self.live.append(position(0, CLOSE, account='second'))
        self.formal.append(position(0, CLOSE, account='second'))
        self.assertTrue(self.proof())

    def test_entire_position_must_be_accounted_for_across_accounts(self):
        self.before.append(position(100, '2026-12-27', account='other'))
        self.formal.append(position(0, CLOSE, account='other'))
        self.live.append(position(0, CLOSE, account='other'))
        self.assertIsNone(self.proof())
        self.before[-1]['holdings'] = []
        self.assertTrue(self.proof())
        self.live.pop()
        self.assertIsNone(self.proof())

    def test_incomplete_previous_close_and_pre_sale_intraday_print(self):
        with patch.dict(self.before[0], replay_eligible=False):
            self.assertIsNone(self.proof())
        with patch.dict(self.formal[0], replay_eligible=False, observed_at='2026-12-28T08:35:00'):
            self.assertIsNone(self.proof())

    def test_pending_or_reopened_in_any_account_and_ambiguous_positions(self):
        self.unsettled.add(('CN', '601899'))
        self.assertIsNone(self.proof())
        self.unsettled.clear()
        self.live.append(position(100, '2026-12-29', account='second'))
        self.assertIsNone(self.proof())
        self.live.pop()
        self.formal.append(position(10, CLOSE, account='second'))
        self.assertIsNone(self.proof())
        self.formal.pop()
        for row in [dict(complete=False), dict(as_of='2026-12-27'), dict(source='screenshot')]:
            with self.subTest(row=row), patch.dict(self.formal[0], row):
                self.assertIsNone(self.proof())
        self.fills.append(dict(self.fills[0], action='buy', date='20261229', quantity=100))
        self.assertIsNone(self.proof())


class ZijinReplay(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.methods = Path(tmp.name)/'investment_research_methods'
        self.exchange = self.methods.parent/'ai_investment/investment_rawdata/data_packs/research_exchange'
        self.queue = self.methods/'output/research_queue'
        self.state = scheduler.new_state()
        self.state['last_started'][TASK] = dict(started_at='2026-12-27T05:00:18.225043+08:00',
                                               batch_id='d'*32, request_sha256='f'*64)
        self.state['days']['2026-12-27'] = {TASK: 'a'*64}
        self.exit = dict(closed_on=CLOSE, statement_sha256=[DIGEST])
        self.request()
        scheduler.atomic_json(self.queue/'daily-check.json', dict(checked_on=CLOSE, checked_at=MORNING))

    def request(self, sources=('sell_agent',), stamp=MORNING, batch='1', changed=False, held='2026-12-24'):
        evidence = {s: {} for s in sources}
        evidence['sell_agent'] = dict(anchor_date='2026-12-27', breach_T1=True, cost_basis_unusable=True,
                                      position_cap_exceeded=changed)
        identity = dict(market='A', code='601899', sources=sorted(sources), evidence=evidence)
        key = sha256(json.dumps(identity, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
        trigger = dict(event_key=key, evidence=evidence, priority=3, schema_version='research-trigger/v1')
        meta = dict(research_trigger=trigger)
        if held:
            meta['holding_proof'] = dict(code='601899.SH', held_as_of=held)
        batch = batch*32
        path = self.exchange/'requests'/batch/'request.json'
        path.parent.mkdir(parents=True, exist_ok=True)
        pack = path.parent/'pack.md'
        pack.write_text('紫金矿业离线样本')
        task = dict(task_id=TASK, code='601899.SH', name='紫金矿业', sources=list(sources), data_pack_meta=meta,
                    data_pack=dict(path=pack.name, sha256=sha256(pack.read_bytes()).hexdigest()))
        scheduler.atomic_json(path, dict(batch_id=batch, created_at=stamp, valuation_date=stamp[:10],
            schema_version='stock-research-request/v2', generators=['codex', 'dsh'], tasks=[task]))
        self.entry = dict(task_id=TASK, batch_id=batch, priority=3, request=str(path),
                          request_sha256=sha256(path.read_bytes()).hexdigest(), event_key=key, status='pending',
                          first_seen='2026-12-28T05:00:06.034445+08:00', created_at=stamp, valuation_date=stamp[:10])
        self.state['entries'][TASK] = self.entry
        scheduler.atomic_json(self.queue/'state.json', self.state)

    def view(self, proof, when=NEXT):
        with patch.object(exits, 'read_exits', return_value={TASK: proof} if proof else {}):
            view = scheduler.refresh_view(self.exchange, self.methods, self.queue, when, apply=True)
        return view['items'][0]

    def test_snapshot_then_confirmed_then_corrected(self):
        files = [self.queue/name for name in ('state.json', 'daily-check.json')]
        before = [p.read_bytes() for p in files]
        self.assertEqual(self.view(None)['category'], 'cooldown')
        self.assertEqual(self.view(self.exit, datetime.fromisoformat('2026-12-28T17:00:00+08:00'))['category'], 'cooldown')
        for _ in range(2):
            row = self.view(self.exit)
            self.assertEqual((row['category'], row['reason']), ('retired', 'position_closed'))
            self.assertEqual(row['evidence']['closed_on'], CLOSE)
            self.assertEqual(json.loads((self.queue/'refresh-needed.json').read_text()), [])
        self.assertEqual(self.view(None)['category'], 'cooldown')
        self.assertEqual(json.loads((self.queue/'refresh-needed.json').read_text()), [self.entry])
        self.assertEqual(before, [p.read_bytes() for p in files])

    def test_daily_check_projects_exit_without_running_research(self):
        with patch.object(scheduler, 'datetime', wraps=datetime) as clock, \
             patch.object(scheduler, 'scan_requests', return_value=([], [])), \
             patch.object(exits, 'read_exits', return_value={TASK: self.exit}) as reader, \
             patch.object(scheduler, 'prepare_entry') as prepare:
            clock.now.return_value = NEXT
            result = scheduler.tick(self.exchange, self.methods, execute=True, once_daily=True)
        reader.assert_called_once()
        prepare.assert_not_called()
        self.assertEqual((result['deferred'], result['used']), (0, 0))
        self.assertEqual(scheduler.load_state(self.queue/'state.json'), self.state)
        audit = json.loads((self.queue/'refresh-audit/2026-12-29.json').read_text())
        self.assertEqual(audit['items'][0]['reason'], 'position_closed')

    def test_same_signal_repacked_after_sale_but_new_event_survives(self):
        after = datetime.fromisoformat('2026-12-30T05:00:00+08:00')
        repack = '2026-12-29T04:33:00+08:00'
        self.request(stamp=repack, batch='2')
        self.assertEqual(self.view(self.exit, after)['category'], 'retired')
        self.request(stamp=repack, batch='3', changed=True)
        self.assertEqual(self.view(self.exit, after)['category'], 'cooldown')

    def test_repack_cannot_override_later_confirmed_holding(self):
        after = datetime.fromisoformat('2026-12-31T05:00:00+08:00')
        self.request(stamp='2026-12-30T04:32:00+08:00', batch='2', held='2026-12-29')
        self.assertEqual(self.view(self.exit, after)['category'], 'cooldown')

    def test_repack_requires_intact_original_batch(self):
        original_pack = Path(self.entry['request']).parent/'pack.md'
        self.request(stamp='2026-12-29T04:33:00+08:00', batch='2', held=None)
        after = datetime.fromisoformat('2026-12-30T05:00:00+08:00')
        self.assertEqual(self.view(self.exit, after)['category'], 'retired')
        original_pack.write_text('changed')
        self.assertEqual(self.view(self.exit, after)['category'], 'cooldown')

    def test_no_sale_before_market_open_or_ambiguous_same_day_event(self):
        self.assertEqual(self.view(dict(self.exit, closed_on='2026-12-29'))['category'], 'cooldown')
        self.request(stamp='2026-12-28T15:30:00+08:00')
        self.assertEqual(self.view(self.exit)['category'], 'cooldown')

    def test_no_retirement_of_failures_mixed_or_unbound_requests(self):
        for other in ['earnings_disclosure', 'candidate_review', 'monitor_stale', 'research_candidate']:
            self.request(('sell_agent', other))
            self.assertEqual(self.view(self.exit)['category'], 'cooldown')
        self.request()
        for failure in [dict(status='failed'),dict(error='failed before launch')]:
            with patch.dict(self.entry, failure):
                scheduler.atomic_json(self.queue/'state.json', self.state)
                self.assertEqual(self.view(self.exit)['category'], 'failed')
        self.request()
        self.assertEqual(self.view(dict(self.exit, closed_on='2026-12-27'))['category'], 'cooldown')
        self.assertEqual(self.view(dict(self.exit, closed_on='2027-01-01'))['category'], 'cooldown')
        Path(self.entry['request']).write_text('{}')
        self.assertEqual(self.view(self.exit)['category'], 'cooldown')

    @unittest.skipUnless((Path(__file__).resolve().parents[2]/'ai_investment/src/decision/execution_evidence.py').is_file(),
                         'requires the adjacent AI ledger reader')
    def test_offline_broker_replay(self):
        # Use the real ledger reader with a synthetic fill following the historical
        # 300 -> 0 observation. No production data is read.
        book = self.methods.parent/'ai_investment/data/portfolio'
        book.mkdir(parents=True)
        write = scheduler.atomic_json
        account = '东北证券'
        opening = position(300, '2026-12-27', account=account)
        opening['holdings'][0].update(name='紫金矿业', current_price=1)
        opening['raw_sha256'] = DIGEST
        write(book/'statement_positions.json', [opening])
        cover = dict(account=account, source='broker', start='20261227', end='20261228',
                     raw_sha256=DIGEST, receipt_validation='nesc-stock-flow-v1')
        write(book/'statement_coverage.json', [cover])
        header = 'account,market,currency,code,name,source,date,action,quantity,price\n'
        sale = f'{account},CN,CNY,601899,紫金矿业,broker,20261228,sell,-300,1\n'
        (book/'trades.csv').write_text(header)
        change = dict(account=account, market='CN', currency='CNY', code='601899',
                      id='net', quantity=-300, action='net_decrease', status='pending',
                      interval_start='2026-12-27T19:28:06+08:00', interval_end='2026-12-28T16:59:59+08:00')
        observed = dict(position(0, CLOSE, 'ths_macos_ax', account),
                        id='obs', scope='full', cost_basis='unknown', time_precision='timestamp',
                        observed_at=change['interval_end'], effective_at=change['interval_end'])
        provisional = dict(schema_version=1, observations=[observed], changes=[change])
        write(book/'provisional_holdings.json', provisional)

        def category():
            view = scheduler.refresh_view(self.exchange, self.methods, self.queue, NEXT)
            return view['items'][0]['category']

        self.assertEqual(category(), 'cooldown')
        (book/'trades.csv').write_text(header+sale)
        self.assertEqual(category(), 'cooldown')
        change['status'] = 'superseded_by_statement'
        write(book/'provisional_holdings.json', provisional)
        self.assertEqual(category(), 'retired')
        # A zero closing statement alone could back-calculate 300 from the sell.
        # This does not independently prove the opening inventory.
        write(book/'statement_positions.json', [dict(opening, as_of=CLOSE, holdings=[])])
        self.assertEqual(category(), 'cooldown')
        write(book/'statement_positions.json', [opening])
        write(book/'pending_import.json', {})
        self.assertEqual(category(), 'cooldown')
        (book/'pending_import.json').unlink()
        cover.pop('receipt_validation')
        write(book/'statement_coverage.json', [cover])
        self.assertEqual(category(), 'cooldown')
