"""Read-only checks on explicit inputs, including three historical arithmetic questions."""
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from decimal import Decimal, localcontext
from io import StringIO
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import investment_valuation_reconcile as audit


def reverse(**changes):
    case = dict(id='reverse', source='DSH 2026-12-09 §6', kind='reverse', price=24.96,
                shares=25_741_070_557, fx_to_quote=1 / .85597, net_assets=1080.98441,
                multiple=15, model_basis='after_tax', base_basis='pre_tax', base_profit=187,
                tax_rate=.25, reported_ratio=1.58, tolerance=.005)
    return {**case, **changes}


def holding(**changes):
    case = dict(id='t1', source='DSH 2026-12-09 §7', kind='holding', price=21.835,
                shares=25_741_070_557, fx_to_quote=1 / .85597, net_assets=1080.98441,
                multiple=15, annual_return=.1, distributions=[0, 0], reported_profit=220, tolerance=.5)
    return {**case, **changes}


def assets(amount=None):
    return dict(id='assets', source='Grok 2026-12-09 and issuer Q3 notes 13 and 6', kind='assets',
                items=[dict(id='cash', amount=1969, includes=['treasury']),
                       dict(id='long_fv', amount=905.95675, includes=['treasury'])],
                overlaps=[dict(component='treasury', amount=amount)])


def check(case):
    return audit.reconcile(dict(cases=[case]))['cases'][0]


class ValuationReconcileTests(unittest.TestCase):
    def test_audit_uses_forward_profit_and_signed_bridge_not_prose(self):
        model = dict(kind="profit_pe", amount_unit="100_million", currency="CNY",
                     shares=25741161557, fx_to_quote=1.1675423234092235, horizon="FY2027",
                     profit_basis="税后经营利润", scenarios=dict(base=dict(
                         profit=140.25, pe=15, equity_value=3184.73441,
                         equity_adjustments=[dict(amount=1100), dict(amount=-19.01559)])))
        market = dict(price=24.10, as_of="2026-12-11")
        data = dict(schema_version=audit.consistency.SCHEMA, identity=dict(currency="HKD"),
                    valuation=model, valuation_review=dict(market_check=market))
        def run():
            report = ("文中声称 187 亿元的 1.51 倍\n" + audit.consistency.START +
                      "\n```json\n" + json.dumps(data) + "\n```\n" + audit.consistency.END)
            return audit.report_reverse(report)
        result = run()
        self.assertEqual(result['status'], 'calculated')
        self.assertAlmostEqual(float(result['implied_ratio']), 2.0118436433)
        self.assertAlmostEqual(float(result['implied_multiple']), 30.177654649)
        self.assertEqual(result['price_check'], Decimal('24.10'))
        self.assertEqual(result['base_profit'], Decimal('140.25'))
        model['scenarios']['base']['equity_value'] = 4000
        with self.assertRaisesRegex(ValueError, 'equity_value'):
            run()
        market['price'] = None
        self.assertEqual(run()['status'], 'unknown')
        model['kind'] = 'other'
        self.assertEqual(run()['status'], 'not_applicable')

    def test_report_mode_refuses_duplicate_blocks_and_keeps_old_audits(self):
        data = dict(schema_version=audit.consistency.CAPITAL_SCHEMA, valuation=dict(kind='profit_pe'))
        report = (audit.consistency.START + "\n```json\n" + json.dumps(data) +
                  "\n```\n" + audit.consistency.END)
        with self.assertRaisesRegex(ValueError, 'exactly one'):
            audit.report_reverse(report + report)
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / 'archived.md'
            p.write_text(report)
            out = StringIO()
            with redirect_stdout(out):
                audit.main(['--report', str(p)])
            self.assertEqual(json.loads(out.getvalue())['reverse']['reason'], 'no_frozen_market_check')
            self.assertEqual(p.read_text(), report)

    def test_reverse_converts_base_before_comparing_forward_multiple(self):
        result = check(reverse())
        self.assertEqual(result['status'], 'mismatch')
        self.assertEqual(result['model_base_profit'], Decimal('140.25'))
        self.assertAlmostEqual(result['required_profit'], Decimal('294.57321316686'))
        self.assertAlmostEqual(result['implied_ratio'], Decimal('2.1003437659'))
        self.assertAlmostEqual(result['implied_multiple'], Decimal('31.5051564884'))
        self.assertAlmostEqual(result['price_from_reported_ratio'], Decimal('19.9917969636'))
        self.assertEqual(result['price_check'], Decimal('24.96'))
        self.assertEqual(check(reverse(reported_ratio=2.10))['status'], 'match')

    def test_inverse_tax_direction_and_exact_boundary(self):
        # A repeating pre-tax base of 4/3, at a required 2, yields exactly 1.5.
        case = reverse(price=5, shares=100_000_000, fx_to_quote=1, net_assets=-1, multiple=3,
                       base_basis='after_tax', model_basis='pre_tax', base_profit=1,
                       reported_ratio=1.495, tolerance=.005)
        with localcontext() as context:
            context.prec = 3
            self.assertEqual(check(case)['status'], 'match')
            self.assertEqual(check(case)['gap'], Decimal('.005'))
            case['reported_ratio'] = 1.49499
            self.assertEqual(check(case)['status'], 'mismatch')
        case.update(base_basis='pre_tax', base_profit=2, reported_ratio=1, tolerance=0)
        self.assertEqual(check(case)['status'], 'match')  # no second tax deduction

    def test_unknown_comparison_cannot_pass(self):
        for case in [reverse(tax_rate=None), reverse(base_profit=-1), reverse(base_profit=0),
                     reverse(net_assets=8_000), reverse(reported_ratio=None), holding(reported_profit=None),
                     holding(distributions=[0, None]), holding(distributions=[0, 100])]:
            with self.subTest(case=case):
                self.assertEqual(check(case)['status'], 'unknown')
        case = reverse()
        del case['tax_rate']
        self.assertEqual(check(case)['reason'], 'missing_tax_bridge')

    def test_two_year_threshold_requires_same_profit_and_net_assets(self):
        result = check(holding())
        self.assertEqual(result['status'], 'mismatch')
        self.assertEqual(result['terminal_price'], Decimal('26.42035'))
        self.assertAlmostEqual(result['required_profit'], Decimal('316.0243762568'))
        self.assertAlmostEqual(result['price_from_reported_profit'], Decimal('16.4324072092'))
        self.assertEqual(result['price_check'], Decimal('21.835'))
        self.assertAlmostEqual(check(holding(annual_return=0))['required_profit'], Decimal('248.6699'), places=3)

    def test_annual_distribution_timing_and_conversion(self):
        # 10 * 1.1 - 1 = 10, then 10 * 1.1 - 2 = 9.
        case = holding(price=10, fx_to_quote=2, shares=400_000_000, net_assets=2,
                       multiple=4, distributions=[1, 2], reported_profit=4, tolerance=0)
        result = check(case)
        self.assertEqual(result['terminal_price'], 9)
        self.assertEqual(result['price_from_reported_profit'], 10)
        self.assertEqual(result['status'], 'match')
        case['distributions'].reverse()
        self.assertEqual(check(case)['status'], 'mismatch')

    def test_shared_label_does_not_assume_full_carrying_amount(self):
        case = assets()
        for overlaps in (case['overlaps'], []):
            case['overlaps'] = overlaps
            result = check(case)
            self.assertEqual(result['status'], 'possible_overlap')
            self.assertEqual(result['shared'][0]['items'], ['cash', 'long_fv'])
            self.assertIsNone(result['duplicate_amount'])
            self.assertIsNone(result['known_duplicate_amount'])
        case['items'][1]['includes'] = []
        self.assertEqual(check(case)['status'], 'no_declared_overlap')
        case['items'][1]['includes'] = None
        self.assertEqual(check(case)['status'], 'unknown')

    def test_multiple_owners_and_partial_evidence(self):
        case = assets(27)
        case['items'].append(dict(id='third', amount=45, includes=['treasury']))
        result = check(case)
        self.assertEqual(result['status'], 'confirmed_overlap')
        self.assertEqual(result['duplicate_amount'], 54)
        for item in case['items'][:2]:
            item['includes'].append('other')
        result = check(case)
        self.assertEqual(result['status'], 'possible_overlap')
        self.assertEqual(result['known_duplicate_amount'], 54)
        self.assertIsNone(result['duplicate_amount'])
        case['overlaps'].append(dict(component='other', amount=900))
        with self.assertRaisesRegex(ValueError, 'exceeds'):
            check(case)

    def test_standalone_item_included_by_parent_and_nested_totals(self):
        case = assets()
        case['items'][1].update(id='treasury', includes=[])
        self.assertEqual(check(case)['status'], 'possible_overlap')
        case['items'][1]['includes'] = ['cash']
        with self.assertRaisesRegex(ValueError, 'nested'):
            check(case)

    def test_malformed_cases_and_duplicate_ids(self):
        bad_cases = [reverse(shares=1.5), reverse(shares=True), reverse(shares=0), reverse(price='24.96'),
                     reverse(model_basis='EBIT'), reverse(tax_rate=1), reverse(tax_rate=-1),
                     reverse(extra=1), reverse(source=' '), reverse(kind='other'), reverse(multiple=0),
                     reverse(fx_to_quote=0), reverse(net_assets=float('inf')), holding(annual_return=-1),
                     holding(distributions=[]), holding(distributions=[-1]), holding(tolerance=-1),
                     assets(1000), assets(-5)]
        for bad in [*bad_cases, None]:
            with self.subTest(case=bad), self.assertRaises(ValueError):
                check(bad)
        for cases in [[], [reverse(), reverse()]]:
            with self.assertRaises(ValueError):
                audit.reconcile(dict(cases=cases))
        for key, value in [('id', 'cash'), ('includes', ['treasury', 'treasury']), ('includes', []),
                           ('includes', ['treasury '])]:
            case = assets()
            case['items'][1][key] = value
            with self.assertRaises(ValueError):
                check(case)

    def test_cli_and_library_preserve_inputs_and_report_diagnostics(self):
        data = dict(cases=[reverse(), holding(), assets()])
        original = deepcopy(data)
        audit.reconcile(data)
        self.assertEqual(data, original)
        out = StringIO()
        with patch.object(Path, 'read_text', return_value=json.dumps(data)), redirect_stdout(out):
            audit.main(['cases.json'])
        report = json.loads(out.getvalue())
        self.assertTrue(report['diagnostic_only'])
        self.assertEqual([c['status'] for c in report['cases']], ['mismatch', 'mismatch', 'possible_overlap'])
        self.assertIsNone(report['cases'][2]['duplicate_amount'])

    def test_cli_rejects_ambiguous_and_nonfinite_json_without_emitting_partial_results(self):
        for raw in ('{"cases":[],"cases":[]}', '{"cases":[NaN]}', '{"cases":'):
            out = StringIO()
            with patch.object(Path, 'read_text', return_value=raw), redirect_stdout(out), redirect_stderr(StringIO()):
                with self.assertRaises(SystemExit) as exc:
                    audit.main(['bad.json'])
            self.assertEqual(exc.exception.code, 2)
            self.assertEqual(out.getvalue(), '')


if __name__ == '__main__':
    unittest.main()
