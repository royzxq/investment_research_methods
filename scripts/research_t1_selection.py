"""Check one researcher's holding boundary. Also runs in a single-stock workspace."""
from decimal import Decimal, DecimalException, ROUND_CEILING, localcontext
import json
import re

MARKER = b'<!-- stock-t1-selection: v1 -->'
VERSION = 'v1'
DIRECTION_MARKER = b'<!-- stock-t1-direction: v1 -->'


def _require(condition, message):
    if not condition:
        raise ValueError('T1 selection: ' + message)


def _number(value):
    _require(isinstance(value, (int, float, Decimal)) and not isinstance(value, bool), 'need a number')
    n = Decimal(str(value))
    _require(n.is_finite(), 'nonfinite input')
    return n


def direction_probe(support, cash, factor, tick):
    """Change only S. A probe is neither a forecast nor an extra price-map quote."""
    def point(s):
        pv = cash + s / factor
        # The grid minimum is shown for comparison. An exact boundary may
        # also use the following grid point under the existing equality rule.
        grid = (pv / tick).to_integral_value(rounding=ROUND_CEILING) * tick
        return dict(support_exit=float(s), continuous=float(pv), first_grid=float(grid))
    return dict(base=point(support), lower=point(max(Decimal(0), support - 1)) if support else None,
                higher=point(support + 1), per_unit=float(1 / factor))


# Only local, explicit causal statements are machine-checkable. Do not infer
# an exit direction from a profit, an old price, or a word elsewhere in the report.
_RISE = r'上移|上升|上调|升高|提高|增加|变高|抬升|调高'
_FALL = r'下移|下降|下调|降低|减少|变低|走低|调低'
_SUPPORT = r'(?<![A-Za-z])S(?![A-Za-z])|(?:可支持的?|支持的?)?(?:期末除息价值|除息末值|支持末值|期末价值)'
_MOVE = r'(?:随之|相应|应当|应|将|会|须|也|可|则|要|需|必须){0,4}'
_EXIT = re.compile(r'(?:' + _SUPPORT + r')' + _MOVE + r'(' + _RISE + '|' + _FALL + ')')
_PRICE = re.compile(r'(?:T1|复评起点|复评价|复评点)' + _MOVE + r'(' + _RISE + '|' + _FALL + ')')
# A disjunction assigning one unconditional T1 sign to an alternate operating
# path and a distribution recalculation requires the author to separate them.
_ALTERNATIVES = re.compile(
    r'(?:' + _SUPPORT + r')(?:要|需|应|须)?(?:按|改用|采用|取|使用)?'
    r'(更低|更高|' + _FALL + '|' + _RISE + r')[^，,]*?或[^，,]*(?:分配|派息|分红|股息)[^，,]*[，,](?:则|故|因此)?$')


def counter_conflict(counter):
    """Flag narrow contradictions only. Other language still needs purpose review."""
    for sentence in re.split(r'[。；;！？!?\n]', counter):
        text = re.sub(r'\s+', '', sentence)
        for price in _PRICE.finditer(text):
            before, after = text[:price.start()], text[price.end():]
            if (re.match(r'或|还是|与否|取决于|并不|不成立|是错误|有误|并非|未必|不一定|不合理|要看|空间|风险|的说法', after)
                    or re.search(r'并非|不是|不能|不会|未必|不可|不应|不代表|不意味着|错误|禁止|不等于|不支持', before)):
                continue
            price_up = bool(re.fullmatch(_RISE, price[1]))
            alternatives = _ALTERNATIVES.search(before)
            if alternatives and not re.search(r'同时|共同|联动|抵消|净影响|综合|未定|不确定', text):
                first_up = bool(re.fullmatch(_RISE + r'|更高', alternatives[1]))
                if first_up != price_up:
                    return ('separate alternative paths', sentence)
            # The link between the two moves must contain no other condition.
            # In particular, never carry a sign across clauses or scenarios.
            matches = list(_EXIT.finditer(before))
            if not matches:
                continue
            exit_move = matches[-1]
            if not re.fullmatch(r'(?:时|后|了)?[，,]?(?:则|故|所以|因此|导致|意味着|使|但|反而|而)?',
                                before[exit_move.end():]):
                continue
            if re.search(r'同时|联动|共同变|一并|(?:分配|派息|股息|分红|期限|税费|汇率|回报|利率|折现率|[hH])'
                         r'(?:率|要求|金额|时点)?(?:也|发生)?(?:变|改|调整|增加|减少|上|下|升|降|提|延|缩|调|由|从)', text):
                continue
            up = bool(re.fullmatch(_RISE, exit_move[1]))
            if up != price_up:
                return ('opposite directions', sentence)
    return None


def verify_direction(counter, probe):
    problem = counter_conflict(counter)
    if problem:
        kind, excerpt = problem
        raise ValueError(f'T1 selection: counter direction ({kind}): {excerpt[:240]}。'
                         f'仅 S 下降时 T1 不能上移，仅 S 上升时 T1 不能下移。连续边界每单位同向变化 {probe["per_unit"]:.9f}，取整可持平。'
                         '分开写经营反证和分配等联动，列出各自的重算依据。')


def direction_instructions():
    return (
        '本批执行 stock-t1-direction/v1。沿用原字段。在正文及 holding.selection.counter 中逐个条件说明反证。'
        '单独改变支持的除息末值 S，固定期限、回报、分配、税费与汇率，连续边界同向变动 ΔS/(1+h)^H，'
        '同一取整规则下 T1 可以持平，不能反向。说明反证怎样改变 S，不能从利润变化直接断定 T1。'
        '自检给出的每股一单位扰动仅验证方向。经营变差与另行派息等或然分支应拆开写，不能共用未经核实的方向。'
        '多项联动时列变前变后参数及现金路径，分配同时扣减余值，重算净影响，不能确定时说明缺口。'
        '反证不改本轮报价，不在价格地图增加档位。\n'
    )


def check(case, tick, *, cash=None, factor=None, direction=False):
    """Use the same discounted payments and growth factor as the delivery check.

    The support limit is an independently justified operating scenario. It
    need not equal the central exit, a V50 price, or another seat's limit.
    """
    with localcontext() as ctx:
        ctx.prec = 36
        tick = _number(tick)
        start = _number(case['start'])
        _require(tick > 0 and start > 0 and start % tick == 0, 'invalid quote precision')
        if cash is None and factor is None:  # Standalone preview of the local draft.
            years = _number(case['years'])
            annual = 1 + _number(case['rate'])
            _require(years > 0 and annual > 0, 'invalid horizon or rate')
            factor, cash = annual ** years, Decimal(0)
            for t, amount in case['payouts']:
                t, amount = _number(t), _number(amount)
                _require(0 < t <= years and amount >= 0, 'invalid distribution')
                cash += amount / annual ** t
        selection = case.get('selection')
        names = {'support_exit', 'support_basis', 'cash_bridge', 'counter',
                 'lower_required_exit', 'upper_required_exit'}
        _require(isinstance(selection, dict) and set(selection) == names,
                 'holding.selection needs ' + ', '.join(sorted(names)))
        for key in ('support_basis', 'cash_bridge', 'counter'):
            _require(isinstance(selection[key], str) and selection[key].strip(), 'missing ' + key)
        support = _number(selection['support_exit'])
        _require(support >= 0, 'negative supported ordinary equity')
        lower = _number(case['lower']['price'])
        _require(0 < lower < start, 'lower must be below T1')

        def needed(price):
            return (price - cash) * factor

        required = needed(start)
        previous = needed(start - tick)
        low = needed(lower)
        high = case['upper']['price']
        high = None if high is None else needed(_number(high))
        for name, value in [('required_exit', required), ('lower_required_exit', low),
                            ('upper_required_exit', high)]:
            reported = case[name] if name == 'required_exit' else selection[name]
            if value is None:
                _require(reported is None, 'missing upper price requires null upper_required_exit')
            else:
                _require(abs(_number(reported) - value) <= tick/2,
                         f'{name} differs under the same cash flows, expected {value:.9f}')
        # The half-unit tolerance for printed intermediate values does not
        # allow crossing the boundary too early or too late by a quote unit.
        eps = Decimal('1e-10') * min(Decimal(1), factor)
        _require(support + eps >= low, f'lower price already needs {low:.9f} above support {support:.9f}')
        _require(previous <= support + eps,
                 f'preceding quote already needs {previous:.9f} above support {support:.9f}, earlier review required')
        _require(required + eps >= support,
                 f'T1 needs {required:.9f} below supported {support:.9f}, justify an earlier operating limit or reassess')
        result = dict(lower_required_exit=low, previous_required_exit=previous, required_exit=required,
                      upper_required_exit=high, support_exit=support, supported_pv=cash+support/factor)
        checked = {k: float(_number(float(v))) if v is not None else None for k, v in result.items()}
        if direction:
            probe = direction_probe(support, cash, factor, tick)
            verify_direction(selection['counter'], probe)
            checked['direction'] = probe
        return checked


def instructions():
    return (
        '本批执行 stock-t1-selection/v1。由经营证据选点，不从现价、买入价、估值档位或已选T1反凑。'
        '先独立选择有日期证据的经营界限，说明为何再好一点就需新证据，固定其他输入。'
        '分别算独立预计除息末值exit和该界限支持的除息末值S，两者可以相同。'
        '用同一H、h、税费、汇率及可支付分配，记N(p)=p×(1+h)^H−ΣD_t×(1+h)^(H−t)。'
        '从经营界限正推连续价格(S+ΣD_t×(1+h)^(H−t))/(1+h)^H，向上取至报告精度，勿用四舍五入推迟或提前。'
        '人民币q=0.01，港元q=0.001。验证N(T1−q)≤S≤N(T1)，恰等可在该格或越过的首格启动并说明。'
        '若更低价已缺支持，前移并重算。S需用未舍入数字，不能仅用报价倒算。缺依据先试有据替代，仍不足明确不报并解释。'
        '在stock-review-v1的holding内另加唯一selection对象，恰含以下六键。'
        'support_exit为数值S，support_basis为从有日期证据经经营量到S的可复算推导、与exit差异。'
        'cash_bridge写利润→现金→再投资、分配及留存如何计入末值，未公告不能单独支持零分配。'
        'counter为反证和界限变化条件。lower_required_exit、upper_required_exit为按lower.price与upper.price计算的数值N，'
        '仅缺上沿时后者为null。holding为null不加selection。'
        '价格节可见正文单列较低价、T1、V50上沿三处的所需末值和同一项经营变量的反解数值、单位及推导；'
        '非线性可用有据区间夹逼。再列紧邻前一格检验、现金覆盖、为何到这里须重审、下一证据。'
        '不能拿三套估值情景代替固定其他条件反解，不得只在JSON中解释。相邻格只核精度，不代表盈利预测精确到分。\n'
    )


def preview(data, currency, *, direction=False):
    """Convenience preview. Final delivery also binds the quote and high to the actual price map."""
    if 'sections' in data:
        blocks = re.findall(r'^\x60{3}stock-review-v1[ \t]*\n(.*?)^\x60{3}[ \t]*$',
                            data['sections'][7], flags=re.M | re.S)
        _require(len(blocks) == 1, 'expected one stock-review-v1 worksheet in sections[7]')
        case = json.loads(blocks[0], parse_float=Decimal)['holding']
        condition = re.sub(r'\s+', '', data['quote']['t1']['price_condition'])
        _require((case is None) == (condition in ('当前不适用', '本轮不提供T1报价')), 'quote/holding mismatch')
        match = re.fullmatch(r'股价≥([0-9.]+)(?:港元|元|HKD|CNY)/股', condition)
        if match:
            _require(Decimal(match[1]) == _number(case['start']), 'quote/start mismatch')
    else:
        case = data.get('holding', data)
    if case is None:
        return {'status': 'no_quote'}
    return check(case, Decimal('.001' if currency == 'HKD' else '.01'), direction=direction)


if __name__ == '__main__':
    from argparse import ArgumentParser
    from pathlib import Path

    parser = ArgumentParser(description='Check a holding object, stock-review-v1 worksheet or full Grok draft')
    parser.add_argument('file', type=Path)
    parser.add_argument('--currency', required=True, choices=['CNY', 'HKD'])
    parser.add_argument('--t1-direction', action='store_true', help='check counter direction at fixed cash flows')
    args = parser.parse_args()
    try:
        print(json.dumps(preview(json.loads(args.file.read_text(), parse_float=Decimal), args.currency, direction=args.t1_direction),
                         allow_nan=False))
    except (ValueError, KeyError, IndexError, TypeError, AttributeError, DecimalException) as exc:
        parser.error(str(exc))
