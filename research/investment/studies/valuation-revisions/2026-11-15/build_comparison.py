"""Consolidate isolated analyses; never reads or writes a production quote store."""
from decimal import Decimal as D
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
KEYS = ['d_base', 'r_chip', 'r_v5', 'r_gov', 'r_terminal']


def read(name):
    return json.loads((HERE / name).read_text(), parse_float=D)


def dec(x):
    return D(str(x))


def serialize(x):
    if isinstance(x, D):
        return str(x)
    raise TypeError(type(x).__name__)


def main():
    screen = read('screening.json')
    ali, mi, gold = [read(f'{c}/results.json') for c in ['09988', '01810', '600988']]
    rows = []
    for code, name, date, ccy in [('09988', '阿里巴巴', '2026-11-09', 'HKD'), ('01810', '小米集团', '2026-11-08', 'HKD'), ('600988', '赤峰黄金', '2026-11-12', 'CNY')]:
        for model in ['codex', 'dsh']:
            sr = next(r for r in screen['reports'] if r['code'] == code and r['generator'] == model)
            discounts = {k: dec(sr['discounts'][k]['value']) for k in KEYS}
            if code == '09988':
                v = dec(ali['original_reports'][model]['scenarios']['base']['v50_hkd'])
                p = dec(ali['original_reports'][model]['base_p1_hkd_unrounded'])
                fixed_v, fixed_p = v, p
                explanation = '修正历史利润、税效、capex及资本归属的论证；独立的未来5%净利率与15倍PE未发生可确定数值变化。'
            elif code == '01810':
                v = dec(mi['old'][model]['base']['v50'])
                p = dec(mi['old'][model]['base']['conditional_discounted_value'])
                known = mi['deterministic_known_event_replay'][model]['base']
                fixed_v, fixed_p = dec(known['v50']), dec(known['conditional_p1'])
                explanation = ('已知十月行权现金微调；H2回购原来已扣。' if model == 'codex' else '补入已知H2回购和十月行权现金；完整H2现金流缺口仍未闭合。')
            else:
                b = gold['original'][model]['scenarios']['base']
                v, p = dec(b['v50_unrounded']), dec(b['p1_unrounded'])
                fixed_v, fixed_p = v, p
                explanation = '拆开等价PE与资本桥；撤销全部技改依赖10月募资的无证断言；基准报价无确定数值修正。'
            running = v
            steps = []
            for k in KEYS:
                before = running
                running *= 1 - discounts[k]
                steps.append({'discount': k, 'rate': discounts[k], 'before': before, 'p1_reduction': before - running, 'after': running})
            assert abs(running - p) < D('0.000000001'), (code, model)
            row = {'code': code, 'name': name, 'valuation_date': date, 'generator': model, 'currency': ccy,
                   'original_v50_scenarios_display': sr['v50'], 'original_p1_display': sr['p1'],
                   'original_v50_base_unrounded': v, 'original_p1_base_unrounded': p,
                   'five_discounts_unchanged_in_known_numeric_replay': discounts,
                   'original_discount_waterfall_order': KEYS, 'original_discount_waterfall': steps,
                   'known_numeric_replay': {'v50': fixed_v, 'p1': fixed_p, 'delta_v50': fixed_v-v, 'delta_p1': fixed_p-p, 'explanation': explanation},
                   'adopted_new_v50': None, 'adopted_new_p1': None,
                   'control_reassessment': False, 'original_report': sr['report'], 'original_map': sr['path']}
            if code == '01810' and model == 'dsh':
                changed_discounts = dict(discounts, r_terminal=D(0))
                no_charge = fixed_p / (1-discounts['r_terminal'])
                row['withdraw_unsupported_terminal_reason_conditional'] = {
                    'v50': fixed_v, 'p1': no_charge, 'five_discounts': changed_discounts,
                    'cash_effect_at_original_discounts': fixed_p-p,
                    'terminal_reason_withdrawal_effect_after_cash': no_charge-fixed_p,
                    'total_delta': no_charge-p,
                    'limit': '其他原输入不变，取消市场隐含要求这项无效计价依据；不等于已证全部独立终局风险为零，不是可发布新价。'}
                assert abs((fixed_p-p)+(no_charge-fixed_p)-(no_charge-p)) < D('1e-30')
            rows.append(row)
    result = {'schema': 'isolated-valuation-comparison/1', 'production_eligible': False,
              'execution_date': '2026-11-15', 'same_input_policy': 'Each stock retains its own original valuation date and frozen pack; no cross-stock date alignment or later financial outcomes.',
              'rounding_policy': 'Unrounded values used in attribution; original map display precision retained separately.',
              'waterfall_limit': 'Sequential arithmetic attribution in listed order; interactions make order matter; this does not prove economic overlap.',
              'screening_summary': screen['summary'], 'supplemental_isolated_review': read('supplemental_screening.json')['scope'],
              'rows': rows, 'chifeng_cross_model_decomposition': gold['cross_model_decomposition'],
              'all_new_adopted_prices_null': True}
    (HERE/'comparison.json').write_text(json.dumps(result, ensure_ascii=False, indent=2, default=serialize)+'\n')
    lines = ['# 新旧估值及折扣数值对照', '',
             '港股单位为港元/股，赤峰为人民币元/股。确定性数值复算冻结未来经营、PE及原五折扣，只纠正已知输入；它不是完成全部缺口后的新估值。取消某项无效折扣理由另列。最终未选定任何可发布新价。', '',
             '|股票/端|原估值日|原V50中值|原P1|确定性数值复算V50|确定性数值复算P1|V50变化|P1变化|',
             '|---|---|---:|---:|---:|---:|---:|---:|']
    for row in rows:
        n = row['known_numeric_replay']
        vals = [row['name']+'/'+row['generator'], row['valuation_date'], f"{row['original_v50_base_unrounded']:.6f}", f"{row['original_p1_base_unrounded']:.6f}", f"{n['v50']:.6f}", f"{n['p1']:.6f}", f"{n['delta_v50']:+.6f}", f"{n['delta_p1']:+.6f}"]
        lines.append('|'+'|'.join(vals)+'|')
    lines += ['', '小米 DSH 在已知现金纠错后，再取消无效的3%市场终局计价理由：V50=19.342899，条件P1=14.847793；现金影响−0.053134、撤销理由影响+0.445434，合计+0.392300港元。该条件数仍不含未决完整资本桥及残余风险的重新标定。', '',
              '## 五项折扣逐步影响', '',
              '以下以原未舍入V50开始，顺序固定为基础→筹码→V5→治理→终局。单项影响存在交互，不可换序后直接相加；这里展示数值乘法，不代表每项都有独立经济依据。', '',
              '|股票/端|原V50|基础扣减|筹码扣减|V5扣减|治理扣减|终局扣减|原P1|',
              '|---|---:|---:|---:|---:|---:|---:|---:|']
    for row in rows:
        vals = [row['name']+'/'+row['generator'], f"{row['original_v50_base_unrounded']:.4f}"]
        vals += [f"{step['p1_reduction']:.4f} ({step['rate']*100:g}%)" for step in row['original_discount_waterfall']]
        vals.append(f"{row['original_p1_base_unrounded']:.4f}")
        lines.append('|'+'|'.join(vals)+'|')
    (HERE/'comparison.md').write_text('\n'.join(lines)+'\n')
    print(json.dumps({'comparison_rows': len(rows), 'arithmetic_waterfalls_verified': len(rows), 'production_eligible': False}))


if __name__ == '__main__':
    main()
