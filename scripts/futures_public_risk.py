"""Public limits of real listed contracts in the last completed trading week."""
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation
import hashlib
import json
from pathlib import Path
import re
from zoneinfo import ZoneInfo

SCHEMA = 'futures-public-risk/v2'
FIELDS = {
    'trade_cal': 'exchange,cal_date,is_open',
    'ft_limit': 'ts_code,trade_date,exchange,up_limit,down_limit,m_ratio',
    'fut_daily': 'ts_code,trade_date,pre_settle,settle,high,low,oi',
    'fut_settle': 'ts_code,trade_date,exchange,settle,long_margin_rate,short_margin_rate,b_hedging_margin_rate,s_hedging_margin_rate',
    'fut_trade_param': 'ts_code,trade_date,exchange,tick_size,pre_settle_price,price_limit,position_limit,trade_limit',
    'fut_trade_param_dce': 'ts_code,trade_date,exchange,trade_type,type,spec_buy_rate,hedge_buy_rate,rise_limit_rate,rise_limit,fall_limit,client_buy_posi_quota',
}
EXCHANGES = {'ZCE': 'CZCE', 'SHF': 'SHFE', 'DCE': 'DCE'}
MARGIN_FIELDS = ('long_margin_rate', 'short_margin_rate', 'b_hedging_margin_rate', 's_hedging_margin_rate')
ROOT = Path(__file__).resolve().parents[1]
CHECK_FILE = 'public-risk-exchange-checks.json'


def number(value):
    try:
        n = Decimal(str(value))
    except (InvalidOperation, ValueError):
        return None
    return n if n.is_finite() and n >= 0 else None


def lots(value):
    n = number(value)
    return int(n) if n is not None and n == n.to_integral_value() else None


def rate(value, scale=1):
    n = number(value)
    if n is not None and 0 < n * scale <= 100:
        return float(n * scale)
    return None


def window(cutoff, exchange, query):
    day = datetime.strptime(cutoff, '%Y%m%d').date()
    friday = day - timedelta(days=(day.weekday() - 4) % 7)
    first = friday - timedelta(days=39)
    rows = query('trade_cal', dict(exchange=exchange, start_date=first.strftime('%Y%m%d'),
                                   end_date=friday.strftime('%Y%m%d')), FIELDS['trade_cal'])
    expected = {(first+timedelta(days=i)).strftime('%Y%m%d') for i in range(40)}
    if (len(rows) != len(expected) or {r['cal_date'] for r in rows} != expected or
            any(r['exchange'] != exchange or str(r['is_open']) not in ('0', '1') for r in rows)):
        raise ValueError('交易所日历不完整')
    opens = sorted(r['cal_date'] for r in rows if str(r['is_open']) == '1')
    for _ in range(5):
        monday = (friday-timedelta(days=4)).strftime('%Y%m%d')
        days = [d for d in opens if monday <= d <= friday.strftime('%Y%m%d')]
        before = [d for d in opens if d < monday]
        if before and days:
            cal = dict(friday=friday.isoformat(), prior=before[-1], sessions=days)
            if exchange == 'DCE':
                cal['month_sessions'] = [d for d in opens if days[0][:6] <= d[:6] and d <= days[-1]]
                # A holiday fallback week may begin before the 40-day sample
                # contains its month start. Do not use a truncated ordinal.
                if first.strftime('%Y%m%d') > days[0][:6] + '01':
                    cal['month_sessions'] = []
            return cal
        friday -= timedelta(days=7)
    raise ValueError('缺完整交易周或前一交易日')


def dated(rows, code, exchange, valid_days):
    out = {}
    for row in rows:
        day = row['trade_date']
        if row['ts_code'] != code or row.get('exchange', exchange) != exchange or day not in valid_days:
            raise ValueError('响应合约、交易所或日期不匹配')
        if day in out:
            raise ValueError('单日参数重复')
        out[day] = row
    return out


def check_meal_calendar(cal, sessions, last, *, legacy=False):
    """Cross-check a DCE window against the independently frozen full exchange calendar."""
    days = cal['sessions']
    if not days or last not in sessions or days[0] not in sessions:
        raise ValueError('dce_session_calendar_mismatch')
    first = sessions.index(days[0])
    if first == 0 or cal['prior'] != sessions[first-1] or days != sessions[first:sessions.index(last)+1]:
        raise ValueError('dce_session_calendar_mismatch')
    month_days = [d for d in sessions if days[0][:6] <= d[:6] and d <= last]
    if not legacy and cal.get('month_sessions') != month_days:
        raise ValueError('dce_month_calendar_mismatch')
    return month_days


def meal_limit(code, day, previous_oi, sessions, *, closing=False):
    """DCE arts. 28–29. Only a cross-check, never a substitute for an observed quota."""
    if not re.fullmatch(r'M[0-9]{2}(?:0[1-9]|1[0-2])\.DCE', code) or code[1:5] < '2603':
        return None
    delivery = datetime.strptime('20' + code[1:5], '%Y%m')
    today = datetime.strptime(day, '%Y%m%d')
    distance = (delivery.year - today.year)*12 + delivery.month - today.month
    if distance <= 0:  # delivery-month limits differ by client category
        return None
    if distance == 1:
        if not sessions or day not in sessions or sessions != sorted(set(sessions)):
            return None
        ordinal = sum(d[:6] == day[:6] and d <= day for d in sessions)
        if closing and ordinal >= 14:  # no extrapolation through a change of tier
            return None
        if ordinal >= 15:
            return 7500
    oi = lots(previous_oi)
    return None if oi is None else max(20000, oi // 20)


def _meal_parameters(code, day, prior, tables, sessions, low, high, minimum_pct, margins):
    """Check both provider date conventions against the same independent session evidence."""
    bars = tables.get('fut_daily', {})
    yesterday, today = bars.get(prior, {}), bars.get(day, {})
    pre = number(today.get('pre_settle'))
    prior_oi = lots(yesterday.get('oi'))
    expected = meal_limit(code, day, prior_oi, sessions)
    result = dict(position_source_dates=[], position_oi_date=prior, prior_oi=prior_oi,
                  rule_check_lots=expected, position_basis='unverified', closing_table_verified=False)
    if not pre or pre != number(yesterday.get('settle')) or not low or not high or not minimum_pct:
        return result, None, None, '豆粕前结算、板价或盘前保证金未核'
    if expected is None or prior_oi is None:
        return result, None, None, '豆粕限仓复算缺持仓量、完整交易日历或适用客户档位'

    def matches(label, base, quota, pct):
        row = tables.get('fut_trade_param_dce', {}).get(label, {})
        band = number(row.get('rise_limit_rate'))
        if (row.get('trade_type') != '期货' or row.get('type') != '分开限仓'
                or row.get('ts_code') != code or row.get('trade_date') != label or row.get('exchange') != 'DCE'
                or not band or band >= 1 or not base or quota is None or not pct
                or rate(row.get('spec_buy_rate'), 100) != pct
                or lots(row.get('client_buy_posi_quota')) != quota):
            return False
        # Soymeal uses a one-yuan tick. Verify the absolute prices as well
        # as the band, since consecutive settlements can be identical.
        width = int(base * band)
        return (width > 0 and number(row.get('rise_limit')) == base + width
                and number(row.get('fall_limit')) == base - width)

    matched = []
    for label in (prior, day):
        row = tables.get('fut_trade_param_dce', {}).get(label, {})
        if (matches(label, pre, expected, minimum_pct)
                and number(row['rise_limit']) == high and number(row['fall_limit']) == low):
            matched.append(label)
    if not matched:
        return result, None, None, '豆粕两日参数均未通过当日板价、保证金及限仓复算'
    result.update(position_source_dates=matched,
                  position_basis=('both_confirmed' if len(matched) == 2 else
                                  'session_date' if day in matched else 'prior_settlement'))
    # A row used for today's session is never reused for a closing quota.
    closing = None
    if day not in matched:
        current = tables.get('fut_trade_param_dce', {}).get(day, {})
        closing_quota = meal_limit(code, day, today.get('oi'), sessions, closing=True)
        if (matches(day, number(today.get('settle')), closing_quota, margins['long_margin_rate'])
                and margins['b_hedging_margin_rate'] is not None
                and rate(current.get('hedge_buy_rate'), 100) == margins['b_hedging_margin_rate']):
            closing = lots(current['client_buy_posi_quota'])
            result['closing_table_verified'] = True
    return result, lots(tables['fut_trade_param_dce'][matched[-1]]['client_buy_posi_quota']), closing, None


def summarize(code, exchange, day, prior, tables, *, sessions=None):
    def item(key, d=day):
        return tables.get(key, {}).get(d, {})
    errors = []
    board, bar, settle = item('ft_limit'), item('fut_daily'), item('fut_settle')
    low, high = number(board.get('down_limit')), number(board.get('up_limit'))
    minimum, maximum = number(bar.get('low')), number(bar.get('high'))
    if low is None or high is None or not 0 < low < high:
        low = high = None
        errors.append('缺有效板价')
    elif not minimum or not maximum:
        errors.append('缺当日成交高低价，板价未做包络核对')
    elif not low <= minimum <= maximum <= high:
        low = high = None
        errors.append('当日日线与板价冲突')
    minimum_pct = rate(board.get('m_ratio'))
    margins = {k: rate(settle.get(k), 1 if exchange == 'CZCE' else 100) for k in MARGIN_FIELDS}
    closing_settle = number(bar.get('settle'))
    # A percentage/fraction switch at the provider must not silently shrink a reported rate 100-fold.
    if exchange == 'CZCE' and minimum_pct and any(
            number(settle.get(k)) and number(settle[k]) * 100 == number(minimum_pct) for k in MARGIN_FIELDS):
        margins = dict.fromkeys(MARGIN_FIELDS)
        errors.append('郑商所结算保证金单位与盘前字段冲突')
    if not closing_settle or closing_settle != number(settle.get('settle')):
        margins = dict.fromkeys(MARGIN_FIELDS)
        errors.append('结算日期或价格未核')
    if minimum_pct is None or None in margins.values():
        errors.append('保证金字段不全')
    position = opening = after_close = basis_day = None
    if exchange == 'CZCE':
        params = item('fut_trade_param')
        pre = number(params.get('pre_settle_price'))
        if pre is not None and pre > 0 and pre == number(bar.get('pre_settle')):
            position = lots(params.get('position_limit'))
            opening = lots(params.get('trade_limit'))
            basis_day = day
        else:
            errors.append('盘前参数的前结算价不符或缺失')
    elif exchange == 'DCE':
        basis, position, after_close, problem = _meal_parameters(
            code, day, prior, tables, sessions, low, high, minimum_pct, margins)
        if problem:
            errors.append(problem)
        elif len(basis['position_source_dates']) == 1:
            basis_day = basis['position_source_dates'][0]
    return dict(ts_code=code, trade_date=day, up_limit=float(high) if high else None,
                down_limit=float(low) if low else None, minimum_margin_pct=minimum_pct,
                settlement_margin_pct=margins, session_position_limit_lots=position,
                position_source_date=basis_day, session_open_limit_lots=opening,
                closing_table_position_limit_lots=after_close, issues=errors,
                **({'dce_basis': basis} if exchange == 'DCE' else {}))


def evidence_key(doc):
    fields = ('schema', 'calendars', 'codes', 'raw')
    data = json.dumps({k: doc[k] for k in fields}, sort_keys=True, ensure_ascii=False,
                      allow_nan=False, separators=(',', ':')).encode()
    return hashlib.sha256(data).hexdigest()


def week_directory(friday, root=ROOT):
    return root/'research/futures/weekly'/(date.fromisoformat(friday)+timedelta(days=2)).isoformat()


def attach_checks(doc, root):
    fridays = {c['friday'] for c in doc['calendars'].values()}
    if len(fridays) != 1:
        return
    path = week_directory(fridays.pop(), root)/'evidence'/CHECK_FILE
    if not path.is_file():
        return
    try:
        check = json.loads(path.read_text())
        checked_at = datetime.fromisoformat(check['observed_at'])
        if (check['input_sha256'] != doc['input_sha256'] or checked_at.tzinfo is None or
                checked_at > datetime.fromisoformat(doc['observed_at']) or
                checked_at.astimezone(ZoneInfo('Asia/Shanghai')).strftime('%Y%m%d') > doc['as_of_date']):
            return
        verified_rows = []
        for row in doc['rows']:
            record = check['contracts'][row['ts_code']][row['trade_date']]
            additions = {'exchange_check': record['status'], 'board_check': record['board']}
            if record.get('position_rule'):
                additions['position_rule'] = record['position_rule']
            if row['ts_code'].endswith('.ZCE') and 'closing_table_position_limit_lots' in record:
                additions['closing_table_position_limit_lots'] = record['closing_table_position_limit_lots']
            verified_rows.append(additions)
    except (KeyError, TypeError, ValueError, OSError):
        doc['issues'].append('交易所核对附件无法完整读取')
        return
    for row, additions in zip(doc['rows'], verified_rows):
        row.update(additions)
    doc['exchange_checks'] = str(path.relative_to(root))


def collect(as_of, cutoff, codes, query, root=ROOT, *, session_days=None):
    observed = datetime.now(ZoneInfo('Asia/Shanghai')).isoformat()
    doc = dict(schema=SCHEMA, as_of_date=as_of, cutoff=cutoff, observed_at=observed,
               codes=sorted(set(codes)), calendars={}, raw={}, rows=[], issues=[],
               account_margin_rate=None, remaining_position_capacity=None,
               final_lots=None, execution_permission='not_evaluated')
    for code in doc['codes']:
        if not re.fullmatch(r'[A-Z]+\d{2}(?:0[1-9]|1[0-2])\.(?:ZCE|DCE|SHF)', code):
            raise ValueError(f'须提供有交易所后缀的真实月份合约 {code}')
    for exchange in sorted({EXCHANGES[c.split('.')[1]] for c in doc['codes']}):
        try:
            if session_days is None:
                doc['calendars'][exchange] = window(cutoff, exchange, query)
            else:
                prior, latest = [d for d in session_days[exchange] if d <= cutoff][-2:]
                cal = dict(prior=prior, sessions=[latest])
                if exchange == 'DCE':
                    cal['month_sessions'] = [d for d in session_days[exchange] if latest[:6] == d[:6] and d <= latest]
                doc['calendars'][exchange] = cal
        except (ValueError, RuntimeError, OSError, KeyError, TypeError) as exc:
            doc['issues'].append(f'{exchange} 交易日历缺口 {type(exc).__name__}')
    for code in doc['codes']:
        exchange = EXCHANGES[code.split('.')[1]]
        cal = doc['calendars'].get(exchange)
        if not cal:
            continue
        days = [cal['prior'], *cal['sessions']]
        endpoints = ['ft_limit', 'fut_settle', 'fut_daily']
        if exchange in ('CZCE', 'DCE'):
            endpoints.append('fut_trade_param' if exchange == 'CZCE' else 'fut_trade_param_dce')
        tables = doc['raw'][code] = {}
        for ep in endpoints:
            try:
                rows = query(ep, dict(ts_code=code, start_date=days[0], end_date=days[-1]), FIELDS[ep])
                tables[ep] = dated(rows, code, exchange, days)
            except (ValueError, RuntimeError, OSError, KeyError, TypeError) as exc:
                tables[ep] = {}
                doc['issues'].append(f'{code} {ep} 数据缺口 {type(exc).__name__}')
        for prior, day in zip(days, days[1:]):
            doc['rows'].append(summarize(code, exchange, day, prior, tables, sessions=cal.get('month_sessions')))
    doc['input_sha256'] = evidence_key(doc)
    if session_days is None:
        attach_checks(doc, root)
    return doc


def render(doc):
    lines = ['---- 最近完整交易周 · 真实月份合约公开风控参数 ----']
    for exchange, cal in doc['calendars'].items():
        lines.append(f"{exchange} {cal['sessions'][0]}–{cal['sessions'][-1]}，前一结算日 {cal['prior']}。")
    lines += ['单位：板价为元/吨，保证金为百分数，限仓为单边手数。逐日输入见数据包 public_risk。',
              '合约 | 日期 | 跌停/涨停 | 板价表保证金 | 结算投机买/卖 | 结算套保买/卖 | 当日客户限仓 | 盘后表客户限仓 | 日内开仓限额']

    def show(value):
        return '缺口' if value is None else f'{value:g}' if isinstance(value, float) else str(value)
    for row in doc['rows']:
        m = row['settlement_margin_pct']
        cap = row['session_position_limit_lots']
        if cap is None and row.get('position_rule'):
            cap = row['position_rule']['description']
        lines.append(' | '.join([row['ts_code'], row['trade_date'],
                     '/'.join(map(show, (row['down_limit'], row['up_limit']))
                              ), show(row['minimum_margin_pct']),
                     '/'.join(map(show, (m['long_margin_rate'], m['short_margin_rate']))),
                     '/'.join(map(show, (m['b_hedging_margin_rate'], m['s_hedging_margin_rate']))), show(cap),
                     show(row['closing_table_position_limit_lots']), show(row['session_open_limit_lots'])]))
        if row.get('dce_basis'):
            basis = row['dce_basis']
            labels = ','.join(basis['position_source_dates']) or '未核'
            lines.append(f"  盘中参数来源日 {labels}，持仓量基准日 {basis['position_oi_date']}，"
                         f"盘后限额独立核实 {basis['closing_table_verified']}")
        if row['issues']:
            lines.append('  ' + '，'.join(row['issues']))
    if doc.get('exchange_checks'):
        lines.append('逐字段核验及来源 '+doc['exchange_checks'])
    lines.extend(doc['issues'])
    lines += ['公开参数仅覆盖上述交易周。客户持仓限额、日内开仓限额和账户剩余额度分别记录。'
              '经纪商实收、已有持仓和挂单需另核。', '采集时间 '+doc['observed_at']]
    return '\n'.join(lines)
