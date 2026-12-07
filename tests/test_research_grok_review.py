"""Decision boundaries, missing observations and reproducibility of price-only Grok routing."""
from pathlib import Path
import tempfile
import unittest

from scripts import research_grok_review as review


def quote(p1=100, t1=140):
    return dict(mode='tracking', v50=130, p1=p1, p1_quotes={'base': p1}, t1=t1,
                t1_condition='股价≥140元/股',
                controls={'entry':'blocked','add':'blocked','holding':'normal'})


class GrokReviewTests(unittest.TestCase):
    def test_only_triggered_fields_with_enough_real_quotes(self):
        sides = dict(codex=quote(44.56, 60.44), dsh=quote(49.48, 73.34))
        def prices(grok):
            return review.field_prices(dict(opinions=sides, **review.decide(sides)), grok)
        for t1, expected in ((31.83, 60.44), (65, 65), (1000, 73.34)):
            changes = prices(quote(32.68, t1))
            self.assertEqual(set(changes), {'t1'})
            self.assertEqual((changes['t1']['method'], changes['t1']['value']), ('median', expected))
        self.assertEqual(prices(quote(t1=None)), {})
        sides['codex'].update(p1=None, p1_quotes=None)
        changes = prices(quote(40, None))
        self.assertEqual(changes, {'p1': dict(method='mean', value=44.74,
            reason='p1_withheld_vs_quoted', quotes=dict(codex=None, dsh=49.48, grok=40))})
        self.assertEqual(set(prices(quote(40, 65))), {'p1', 't1'})
        sides['dsh'].update(p1=None, p1_quotes={'low':40, 'high':50})
        self.assertEqual(prices(quote(40, None)), {})

    def test_strict_per_price_thresholds_in_both_directions(self):
        for policy, p1, t1 in ((review.PRICE_POLICY_V2, 10, 10), (review.POLICY, 15, 20)):
            for field, threshold in (('p1', p1), ('t1', t1)):
                boundary = 100 + threshold
                for high in (boundary - 0.01, boundary, boundary + 0.001):
                    for a, b in ((100, high), (high, 100)):
                        with self.subTest(policy=policy, field=field, pair=(a, b)):
                            seats = dict(codex=quote(**{field: a}), dsh=quote(**{field: b}))
                            result = review.decide(seats, policy)
                            expected = [f'{field}_gap_gt_{threshold}pct'] if high > boundary else []
                            self.assertEqual(result['reasons'], expected)
                            self.assertEqual(result['status'], 'triggered' if expected else 'skipped')
                            self.assertAlmostEqual(result[field + '_spread_pct'], high - 100)

    def test_decimal_price_boundaries_and_simultaneous_gaps(self):
        seats = dict(codex=quote(44, 55.5), dsh=quote(50.6, 66.6))
        self.assertEqual(review.decide(seats)['status'], 'skipped')
        seats['dsh'] = quote(50.61, 66.61)
        self.assertEqual(review.decide(seats)['reasons'], ['p1_gap_gt_15pct', 't1_gap_gt_20pct'])

    def test_close_crossings_and_opposite_qualitative_controls_are_irrelevant(self):
        seats = dict(codex=quote(100,130), dsh=quote(105,140))
        seats['codex']['controls'].update(entry='eligible', add='eligible')
        seats['dsh']['controls'].update(holding='exit_required')
        self.assertIn('p1_cross', review._decide_v1(seats, 105)['reasons'])
        self.assertIn('t1_cross', review._decide_v1(seats, 130)['reasons'])
        result = review.decide(seats)
        self.assertEqual((result['status'], result['reasons'], result['gaps']), ('skipped', [], []))

    def test_interval_and_unparsed_text_are_not_refusals(self):
        own, peer = quote(), quote()
        peer.update(p1=None, p1_quotes={'base':None, 'low':90, 'high':99},
                    t1=None, t1_condition='historical free text')
        result = review.decide(dict(codex=own, dsh=peer))
        self.assertEqual(result['status'], 'skipped')
        self.assertEqual(result['gaps'], ['p1_base', 't1_numeric'])
        own.update(p1=None, p1_quotes=None)
        self.assertEqual(review.decide(dict(codex=own, dsh=peer))['reasons'], ['p1_withheld_vs_quoted'])

    def test_explicit_no_quote_on_one_or_both_seats(self):
        no_quote = dict(quote(), p1=None, p1_quotes=None, t1=None, t1_condition=' 本轮不提供T1报价 ')
        for field, keys in (('p1', ('p1', 'p1_quotes')), ('t1', ('t1', 't1_condition'))):
            one_withheld = dict(quote(), **{key: no_quote[key] for key in keys})
            for a, b in ((quote(), one_withheld), (one_withheld, quote())):
                result = review.decide(dict(codex=a, dsh=b))
                self.assertEqual((result['status'], result['reasons']), ('triggered', [field + '_withheld_vs_quoted']))
        for a,b in ((quote(), no_quote), (no_quote, quote())):
            result = review.decide(dict(codex=a, dsh=b))
            self.assertEqual(result['reasons'], ['p1_withheld_vs_quoted','t1_withheld_vs_quoted'])
            self.assertEqual(result['gaps'], [])
        both = review.decide(dict(codex=no_quote, dsh=dict(no_quote,t1_condition='当前不适用')))
        self.assertEqual((both['status'], both['gaps']), ('skipped', []))

    def test_incomplete_seat_is_not_a_withheld_quote(self):
        result = review.decide(dict(codex=quote()))
        self.assertEqual((result['status'], result['reasons']), ('incomplete_pair', []))

    def test_immutable_record(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/'route.json'
            review.record(path, {'status':'skipped'})
            review.record(path, {'status':'skipped'})
            with self.assertRaisesRegex(ValueError, 'differs'):
                review.record(path, {'status':'triggered'})
