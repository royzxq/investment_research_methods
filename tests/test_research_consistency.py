"""Research arithmetic/state failure paths, independent of model/network calls."""
from copy import deepcopy
import hashlib
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT/'tests'))
from scripts import research_consistency as checks
from research_audit_fixture import audit_for, valuation_review_for


def example():
    doc = {
        'meta': dict(schema_version='stock-research/v3', code='600066.SH', name='离线样例',
                     valuation_date='2026-10-15', currency='CNY', generator='codex', report_path='research/example.md'),
        'price_map': dict(mode='tracking', reason='offline', v50=dict(low=20, base=24, high=30),
                          p1=dict(base=12), p2=dict(status='cancelled', price=None, reason='offline'),
                          t1=dict(price_condition='接近V50上沿时复核', events=['review']),
                          t2=dict(price_condition='明显高于V50上沿时复核', events=['failure'])),
        'monitoring': [dict(variable='income', current=None, as_of=None, trigger='falls',
                            action='review', source='offline', next_check='next report')],
    }
    return audit_for(doc), doc


class ResearchConsistencyTests(unittest.TestCase):
    def test_new_delivery_rejects_empty_optional_clearance_stage(self):
        import json
        doc = dict(meta=dict(schema_version='stock-research/v4'))
        for stage in (None, '', ' ', 0):
            audit = dict(constraints=[dict(id='R6', clearance=dict(evidence=[], stage=stage))])
            text = checks.START + '\n```json\n' + json.dumps(audit) + '\n```\n' + checks.END
            with self.subTest(stage=stage), self.assertRaisesRegex(ValueError, 'clearance.stage'):
                checks.validate_report(text, doc, new_delivery=True)
        audit = dict(constraints=[dict(id='R6', clearance=None)])
        text = checks.START + '\n```json\n' + json.dumps(audit) + '\n```\n' + checks.END
        with self.assertRaisesRegex(ValueError, 'clearance: expected object'):
            checks.validate_report(text, doc, new_delivery=True)

    def test_full_chain_and_visible_view_round_trip_preserve_quotes(self):
        audit, doc = example()
        before = deepcopy(doc)
        report = checks.render_report_block(audit, doc)
        result = checks.validate_report(report, doc)
        self.assertEqual(result['status'], 'passed')
        self.assertEqual(result['discount_factor'], .5)
        self.assertEqual(doc, before)
        with self.assertRaisesRegex(ValueError, 'visible calculation view'):
            checks.validate_report(report.replace('| base | 100 |', '| base | 405 |'), doc)

    def test_profit_equity_shares_and_quote_mismatches_fail(self):
        for field, value, error in [('profit', 50, 'base.profit'),
                                    ('equity_value', 575, 'base.equity_value'),
                                    ('net_margin', 24, 'fraction')]:
            audit, doc = example()
            audit['valuation']['scenarios']['base'][field] = value
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, error):
                checks.validate_audit(audit, doc)
        audit, doc = example()
        audit['valuation']['shares'] = 10
        with self.assertRaisesRegex(ValueError, 'V50 mismatch'):
            checks.validate_audit(audit, doc)
        audit, doc = example()
        doc['price_map']['p1']['base'] = 13
        with self.assertRaisesRegex(ValueError, 'P1 formula'):
            checks.validate_audit(audit, doc)

    def test_profit_adjustment_requires_sourced_bridge(self):
        audit, doc = example()
        row = audit['valuation']['scenarios']['base']
        row['net_margin'] = .20
        row['adjustments'] = [dict(id='scope', amount=4, reason='explicit scope bridge', source='original note')]
        checks.validate_audit(audit, doc)
        row['adjustments'][0]['source'] = ''
        with self.assertRaisesRegex(ValueError, 'adjustment.source'):
            checks.validate_audit(audit, doc)

    def test_non_pe_uses_unrounded_research_value_without_repricing_quote(self):
        audit, doc = example()
        audit['valuation'] = dict(kind='other', reason='PFCF independently derived in report',
                                  unrounded_v50=dict(low=20, base=24.005, high=30))
        doc['price_map']['v50']['base'] = 24.01
        doc['price_map']['p1']['base'] = 12.00
        # 24.005 * .5 = 12.0025 rounds to 12.00; using 24.01 would give 12.01.
        checks.validate_audit(audit, doc)

    def test_risk_in_profit_or_eligibility_cannot_be_charged_again(self):
        for owner in ('margin', 'multiple', 'eligibility'):
            audit, doc = example()
            audit['risks'][0]['owner'] = owner
            with self.subTest(owner=owner), self.assertRaisesRegex(ValueError, 'already absorbed'):
                checks.validate_audit(audit, doc)
        audit, doc = example()
        audit['discounts']['r_v5'].update(value=.05, range=[.03, .07], risk_ids=['estimation'])
        with self.assertRaisesRegex(ValueError, 'already absorbed'):
            checks.validate_audit(audit, doc)

    def test_freeze_cannot_hide_in_tracking_and_release_requires_every_blocker(self):
        audit, doc = example()
        audit['constraints'] = [dict(id=ident, effect=effect, status='unknown', reason='missing evidence',
                                     release_conditions=['verify evidence'])
                                for ident, effect in (('D5', 'freeze'), ('R9', 'eligibility'))]
        audit['release_all_of'] = ['D5', 'R9']
        audit['constraints'][0]['clearance'] = dict(stage='deepening', evidence=[])
        with self.assertRaisesRegex(ValueError, 'hidden as tracking'):
            checks.validate_audit(audit, doc)
        doc['price_map']['mode'] = 'frozen'
        checks.validate_audit(audit, doc)
        audit['release_all_of'] = ['R9']
        with self.assertRaisesRegex(ValueError, 'ALL unresolved'):
            checks.validate_audit(audit, doc)
        audit['release_all_of'] = {'any_of': ['D5', 'R9']}
        with self.assertRaisesRegex(ValueError, 'expected list'):
            checks.validate_audit(audit, doc)

    def test_r9_only_and_d5_not_applicable_can_keep_observation_price(self):
        audit, doc = example()
        audit['constraints'] = [dict(id='D5', effect='freeze', status='not_applicable',
                                     reason='earnings review, no rotation/new reception use', release_conditions=[]),
                                dict(id='R9', effect='eligibility', status='blocking',
                                     reason='historical percentiles missing', release_conditions=['verify R9'])]
        audit['release_all_of'] = ['R9']
        doc['price_map']['mode'] = 'observation'
        checks.validate_audit(audit, doc)
        doc['price_map']['mode'] = 'buy_candidate'
        with self.assertRaisesRegex(ValueError, 'forbids buy_candidate'):
            checks.validate_audit(audit, doc)

    def test_restrictive_mode_requires_its_actual_declared_constraint(self):
        for mode in ('frozen', 'rejected', 'unavailable'):
            audit, doc = example()
            doc['price_map']['mode'] = mode
            if mode != 'frozen':
                doc['price_map']['p1'] = None
                audit['p1_basis'] = {}
            with self.subTest(mode=mode), self.assertRaisesRegex(ValueError, mode + ' mode requires'):
                checks.validate_audit(audit, doc)

    def test_r21_waiting_cannot_be_declared_full_d5_clearance(self):
        audit, doc = example()
        audit['constraints'] = [dict(id='D5', effect='eligibility', status='clear',
            reason='market use explicitly applies', release_conditions=[],
            clearance=dict(stage='waiting_review', evidence=['R21 exit evidence']))]
        with self.assertRaisesRegex(ValueError, 'R21 exit/waiting'):
            checks.validate_audit(audit, doc)
        audit['constraints'][0]['clearance'] = dict(stage='rebuild_review_complete', evidence=['original rebuild and company review evidence'])
        checks.validate_audit(audit, doc)

    def test_baseline_changes_require_reason_evidence_and_matching_original(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            audit, doc = example()
            report = checks.render_report_block(audit, doc)
            path = root/'prior.md'
            path.write_text(report)
            baseline = dict(report_path='prior.md', sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                            discounts={key: dict(value=entry['value'], quote='explicit offline assumption')
                                       for key, entry in audit['discounts'].items()})
            audit['baseline'] = baseline
            for entry in audit['discounts'].values():
                entry['change']['kind'] = 'unchanged'
            checks.validate_audit(audit, doc, root=root)
            audit['discounts']['d_base']['value'] = .4
            with self.assertRaisesRegex(ValueError, 'drift without classified'):
                checks.validate_audit(audit, doc, root=root)
            audit['discounts']['d_base']['change'].update(kind='correction', reason='remove duplicate uncertainty')
            with self.assertRaisesRegex(ValueError, 'requires evidence'):
                checks.validate_audit(audit, doc, root=root)
            audit['discounts']['d_base']['change']['evidence'] = ['identified duplicate in original model']
            doc['price_map']['p1']['base'] = 14.4
            checks.validate_audit(audit, doc, root=root)
            baseline['discounts']['d_base']['value'] = .9
            with self.assertRaisesRegex(ValueError, 'original audit'):
                checks.validate_audit(audit, doc, root=root)

    def test_duplicate_json_blocks_keys_and_nonfinite_values_fail(self):
        audit, doc = example()
        report = checks.render_report_block(audit, doc)
        with self.assertRaisesRegex(ValueError, 'exactly one'):
            checks.validate_report(report + report, doc)
        with self.assertRaisesRegex(ValueError, 'duplicate JSON key'):
            checks.extract_audit(report.replace('"schema_version":', '"schema_version":"x", "schema_version":', 1))
        audit['discounts']['d_base']['value'] = float('nan')
        with self.assertRaisesRegex(ValueError, 'nonfinite'):
            checks.validate_audit(audit, doc)

    def test_legacy_rejected_baseline_with_no_discount_values_does_not_invent_them(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root/'prior.md'
            path.write_text('核心事实缺失，本轮不提供估值与折扣参数。')
            audit, doc = example()
            audit['baseline'] = dict(report_path='prior.md', sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                discounts={key: dict(value=None, range=None, quote=path.read_text()) for key in checks.DISCOUNTS})
            checks.validate_audit(audit, doc, root=root)



class CapitalAuditTests(unittest.TestCase):
    def example(self, version='stock-research-audit/v3'):
        _, doc = example()
        doc['meta']['schema_version'] = 'stock-research/v4'
        for key in ('p2', 't2'):
            doc['price_map'].pop(key)
        doc['price_map']['t1'].pop('events')
        doc['monitoring'] = []
        doc['research_controls'] = {s: dict(status='unknown', refs=['RESEARCH_ELIGIBILITY']) for s in ('entry','add')}
        doc['research_controls']['holding'] = dict(status='normal', refs=[])
        audit = audit_for(doc)
        audit['schema_version'] = version
        if version.endswith('/v3'):
            for row in audit['valuation']['scenarios'].values():
                row['equity_adjustments'] = []
        return audit, doc

    def test_cash_and_claims_keep_real_pe_and_render_bridge(self):
        audit, doc = self.example()
        row = audit['valuation']['scenarios']['base']
        row['equity_adjustments'] = [dict(id='cash', amount=40, reason='net proceeds excluding interest income', source='issuer note'),
                                     dict(id='spent', amount=-10, reason='incremental investment needed by forecast', source='project note')]
        row['equity_value'] = 270
        doc['price_map']['v50']['base'] = 27
        doc['price_map']['p1']['base'] = 13.5
        before = deepcopy(doc)
        report = checks.render_report_block(audit, doc)
        result = checks.validate_report(report, doc, expected_schema='stock-research-audit/v3', require_lifecycle=True)
        self.assertEqual(result['schema_version'], 'stock-research-audit/v3')
        self.assertIn('权益调整', report)
        self.assertIn('cash', report)
        self.assertEqual(row['pe'], 10)
        self.assertEqual(doc, before)
        row['equity_value'] = 240
        with self.assertRaisesRegex(ValueError, 'equity_value'):
            checks.validate_audit(audit, doc)

    def test_equity_adjustment_sources_ids_and_finite_amounts(self):
        for mutation, error in [('missing', 'equity_adjustments'), ('source', 'source'), ('duplicate', 'duplicate'), ('nan', 'nonfinite'), ('cross', 'duplicate')]:
            audit, doc = self.example()
            row = audit['valuation']['scenarios']['base']
            item = dict(id='cash', amount=0, reason='explicit no balance', source='issuer note')
            row['equity_adjustments'] = [item]
            if mutation == 'missing': row.pop('equity_adjustments')
            if mutation == 'source': item['source'] = ''
            if mutation == 'duplicate': row['equity_adjustments'].append(deepcopy(item))
            if mutation == 'nan': item['amount'] = float('nan')
            if mutation == 'cross': row['adjustments'] = [deepcopy(item)]
            with self.subTest(mutation=mutation), self.assertRaisesRegex(ValueError, error):
                checks.validate_audit(audit, doc)

    def test_equity_risk_cannot_be_discounted_again(self):
        audit, doc = self.example()
        audit['risks'].append(dict(id='cash_claim', description='cash already deducted', owner='equity_adjustment', scope='same cash claim', source='note'))
        checks.validate_audit(audit, doc)
        audit['discounts']['d_base']['risk_ids'].append('cash_claim')
        with self.assertRaisesRegex(ValueError, 'already absorbed'):
            checks.validate_audit(audit, doc)

    def test_version_pairs_and_frozen_schema_enforcement(self):
        for version in ('stock-research-audit/v2','stock-research-audit/v3'):
            audit, doc = self.example(version)
            report = checks.render_report_block(audit, doc)
            self.assertEqual(checks.validate_report(report, doc, require_lifecycle=True)['schema_version'], version)
            other = 'stock-research-audit/v3' if version.endswith('/v2') else 'stock-research-audit/v2'
            with self.assertRaisesRegex(ValueError, 'frozen audit contract'):
                checks.validate_report(report, doc, expected_schema=other)
            _, legacy = example()
            with self.assertRaisesRegex(ValueError, 'contract mismatch'):
                checks.validate_audit(audit, legacy)
        audit, doc = self.example('stock-research-audit/v2')
        audit['valuation']['scenarios']['base']['equity_adjustments'] = []
        with self.assertRaisesRegex(ValueError, 'equity_adjustments'):
            checks.validate_audit(audit, doc)

    def test_v2_baseline_v3_recovery_and_non_pe(self):
        audit, doc = self.example('stock-research-audit/v2')
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            old = checks.render_report_block(audit, doc)
            (root/'prior.md').write_text(old)
            audit['schema_version'] = 'stock-research-audit/v3'
            audit['valuation'] = dict(kind='other', reason='actual DCF; no PE', unrounded_v50=dict(low=20, base=24, high=30))
            audit['baseline'] = dict(report_path='prior.md', sha256=hashlib.sha256(old.encode()).hexdigest(),
                discounts={k:dict(value=v['value'],quote='explicit offline assumption') for k,v in audit['discounts'].items()})
            for entry in audit['discounts'].values(): entry['change']['kind'] = 'unchanged'
            report = checks.render_report_block(audit, doc, root=root)
            doc['price_map']['mode'] = 'frozen'
            for scope in ('entry','add'):
                doc['research_controls'][scope] = dict(status='blocked', refs=['RESEARCH_ELIGIBILITY','METHOD_COMPATIBILITY'])
            derived = checks.isolate_report(report, doc, root=root)
            checks.validate_report(derived, doc, root=root, expected_schema='stock-research-audit/v3')
            self.assertEqual((root/'prior.md').read_text(), old)

class ValuationAuditTests(unittest.TestCase):
    def example(self):
        audit, doc = CapitalAuditTests().example()
        audit['schema_version'] = 'stock-research-audit/v4'
        audit['valuation_review'] = valuation_review_for(doc)
        return audit, doc

    def test_v4_review_roundtrip_and_legacy_v3_preserved(self):
        audit, doc = self.example()
        before = deepcopy(doc)
        report = checks.render_report_block(audit, doc)
        checks.validate_report(report, doc, expected_schema='stock-research-audit/v4')
        self.assertIn('估值假设与市价差异', report)
        self.assertEqual(doc, before)
        old, doc = CapitalAuditTests().example()
        checks.validate_report(checks.render_report_block(old, doc), doc,
                               expected_schema='stock-research-audit/v3')

    def test_v4_missing_review_future_price_or_false_reverse_fails(self):
        for problem, error in [('missing', 'valuation_review'), ('future', 'market.*date'),
                               ('source', 'source'), ('reverse', 'reverse')]:
            audit, doc = self.example()
            if problem == 'missing': audit.pop('valuation_review')
            if problem == 'future': audit['valuation_review']['market_check']['as_of'] = '2099-01-01'
            if problem == 'source': audit['valuation_review']['market_check']['source'] = ''
            if problem == 'reverse': audit['valuation_review']['reverse_dcf']['status'] = 'solved'
            with self.subTest(problem=problem), self.assertRaisesRegex(ValueError, error):
                checks.validate_audit(audit, doc)

    def test_frozen_v3_cannot_silently_accept_v4_fields(self):
        audit, doc = self.example()
        audit['schema_version'] = 'stock-research-audit/v3'
        with self.assertRaisesRegex(ValueError, 'valuation_review'):
            checks.validate_audit(audit, doc)

    def dcf_example(self):
        from test_research_valuation import example as dcf_model
        from scripts.research_valuation import solve_reverse_dcf
        audit, doc = self.example()
        audit['valuation'] = dcf_model()
        doc['price_map']['v50'] = dict(low=85, base=160, high=235)
        doc['price_map']['p1'] = dict(base=80)
        market = audit['valuation_review']['market_check']
        market['price'] = 180
        case = dict(scenario='base', segment_id='core', variable='terminal_margin',
                    target_price=180, lower=.01, upper=.5)
        case.update(solve_reverse_dcf(audit['valuation'], **case))
        audit['valuation_review']['reverse_dcf'] = dict(status='solved', reason='conditional terminal margin only', cases=[case])
        return audit, doc

    def test_dcf_full_audit_reverse_and_visible_bridge(self):
        audit, doc = self.dcf_example()
        report = checks.render_report_block(audit, doc)
        checks.validate_report(report, doc, expected_schema='stock-research-audit/v4')
        self.assertIn('经营价值', report)
        for problem, error in [('cash','equity_value'), ('reverse','parameter'), ('market','target price'), ('fx','same-currency')]:
            changed = deepcopy(audit)
            if problem == 'cash': changed['valuation']['scenarios']['base']['equity_adjustments'][0]['amount'] += 1
            if problem == 'reverse': changed['valuation_review']['reverse_dcf']['cases'][0]['parameter'] += checks.Decimal('.01')
            if problem == 'market': changed['valuation_review']['market_check']['price'] += 1
            if problem == 'fx': changed['valuation']['currency'] = 'CNY'; changed['valuation']['fx_to_quote'] = 2
            with self.subTest(problem=problem), self.assertRaisesRegex(ValueError, error):
                checks.validate_audit(changed, doc)

    def test_no_solution_is_recomputed_and_not_used_to_hide_invalid_model(self):
        audit, doc = self.dcf_example()
        case = audit['valuation_review']['reverse_dcf']['cases'][0]
        for key in ('parameter','modeled_price','residual'): case.pop(key)
        audit['valuation_review']['reverse_dcf']['status'] = 'no_solution'
        with self.assertRaisesRegex(ValueError, 'has a solution'):
            checks.validate_audit(audit, doc)
        case['upper'] = .02
        checks.validate_audit(audit, doc)
        case['segment_id'] = 'nonexistent'
        with self.assertRaisesRegex(ValueError, 'unknown segment'):
            checks.validate_audit(audit, doc)

    def test_dcf_render_survives_decimal_json_precision_roundtrip(self):
        from decimal import localcontext
        import json
        from scripts.research_valuation import evaluate_dcf
        audit, doc = self.dcf_example()
        # Independent arithmetic at high precision as used by research notebooks.
        with localcontext() as ctx:
            ctx.prec = 50
            for row in audit['valuation']['scenarios'].values():
                row['segments'][0]['years'][0]['capex'] = 1
                row['equity_value'] = checks.Decimal(str(row['equity_value'])) - checks.Decimal(1)/checks.Decimal('1.1')
            values = evaluate_dcf(audit['valuation'])['values']
            doc['price_map']['v50'] = {k:float(checks.quote_round(v,'CNY')) for k,v in values.items()}
            doc['price_map']['p1']['base'] = float(checks.quote_round(values['base']/2,'CNY'))
            audit['valuation_review']['reverse_dcf'] = dict(status='unavailable',reason='precision regression only',cases=[])
            report = checks.render_report_block(audit, doc)
        doc = json.loads(json.dumps(doc), parse_float=checks.Decimal)
        checks.validate_report(report, doc)


if __name__ == '__main__':
    unittest.main()
