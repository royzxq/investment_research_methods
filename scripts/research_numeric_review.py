"""Check explicit numeric equivalences, never the economic choice of a discount.

The only inputs are the author's report and audited figures. No inference of a
historical dividend base from the current share count or of a missing FX rate.
"""
from decimal import Decimal, localcontext
import re


NUM = r'(?<![0-9.])(?<![0-9],)[-+−]?(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?:\.[0-9]+)?'
SCALE = {'': 1, '万': 10**4, '百万': 10**6, '千万': 10**7, '亿': 10**8, '万亿': 10**12}
MULTIPLE = r'(?:万亿|千万|百万|亿|万)?'
UNIT = MULTIPLE + r'(?:港元|美元|元)'
AMOUNT = re.compile(rf'({NUM})\s*({UNIT})')
CONVERSION = re.compile(
    rf'({NUM})\s*({UNIT})\s*(?:[，,（(]\s*)?(?:即|折合|等于|相当于|=|≈|也就是)\s*'
    rf'(?:约为?|大约)?\s*({NUM})\s*({UNIT})')
MIXED = re.compile(rf'{NUM}\s*(?:港元|美元|元)(?:万亿|千万|百万|亿|万)(?:港元|美元|元)')
# A complete, single-sentence list. Do not sum amounts from adjacent
# paragraphs, different scenarios, competing currencies or individual taxes.
DIVIDEND = re.compile(r'分红|派息|股利|股息|权益分派|现金分派')
TOTAL = re.compile(rf'(?:合计|总计|共计|总额)(?:金额)?(?:为|达|[:：])?(?:约为?|共)?(每股)?({NUM})({UNIT})(/股)?')
SHARES = re.compile(rf'(?:/股)?(?:[×*]|乘以?)([0-9][0-9,]*(?:\.[0-9]+)?)({MULTIPLE})股')
BASE = r'(?:未舍入的?)?(?:基准(?:每股)?(?:价值|V50)|V50(?:基准|中值|\.base)?)'
PRODUCT = re.compile(
    rf'(?:({NUM})%[×*乘]以?{BASE}|{BASE}[×*乘]以?({NUM})%)'
    rf'(?:=|≈|为|等于|约|对应|得到)(?:约为?)?(?:每股)?({NUM})({UNIT})')
# A label in an unambiguous assertion, not any percentage in the paragraph.
LABEL = re.compile(rf'(?<![A-Za-z_])(d_base|r_chip|r_gov|r_v5|r_terminal|基础折扣|综合折扣)'
                   rf'(?:本次|本轮)?(?:取值为|取|采用|为|=|：|:)\s*({NUM})%(?![至到~～—–-])')
SCOPED = re.compile(rf'({NUM})%(?:的)?(?:基础)?折扣(?:落在|位于|乘|对应|约每股|取自)')
ALTERNATIVE = re.compile(r'假设|例如|举例|示例|若|如果|假如|反例|原先|曾经|上期|上次|上轮|前次|历史|原为|改为|敏感|反事实|压力测试|并非|不是|不取|不可|不能|而非|误写|误报|区间为')
PUNCT = re.compile(r'[。！？；;\n]')


def _dec(text):
    return Decimal(text.replace(',', '').replace('−', '-'))


def _unit(unit):
    for currency in ('港元', '美元', '元'):
        if unit.endswith(currency):
            return currency, SCALE[unit[:-len(currency)]]
    raise ValueError('unknown amount unit')


def _half(value):
    return Decimal(1).scaleb(value.as_tuple().exponent) / 2


def _mismatch(expected, shown):
    # A quote may be rounded to the last decimal printed, in its own unit.
    return abs(expected - shown) > _half(shown)


def _dividend(line, fail):
    total = TOTAL.search(line)
    if not total or not DIVIDEND.search(line) or re.search(r'预测|预计|情景|税后|净额|扣税|折算|汇率|可能', line):
        return
    body = line[:total.start()]
    # Only a common basis may be added. Multiple totals require separate lines.
    if TOTAL.search(line, total.end()) or re.search(r'(?:即|折合|相当于|等于|≈)', body):
        return
    items = list(AMOUNT.finditer(body))
    if len(items) < 2 or any(_unit(i[2])[0] != _unit(total[3])[0] for i in items):
        return
    if not re.search(r'已付|已派|已实施|历史|支付日|已发放|实施公告|派发日', body):
        return
    # Do not count unrelated operating numbers or two ends of a range.
    if re.search(r'收入|利润|股价|余额|成本|上限|下限|市值|[元][至到~～—–-]', body):
        return
    per_share = bool(total[1] or total[4] or body.endswith('每股'))
    scale = _unit(total[3])[1]
    parts, bases = [], []
    consumed = 0
    for item in items:
        if item.start() < consumed:
            continue
        shares = SHARES.match(body, item.end())
        basis = _dec(shares[1]) * SCALE[shares[2]] if shares else None
        amount = _dec(item[1]) * _unit(item[2])[1]
        if shares and body[shares.end():shares.end()+1] in ('=', '≈'):
            subtotal = AMOUNT.match(body, shares.end()+1)
            if subtotal:
                # Subtotals validate the same flow, never add them twice.
                expected = amount * basis / _unit(subtotal[2])[1]
                if _mismatch(expected, _dec(subtotal[1])):
                    fail(f'当期分红按参与股数为 {expected:f}{subtotal[2]}，核对 {subtotal[0]}')
                consumed = subtotal.end()
        bases.append(basis)
        parts.append(amount)
    if any(b is not None for b in bases):
        if per_share or any(b is None or b <= 0 or b != b.to_integral_value() for b in bases):
            fail('分红合计须逐笔给出正整数参与股数，并用同币种总额相加')
            return
        parts = [p * b for p, b in zip(parts, bases)]
    elif not per_share and (re.search(r'每股|/股', body) or
                            (scale > 1 and all(_unit(i[2])[1] == 1 for i in items)
                             and body.count('支付日') >= 2)):
        fail(f'历史分红“{total[0]}”缺同口径逐笔依据。列各期每股额×当期参与股数或各期公告总额，'
             '不能用最新股本代替。只核每股时明示合计每股')
        return
    elif per_share and any(_unit(i[2])[1] != 1 for i in items):
        fail('历史分红总额不能直接与每股合计相加')
        return
    expected = sum(parts) / scale
    if _mismatch(expected, _dec(total[2])):
        fail(f'历史分红逐笔加总为 {expected:f}{total[3]}，核对 {total[0]}')


def _bindings(audit, sheet):
    """Attach an unlabelled rate only to a unique owner, not to a whole report."""
    for key, row in (sheet or {}).get('residual', {}).items():
        yield 'residual.' + key + '.sizing', key, row['sizing']
    review = (audit.get('valuation_review') or {}).get('neutral_review') or {}
    for row in review.get('risk_pricing', []):
        owners = [k for k, d in audit['discounts'].items() if row['risk_id'] in d['risk_ids']]
        if len(owners) == 1:
            yield 'risk_pricing.' + row['risk_id'], owners[0], row['residual_reason']


def check(report, audit, values, sheet=None):
    """Scan visible text and the two structured explanations, accumulating conflicts."""
    errors = []
    with localcontext() as ctx:
        ctx.prec = 50
        discounts = audit['discounts']
        rates = {k: Decimal(str(x['value'])) * 100 for k, x in discounts.items()
                 if x['value'] is not None}
        if discounts and len(discounts) == len(rates):
            keep = Decimal(1)
            for x in audit['discounts'].values():
                keep *= 1 - Decimal(str(x['value']))
            rates['综合折扣'] = (1 - keep) * 100
        if 'd_base' in rates:
            rates['基础折扣'] = rates['d_base']
        base = (values or {}).get('base')
        # Keep line numbers intact; generated audit JSON and code examples
        # are not independent prose. Check the structured fields separately.
        visible = re.sub(r'(?ms)^ *(\x60{3}|~~~).*?^ *\1[ \t]*$',
                         lambda m: '\n' * m[0].count('\n'), report)
        sources = [(f'L{i}', None, text) for i, text in enumerate(visible.splitlines(), 1)]
        sources.extend(_bindings(audit, sheet))
        for location, owner, text in sources:
            def fail(message):
                errors.append(f'{location} {message}')
            for sentence in PUNCT.split(text):
                line = re.sub(r'\s+', '', sentence).replace('％', '%').replace('／', '/')
                if not line or not re.search('[0-9]', line):
                    continue
                if MIXED.search(line):
                    fail('金额单位重复或混写，按同一币种核对元、万元和亿元')
                for m in CONVERSION.finditer(line):
                    # "股数×单价=总额", "A+B≈合计" and "金额即每股"
                    # change the quantity being measured. Do not compare the
                    # last operand alone or guess the missing denominator.
                    before = re.split(r'[，,；。|=：]', line[:m.start()])[-1]
                    if (re.search(r'[×*/÷+−]|(?<!^)-|乘以?|除以?|每股|每份', before)
                            or re.match(r'/(?:股|份|手|吨|户|人|件|年|月)', line[m.end():])):
                        continue
                    left, a = _unit(m[2])
                    right, b = _unit(m[4])
                    if left == right and a != b and _mismatch(_dec(m[1])*a/b, _dec(m[3])):
                        fail(f'金额换算 {m[1]}{m[2]} 对应 {_dec(m[1])*a/b:f}{m[4]}，核对 {m[3]}{m[4]}')
                _dividend(line, fail)
                if '%' not in line:
                    continue
                for m in PRODUCT.finditer(line):
                    if base is None or ALTERNATIVE.search(line[:m.start()]):
                        continue
                    currency, scale = _unit(m[4])
                    if (currency == '美元' or
                            (currency == '港元' and audit['identity']['currency'] != 'HKD')):
                        continue
                    expected = Decimal(str(base)) * _dec(m[1] or m[2]) / (100 * scale)
                    if _mismatch(expected, _dec(m[3])):
                        fail(f'百分比乘基准价值应为 {expected:f}{m[4]}，核对 {m[0]}')
                assertions = [(m[1], m[2]) for m in LABEL.finditer(line)
                              if not ALTERNATIVE.search(line[:m.start()])]
                if owner:
                    assertions.extend((owner, m[1]) for m in SCOPED.finditer(line)
                                      if not ALTERNATIVE.search(line[:m.start()]))
                for key, raw in assertions:
                    if key in rates and _mismatch(rates[key], _dec(raw)):
                        fail(f'{key} 声明 {raw}% 与审计 {rates[key]:f}% 不一致')
    if errors:
        raise ValueError('numeric_review: ' + ' | '.join(dict.fromkeys(errors)))
    return {'status': 'passed', 'scope': 'explicit rates, conversions and dividend sums only'}


def instructions():
    return ('按共享§6.1核对正文、residual.sizing和risk_pricing里的同一折扣与金额，'
            '分清折扣、小数、百分比、百分点以及情景。元与亿元换算要同币种。'
            '历史分红要汇总时，同一句分期写各期公告总额，或逐笔列每股额×当期实际参与股数后合计，'
            '同币种同税口径，列出处。仅每股合计时写明每股。缺依据留缺口，不用当前股本补算。'
            '折扣超出测算范围仍仅诊断，不据此改价。R14按实际约束归属，不用否定句代替证据。\n')
