"""Stock-local cash and joint counter checks. Uses only the current seat's worksheet."""
from __future__ import annotations

from datetime import date
from decimal import Decimal as D, DecimalException, ROUND_CEILING, localcontext
import json
import re

if __package__:
    from . import research_t1_selection as selection
else:
    import research_t1_selection as selection

MARKER = b'<!-- stock-t1-cash: v1 -->'
BEGIN = '<!-- stock-cash:start -->'
END = '<!-- stock-cash:end -->'
EPS = D('1e-10')
LABELS = {'up': '上移', 'down': '下移', 'flat': '持平', 'unknown': '未定'}


def require(ok, reason):
    if not ok:
        raise ValueError('T1 cash: ' + reason)


def fields(obj, keys, name, opt=()):
    require(isinstance(obj, dict) and set(keys.split()) <= obj.keys()
            and obj.keys() <= set(keys.split()) | set(opt), name + ' needs ' + keys)


def text(s, label):
    require(isinstance(s, str) and s.strip(), 'missing ' + label)
    return s.strip()


def iso(value):
    try:
        day = date.fromisoformat(value)
    except (TypeError, ValueError):
        raise ValueError('T1 cash: expected YYYY-MM-DD') from None
    require(day.isoformat() == value, 'noncanonical date')
    return day


def number(v):
    return selection._number(v)


def finite(v):
    result = float(v)
    require(abs(result) < float('inf'), 'unrepresentable result')
    return result


def payments(rows, years):
    require(isinstance(rows, list), 'payouts must be a list')
    out = []
    for i, row in enumerate(rows):
        require(isinstance(row, list) and len(row) == 2, f'payouts[{i}] needs [year, amount]')
        t, amount = map(number, row)
        require(0 < t <= years and amount >= 0, f'payouts[{i}] outside horizon or negative')
        out.append((t, amount))
    return out


def ledger(data, day, rows):
    """Match events positionally. Money is entered only once, in holding.payouts."""
    basis = number(data['day_basis'])
    require(basis in (365, D('365.25'), 366), 'day_basis must be 365, 365.25 or 366')
    events = data['events']
    require(isinstance(events, list) and len(events) == len(rows), 'one event per payout')
    last_day = day.replace(year=day.year+1, day=28 if (day.month,day.day) == (2,29) else day.day)
    seen, identities, used = set(), set(), {}
    first, uncertain, total = D(0), D(0), D(0)
    entries = []
    for i, (event, (t, amount)) in enumerate(zip(events, rows)):
        loc = f'events[{i}]'
        fields(event, 'id period payer status ex_date pay_date available basis', loc)
        ident, period, payer = (text(event[k], loc+'.'+k) for k in ('id', 'period', 'payer'))
        text(event['basis'], loc+'.basis')
        require(ident not in seen, loc+' duplicate payment ID')
        seen.add(ident)
        require(event['status'] in ('forecast','announced'), loc+' paid or ineligible payment')
        pay = event['pay_date']
        if isinstance(pay, list):
            require(len(pay) == 2, loc+' expected payment date window')
            lo, hi = map(iso, pay)
        else:
            lo = hi = iso(pay)
        require(day < lo <= hi, loc+' payment must be after valuation')
        require(hi == lo or event['status'] == 'forecast', loc+' contingent dates require a forecast')
        # One calendar day's precision for fractional years; never use it to relax entitlement.
        require((lo-day).days-1 <= t*basis <= (hi-day).days+1, loc+' payment date and payout year disagree')
        if event['ex_date'] is not None:
            require(day < iso(event['ex_date']) <= lo, loc+' already ex-dividend or invalid entitlement')
        else:
            require(event['status'] == 'forecast', loc+' missing ex-date: use conditional forecast if justified')
        key = (payer, period, lo, hi)
        require(key not in identities, loc+' same payer, distribution period/instalment and date twice')
        identities.add(key)
        require(not i or t >= rows[i-1][0], loc+' put payments in chronological order')
        total += amount
        used[payer] = used.get(payer, D(0)) + amount
        # Cumulative distributable capacity includes prior payments. It is not a fresh balance each time.
        funds = number(event['available'])
        require(funds >= used[payer], f"{loc} {payer}: cumulative need {used[payer]} exceeds {funds}")
        if hi <= last_day:
            first += amount
            window = '首年'
        elif lo > last_day:
            window = '以后'
        else:
            uncertain += amount
            window = '跨界'
        entries.append(dict(id=ident, payer=payer, period=period, status=event['status'], ex_date=event['ex_date'],
                            pay_date=str(lo) if lo == hi else f'{lo}至{hi}', window=window,
                            cash=finite(amount), cumulative=finite(used[payer]), available=finite(funds)))
    return dict(payments=entries, total=finite(total), first_year_min=finite(first),
                first_year_max=finite(first+uncertain), first_year_count=sum(e['window']=='首年' for e in entries))


def boundary(years, rate, payouts, support):
    require(years > 0 and rate > -1 and support >= 0, 'invalid horizon, return or support')
    return sum((amount/(1+rate)**t for t, amount in payouts), D(0)) + support/(1+rate)**years


def grid(value, tick, cross):
    step = (value/tick).to_integral_value(rounding=ROUND_CEILING) * tick
    if abs(step-tick-value) <= EPS:
        step -= tick
    if cross and abs(step-value) <= EPS:
        step += tick
    return step


def joint(branches, case, tick, rows, cross, *, trace=None):
    years, rate = number(case['years']), number(case['rate'])
    support = number(case['selection']['support_exit'])
    original = boundary(years, rate, rows, support)
    start = number(case['start'])
    require(grid(original, tick, cross) == start, 'equality convention and starting quote disagree')
    require(isinstance(branches, list), 'branches must be a list')
    results = []
    for i, branch in enumerate(branches):
        loc = f'branches[{i}]'
        fields(branch, 'condition direction paths', loc, ('gap',))
        name = text(branch['condition'], loc+'.condition')
        paths = branch['paths']
        require(isinstance(paths, list), loc+' paths must be a list')
        signs, checks = set(), []
        for j, path in enumerate(paths):
            where = f'{loc}.paths[{j}]'
            fields(path, 'bridge', where, ('years', 'rate', 'payouts', 'support_exit', 'cash_only'))
            text(path['bridge'], where+'.bridge')
            require(set(path).intersection({'years','rate','payouts','support_exit'}), where+' specify the changed inputs')
            y, h = number(path.get('years',years)), number(path.get('rate',rate))
            if 'payouts' in path or y != years:
                require('support_exit' in path, where+' reconcile retained cash and after-payment S')
            flow = payments(path.get('payouts',case['payouts']), y)
            after = number(path.get('support_exit',support))
            require(isinstance(path.get('cash_only',False), bool), where+' cash_only must be boolean')
            if path.get('cash_only'):
                require(y == years and h == rate and 'payouts' in path,
                        where+' pure transfer must keep horizon and return unchanged')
                delta_cash = sum(m for _,m in flow)-sum(m for _,m in rows)
                require(abs(after-support+delta_cash) <= EPS, where+' pure cash transfer counted twice')
            new = boundary(y,h,flow,after)
            delta = new-original
            signs.add('flat' if abs(delta)<=EPS else 'up' if delta>0 else 'down')
            rounded = grid(new, tick, cross)
            if trace is not None:
                # Keep exact cash changes and quotes local to this validation.
                trace.append(dict(branch=i, path=j, condition=name, start=start,
                                  continuous=new, quote=rounded, delta=delta,
                                  support_change=after-support, before=rows, after=flow))
            checks.append(dict(continuous=finite(new), delta=finite(delta),
                               grid_change=finite(rounded-start)))
        direction = next(iter(signs)) if len(signs)==1 else 'unknown'
        if direction == 'unknown':
            text(branch.get('gap'), loc+'.gap')
        require(direction == branch['direction'],
                f"{loc} {name}: expected {direction}, got {branch['direction']}, ΔB={[x['delta'] for x in checks]}")
        results.append(dict(condition=name, direction=direction, paths=checks))
    return finite(original), results


def check(case, as_of, tick, *, trace=None):
    try:
        with localcontext() as ctx:
            ctx.prec = 36
            require(isinstance(case,dict), 'holding must be an object')
            data = case.get('cash_review')
            fields(data, 'basis day_basis events branches equality', 'holding.cash_review')
            text(data['basis'], 'basis')
            require(data['equality'] in ('at','cross'), 'equality must be at or cross')
            rows = payments(case['payouts'], number(case['years']))
            result = ledger(data, iso(as_of), rows)
            for i, event in enumerate(data['events']):
                payment = event['pay_date']
                latest = payment[-1] if isinstance(payment, list) else payment
                require((iso(latest) - iso(as_of)).days <= number(case['years'])*number(data['day_basis'])+1,
                        f'events[{i}] payment window extends past holding period: split paths or document gap')
            result['continuous'], result['branches'] = joint(data['branches'],case,tick,rows,data['equality']=='cross',trace=trace)
            return result
    except (DecimalException, OverflowError, KeyError, TypeError) as exc:
        raise ValueError('T1 cash: invalid path or arithmetic') from exc


def render(result):
    """A deterministic visible view, not another price map."""
    def visible(s):
        return ' '.join(s.split()).replace('|','／').replace('<','＜').replace('>','＞')
    lines = [BEGIN, '持有路径分配核对（报价币种每股）', '',
             '付款主体 / 所属期 | 性质 | 除息日 | 支付日 | 窗口 | 金额 | 累计所需 / 可派',
             '---|---|---|---|---|---:|---:']
    if not result['payments']:
        del lines[2:]
    for e in result['payments']:
        status = '预测' if e['status']=='forecast' else '已公告'
        lines.append(f"{visible(e['payer'])} / {visible(e['period'])} | {status} | {e['ex_date'] or '待定'} | {e['pay_date']} | "
                     f"{e['window']} | {e['cash']:.8g} | {e['cumulative']:.8g} / {e['available']:.8g}")
    lines.append(f"\n持有期内首年确定落入 {result['first_year_count']} 笔，"
                 f"金额范围 {result['first_year_min']:.8g} 至 {result['first_year_max']:.8g}，"
                 f"全期合计 {result['total']:.8g}。")
    for b in result['branches']:
        changes = '、'.join(f"ΔB {p['delta']:+.9g}（报价格变化 {p['grid_change']:+.9g}）" for p in b['paths'])
        lines.append(f"\n- {visible(b['condition'])}，连续边界{LABELS[b['direction']]}。{changes}")
    return '\n'.join(lines+[END])


def verify_view(report, result):
    if result is None:
        require(BEGIN not in report and END not in report, 'unexpected cash table without T1')
        return
    # The assembler also calls this on the isolated price section, without a heading.
    price = re.search(r'(?ms)^## 7\.[^\n]*\n(.*?)(?=^## 8\.|\Z)', report)
    section = price[1] if price else report
    require(report.count(BEGIN)==report.count(END)==1 and
            render(result) in section.partition(chr(96)*3+'stock-review-v1')[0],
            'missing or stale cash table: regenerate with research_t1_cash.py --table')


def preview(data, currency, as_of):
    selection.preview(data, currency, direction=True)
    if 'sections' in data:
        block, = re.findall(r'^\x60{3}stock-review-v1[ \t]*\n(.*?)^\x60{3}[ \t]*$', data['sections'][7], re.M|re.S)
        data = json.loads(block, parse_float=D)
    case = data.get('holding', data)
    if case is None:
        return None
    return check(case,as_of,D('.001' if currency=='HKD' else '.01'))


def instructions():
    return (
        '本批 stock-t1-cash/v1。仅有数字T1时在holding中加cash_review={basis,day_basis,events,branches,equality}。'
        'basis解释本端续持权利、税汇、股本、留存与其他场景差异或零分配理由。day_basis为365、365.25或366。'
        'equality=at（恰等取该格）或cross（恰等取下一格）。events与payouts按时序逐笔对应，零笔写[]。'
        '每笔{id,period,payer,status,ex_date,pay_date,available,basis}，唯一id、所属期含期次、实际付款主体，'
        'status=forecast或announced，日期YYYY-MM-DD，预测可给pay_date=[最早日,最晚日]及ex_date=null。'
        '仅列继续持有新增有权的现金，历史款只能作依据。available是该付款日累计可派每股数（含此前已用），'
        '逐笔basis注明来源、权属和付款主体资金上划、必要支出后的保守支持，不能直接用合并余额。'
        'branches逐一列counter及正文中的联动反证，无联动写[]。每项{condition,direction,paths}，'
        'direction=up/down/flat/unknown指连续边界。paths为该条件下完整可行组合数组，各对象填bridge解释联动，'
        '另只填变化的years、rate、payouts（替换整个数组）、support_exit。分配或期限变更须重算并填support_exit。'
        '纯现金等额挪移另填cash_only=true。范围方向不同或确缺输入时写unknown并加gap说明，缺输入时paths=[]。'
        '有完整输入不可称未知。各端独立定参，正文仍需论证。折扣对照仅诊断，不调整报价。\n'
    )


if __name__ == '__main__':
    import argparse
    from pathlib import Path
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file',type=Path)
    parser.add_argument('--currency',required=True,choices=['CNY','HKD'])
    parser.add_argument('--as-of',required=True)
    parser.add_argument('--table',action='store_true')
    args = parser.parse_args()
    try:
        result = preview(json.loads(args.file.read_text(),parse_float=D),args.currency,args.as_of)
        if args.table:
            if result is not None:
                print(render(result))
        else:
            print(json.dumps(result,ensure_ascii=False,allow_nan=False))
    except (KeyError, TypeError, ValueError, DecimalException) as exc:
        parser.error(str(exc))
