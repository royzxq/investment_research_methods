#!/usr/bin/env python3
"""Summarize frozen isolated research; never writes production or stock report indexes."""
from pathlib import Path
import json

P = Path(__file__).resolve().parent
def load(name):
    return json.loads((P / name).read_text())

a, x, c = [load(code + '/results.json') for code in ['09988', '01810', '600988']]
xr = x['selected_input_recommendation']
comparison = {
    'schema': 'isolated-three-stock-evidence-comparison/v1',
    'execution_date': '2026-11-15',
    'production_eligible': False,
    'full_research_started': False,
    'original_controls_reassessed': False,
    'prior_reference': 'historical_reference/assessment.md',
    'interpretation': 'One new conditional research assessment per company, not two new model votes. Historical pre-switch prices are diagnostics, not model-fitting targets. No claim that higher P1 is more accurate.',
    'stocks': {
        '09988': {
            'valuation_date': a['valuation_date'], 'currency': 'HKD',
            'original_v50': a['original_v50'], 'original_p1': a['original_p1'],
            'conditional_v50': a['new_research_v50'], 'conditional_p1': a['new_research_p1'],
            'adoption': 'conditional research baseline; financial bridge and future earnings are assumptions, not deterministic correction',
            'discounts': {'d_base': .25, 'r_chip': 0, 'r_v5': 0, 'r_gov': 0, 'r_terminal': 0},
            'waterfall': a['waterfall'], 'scenarios': a['scenario_summary'],
            'ordinary_equity_pe_crosscheck': a['pe_crosscheck'],
        },
        '01810': {
            'valuation_date': x['identity']['valuation_date'], 'currency': 'HKD',
            'original': {k: v['base'] for k, v in x['original_replay'].items()},
            'conditional_v50': float(xr['v50_base']),
            'conditional_p1': float(xr['conditional_p1_after_identified_india_full_loss_reserve']),
            'adoption': 'conditional baseline with explicit12% unlevered operating hurdle and one identified legal full-loss reserve; neither an expected loss estimate nor complete legal-risk clearance',
            'discounts': {'d_base': float(xr['d_base_return_hurdle']), 'r_chip': 0, 'r_v5': 0, 'r_gov': float(xr['r_gov_identified_reserve_equivalent']), 'r_terminal': 0},
            'p1_before_identified_tail': float(xr['p1_before_independent_tail']),
            'retaining_all_legacy_discounts': {'codex': float(xr['old_codex_all_discounts_on_new_v50']), 'dsh': float(xr['old_dsh_all_discounts_on_new_v50'])},
            'waterfall': x['waterfall'], 'required_return_sensitivity': x['return_hurdle_sensitivity'],
            'identified_india_tail': x['identified_india_tail'],
        },
        '600988': {
            'valuation_date': c['valuation_date'], 'currency': 'CNY',
            'original': c['original'], 'conditional_whole_company_v50': None, 'conditional_whole_company_p1': None,
            'adoption': 'do not select a new full-company point price: available gold-asset DCF is incomplete and PE15 lacks reserve-replacement support',
            'new_cash_only_PE15_conditions': c['pe_incremental_capital_conditions'],
            'finite_gold_asset_diagnostic': c['gold_asset_base_conditional_diagnostic'],
            'reverse_diagnostic': c['reverse_price'],
        },
    },
}
(P / 'comparison.json').write_text(json.dumps(comparison, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({code: {k: v for k, v in row.items() if k in ['valuation_date', 'conditional_v50', 'conditional_p1', 'conditional_whole_company_v50', 'conditional_whole_company_p1']} for code, row in comparison['stocks'].items()}, ensure_ascii=False, indent=2))
