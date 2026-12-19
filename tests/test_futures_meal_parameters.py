"""Reproduce the DCE parameter date change with frozen, public inputs only."""
from copy import deepcopy
from datetime import datetime
import json
import unittest
from unittest.mock import patch

from scripts import futures_public_risk as risk, futures_refresh as refresh
from scripts.verify_futures_public_risk import check_meal


class MealParametersTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = (risk.ROOT / 'research/futures/maintenance/2026-12-19/evidence'
                / '2026-12-19-dce-parameters-codex.json')
        doc = json.loads(path.read_bytes())
        cls.days = refresh.coverage.sessions(doc['cal'], 'DCE', '20261026', '20261218')
        cls.raw = doc['raw']

    def session(self, code='M2701.DCE', day='20261218', tables=None):
        prior = self.days[self.days.index(day)-1]
        return risk.summarize(code, 'DCE', day, prior, tables or self.raw[code], sessions=self.days)

    def test_both_date_conventions_and_transition_without_a_hardcoded_cutover(self):
        self.assertEqual(len(self.days), 40)
        for code in ('M2701.DCE', 'M2705.DCE'):
            for prior, day in zip(self.days, self.days[1:]):
                with self.subTest(code=code, day=day):
                    row = self.session(code, day)
                    labels = [prior] if day < '20261209' else [prior, day] if day == '20261209' else [day]
                    self.assertEqual(row['issues'], [])
                    self.assertEqual(row['dce_basis']['position_source_dates'], labels)
                    self.assertEqual(row['position_source_date'], labels[0] if len(labels) == 1 else None)
                    check = check_meal(row, self.raw[code], prior, self.days)
                    self.assertEqual(check['settlement_basis_day'], prior)
                    if day >= '20261209':
                        self.assertIsNone(row['closing_table_position_limit_lots'])
        # Move a matching row back one label, after the observed transition.
        raw = deepcopy(self.raw['M2705.DCE'])
        params = raw['fut_trade_param_dce']
        params['20261217'] = dict(params.pop('20261218'), trade_date='20261217')
        self.assertEqual(self.session('M2705.DCE', tables=raw)['position_source_date'], '20261217')

    def test_same_boards_different_oi_and_settlement_margin(self):
        for code, quotas in [('M2701.DCE', (35058, 27808)), ('M2705.DCE', (93858, 97405))]:
            for day, quota in zip(('20261217', '20261218'), quotas):
                row = self.session(code, day)
                self.assertEqual(row['session_position_limit_lots'], quota)
                self.assertEqual(row['position_source_date'], day)
        row = self.session()
        self.assertEqual((row['down_limit'], row['up_limit']), (2883, 3249))
        self.assertEqual(row['dce_basis']['prior_oi'], 556168)
        self.assertEqual(row['minimum_margin_pct'], 7)
        self.assertEqual(set(row['settlement_margin_pct'].values()), {10})
        self.assertIsNone(row['closing_table_position_limit_lots'])
        for key, value in [('session_position_limit_lots', 35058), ('closing_table_position_limit_lots', 27808),
                           ('settlement_margin_pct', dict.fromkeys(risk.MARGIN_FIELDS, 7))]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                check_meal(dict(row, **{key: value}), self.raw['M2701.DCE'], '20261217', self.days)

    def test_no_synthetic_or_stale_quota_when_evidence_disagrees(self):
        for key, value in [('ts_code', 'M2705.DCE'), ('exchange', 'SHFE'), ('trade_date', '20261217'),
                           ('type', '合并限仓'), ('trade_type', '期权'), ('rise_limit', 3250),
                           ('fall_limit', 2882), ('rise_limit_rate', .07), ('spec_buy_rate', 7),
                           ('client_buy_posi_quota', None), ('client_buy_posi_quota', 35058)]:
            raw = deepcopy(self.raw['M2701.DCE'])
            raw['fut_trade_param_dce']['20261218'][key] = value
            with self.subTest(key=key, value=value):
                row = self.session(tables=raw)
                self.assertTrue(row['issues'])
                self.assertIsNone(row['session_position_limit_lots'])
                self.assertIsNone(row['position_source_date'])
        for ep, day, key in [('fut_daily', '20261217', 'oi'), ('fut_daily', '20261217', 'settle'),
                             ('ft_limit', '20261218', 'm_ratio'), ('fut_daily', '20261218', 'pre_settle')]:
            raw = deepcopy(self.raw['M2701.DCE'])
            del raw[ep][day][key]
            self.assertIsNone(self.session(tables=raw)['session_position_limit_lots'])

    def test_calendar_threshold_and_delivery_month_boundaries(self):
        code = 'M2701.DCE'
        for oi, expected in [(399999, 20000), (400000, 20000), (400020, 20001),
                             (556168, 27808), (None, None), (400000.5, None)]:
            self.assertEqual(risk.meal_limit(code, '20261218', oi, self.days), expected)
        for invalid in (None, [], self.days[:-1], self.days + self.days[-1:]):
            self.assertIsNone(risk.meal_limit(code, '20261218', 556168, invalid))
        days = self.days + ['20261221']
        self.assertEqual(risk.meal_limit(code, '20261221', 556168, days), 7500)
        days.remove('20261201')  # simulated exchange holiday
        self.assertEqual(risk.meal_limit(code, '20261221', 556168, days), 27808)
        self.assertIsNone(risk.meal_limit(code, '20270104', 556168, days))
        self.assertIsNone(risk.meal_limit('M2601.DCE', '20251121', 556168, days))
        self.assertIsNone(risk.meal_limit('MA2701.DCE', '20261218', 556168, days))

    def test_fifteenth_session_still_needs_the_actual_parameter(self):
        raw = deepcopy(self.raw['M2701.DCE'])
        day, prior = '20261221', '20261218'
        for endpoint in raw.values():
            endpoint[day] = dict(endpoint[prior], trade_date=day)
        raw['fut_daily'][prior]['settle'] = raw['fut_daily'][day]['pre_settle']
        def read():
            return risk.summarize('M2701.DCE', 'DCE', day, prior, raw, sessions=self.days + [day])
        self.assertIsNone(read()['session_position_limit_lots'])
        raw['fut_trade_param_dce'][day]['client_buy_posi_quota'] = 7500
        self.assertEqual(read()['session_position_limit_lots'], 7500)
        self.assertIsNone(read()['closing_table_position_limit_lots'])

    def test_refresh_rechecks_legacy_raw_only_and_detects_v2_tampering(self):
        code, day = 'M2701.DCE', '20261218'
        def query(endpoint, params, fields):
            return list(self.raw[code][endpoint][d] for d in self.days[-2:])
        current = risk.collect(day, day, [code], query, session_days={'DCE': self.days})
        doc = dict(configured=['M2701'], mapped={'M': 'M2701'}, roles={'M2701': ['configured']},
                   latest={'DCE': day}, pairs=[], requested={}, observed_at=current['observed_at'],
                   details={'M2701': dict(ts_code=code, latest_bar=day, volume20=1, delist_date='20270114')},
                   issues=[], source='fixture')
        payload = dict(coverage=doc, script_version=refresh.coverage.VERSION, trend=[dict(contract='M2701')],
                       economic_reversion=[], public_risk=current)
        def verify():
            report = dict(issues=[])
            with patch.object(refresh.coverage, 'verify', return_value={'DCE': self.days}):
                refresh.verify_coverage(payload, ['coverage_sha256='+refresh.coverage.digest(doc)], day,
                                        datetime.fromisoformat(doc['observed_at']), None, None, None, report)
            return report['coverage']['meal_session_risk'][0]['session_position_limit_lots']
        self.assertEqual(verify(), 27808)
        current['calendars']['DCE']['month_sessions'].pop(0)
        current['input_sha256'] = risk.evidence_key(current)
        with self.assertRaisesRegex(ValueError, 'dce_month_calendar_mismatch'):
            verify()
        row = current['rows'][0]
        row.update(session_position_limit_lots=35058, position_source_date='20261217')
        current['calendars']['DCE']['month_sessions'] = [d for d in self.days if d.startswith('202612')]
        current['input_sha256'] = risk.evidence_key(current)
        with self.assertRaisesRegex(ValueError, 'public_risk_summary_mismatch'):
            verify()
        payload['script_version'] = 'v1.18.3'
        current['schema'] = 'futures-public-risk/v1'
        del current['calendars']['DCE']['month_sessions'], row['dce_basis']
        current['input_sha256'] = risk.evidence_key(current)
        self.assertEqual(verify(), 27808)
        self.assertEqual(row['session_position_limit_lots'], 35058)
        row['up_limit'] += 1
        with self.assertRaisesRegex(ValueError, 'public_risk_summary_mismatch'):
            verify()


if __name__ == '__main__':
    unittest.main()
