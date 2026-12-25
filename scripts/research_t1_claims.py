"""Check explicit T1 statements against this author's own cash-flow paths."""
from decimal import Decimal
import re


SECTION = re.compile(r'(?ms)^## 7\.[^\n]*\n(.*?)(?=^## 8\.|\Z)')
SENTENCES = re.compile(r'[。；;！？\n]')
RETAINED = (r'(?:少派|未派|少分配|未分配|少发放|未发放)(?:的)?(?:Gordon|模型)?'
            r'(?:现金(?:股利)?|股利|股息|分红|差额|部分)(?:差额)?|留存现金')
DEST = r'(?:除息(?:末值|终值)|期末(?:权益价值|价值)?|末值|终值|S)'
PLUS = r'(?:加回|加到|加上|增加|加计|加一次|计入|留在)'
MINUS = r'(?:扣除|扣减|扣去|减去|减掉|下调)'
SIGN = re.compile(
    rf'(?:{RETAINED})(?:应当|需要|仍然|仍|只|仅|要|应|须|将|直接|在|从|按面值)*'
    rf'(?:{DEST}(?:中|里|上)?(?:等额|再|只|另)?(?P<a>{PLUS}|{MINUS})|'
    rf'(?P<b>{PLUS}|{MINUS})(?:至|到|在)?{DEST})'
    rf'|(?:从|在){DEST}(?:中|里)?(?:等额|再|只|另)?(?P<c>{PLUS}|{MINUS})(?:同一笔|该笔|该)?(?:{RETAINED})')
NEGATED = re.compile(r'不能|不得|并非|不是|不应|不可|不再|不把|无需|不宜|避免|错误|误将|反例|不确定|是否|没有依据')
# Negation immediately before the action, or an explicit rejection of the
# quoted claim, applies only to that occurrence. 未派 is part of the subject.
DENIAL = re.compile(r'(?:未|没有|并不|不曾|不应当)(?:再|另行|直接|实际)?$')
REJECTED = re.compile(r'^(?:的(?:做法|说法|处理))?(?:是错误的|有误|不成立|(?:并)?不正确)')
# Independent drains or amounts already capitalized need economic review.
DISTINCT = re.compile(r'损失|损耗|消耗|挪用|核销|税费侵蚀|另有用途|建设支出|资本开支|无法回收|不可回收|'
                      r'资金占用|已(?:经)?(?:计入|包含|反映)|已在.{0,12}(?:计入|反映)|用途未明|'
                      r'归属未明|流出公司|不留在|不同口径')
AMOUNT = r'(\d+(?:\.\d+)?)'
CHANGE = r'(增加|多派|上调|减少|少派|下调|下降|降低)'
CASH = re.compile(rf'第([一二三四五六七八九]|\d+)笔(?:预测|实际)?(?:现金|股息|派息|分红|股利)?'
                  rf'{CHANGE}(?:每股)?{AMOUNT}(?:港元|元)')
TERMINAL = re.compile(rf'(?:除息末值S?|支持末值S?|末值S?|期末价值|S)(等额)?{CHANGE}'
                      rf'(?:(?:每股)?{AMOUNT}(?:港元|元))?')
INDEX = re.compile(r'branches\[(\d+)\]\.paths\[(\d+)\]')
ROUNDING = re.compile(r'(?:向上|上)?取整(?:后(?:的)?|(?=为|到|至))|反事实(?:格子|报价|价格)|反证(?:报价|价格)')
PRICE = re.compile(rf'^(?:反事实|反证|对应)?(?:格子|价格|报价|报价格|边界|起点|T1)?'
                   rf'(?:仍|应|实际|已经|将|可)?(?:为|到|至|是|变为|变成|升至|移至|降至|落在|=)'
                   rf'{AMOUNT}(?:港元|元)?(?![\d.])')
SAME = re.compile(rf'^(?:反事实|反证)?(?:T1|报价|价格|格子)?(?:{AMOUNT}(?:港元|元))?'
                  r'(?:仍然|仍|保持|可以|可|依然|应)?(?:不变|持平|不跨档|不动|同档)')


MOVE = re.compile(r'^(?:反事实|反证)?(?:T1|报价|价格|格子)?(?:应|将|会|实际)?(上移|下移|上调|下调|跨档)')


def compact(s):
    return re.sub(r'[ \t\r*\x60]', '', s)


def signs(sentence):
    for clause in re.split('[，,：:]', sentence):
        for m in SIGN.finditer(clause):
            prefix = clause[:m.start()]
            if (NEGATED.search(prefix) or DISTINCT.search(clause) or DENIAL.search(prefix)
                    or REJECTED.match(clause[m.end():]) or re.search(r'不(?:能|该)?$', prefix)):
                continue
            op = next(x for x in m.groups() if x)
            yield ('+' if re.fullmatch(PLUS, op) else '-'), m[0]


def signed(verb, amount):
    return Decimal(amount) * (1 if verb in ('增加', '多派', '上调') else -1)


def bind(line, paths):
    """Never pick a convenient member of a range or match on a claimed price."""
    ids = INDEX.findall(line)
    if ids:
        return [p for p in paths if ids == [(str(p['branch']), str(p['path']))]]
    by_name = [p for p in paths if compact(p['condition']) in line]
    if by_name:
        # A shorter condition can occur inside a compound condition.
        if len({p['condition'] for p in by_name}) > 1:
            return []
        return by_name
    cash, terminal = list(CASH.finditer(line)), list(TERMINAL.finditer(line))
    if len(cash) != 1 or len(terminal) != 1:
        return []
    c, t = cash[0], terminal[0]
    ordinal = int(c[1]) if c[1].isdigit() else '一二三四五六七八九'.index(c[1])+1
    change = signed(c[2], c[3])
    if not t[3] and not t[1]:
        return []
    support = signed(t[2], t[3] or str(abs(change)))
    matches = []
    for path in paths:
        old, new = path['before'], path['after']
        if not 1 <= ordinal <= len(old) or len(old) != len(new):
            continue
        if (path['support_change'] == support and
                all(a == b and y-x == (change if i == ordinal else 0)
                    for i, ((a,x),(b,y)) in enumerate(zip(old,new), 1))):
            matches.append(path)
    return matches


def sources(report, case, paths):
    # Ignore generated tables, audit JSON and illustrative code blocks.
    price = SECTION.search(report)
    prose = re.sub(r'(?s)<!-- stock-cash:start -->.*?<!-- stock-cash:end -->', '',
                   price[1] if price else report)
    prose = re.sub(r'(?ms)^ *(\x60{3}|~~~).*?^ *\1[ \t]*$', '', prose)
    yield '§7', prose, None
    for key in ('cash_bridge', 'support_basis', 'counter'):
        yield 'selection.'+key, case['selection'][key], None
    data = case['cash_review']
    yield 'cash_review.basis', data['basis'], None
    for p in paths:
        i, j = p['branch'], p['path']
        yield f'branches[{i}].paths[{j}].bridge', data['branches'][i]['paths'][j]['bridge'], p


def check(report, case, paths):
    """Report conflicts; never rewrite the quote or change a control."""
    findings = []
    anchors = {}
    statements = []
    for field, text, path in sources(report, case, paths):
        for sentence in SENTENCES.split(compact(text)):
            if not sentence:
                continue
            statements.append((field, sentence, path))
            if (field in ('selection.cash_bridge', 'selection.support_basis', 'cash_review.basis')
                    and not DISTINCT.search(sentence) and not re.search('若|假设|例如|反证', sentence)):
                for sign, quote in signs(sentence):
                    anchors.setdefault(sign, (field, quote))
    for field, sentence, path in statements:
        if not DISTINCT.search(sentence) and not (path and DISTINCT.search(path['condition'])):
            for sign, quote in signs(sentence):
                opposite = anchors.get('+' if sign == '-' else '-')
                # Pure equal transfers already have a verified numerical sign.
                # A lower payment leaves more at expiry even without a base
                # narrative about the withheld amount.
                if path and sign == '-' and path['support_change'] > 0:
                    branch = case['cash_review']['branches'][path['branch']]
                    if branch['paths'][path['path']].get('cash_only'):
                        opposite = ('cash_only', '少派金额等额留在期末')
                if opposite and (sign == '-' or len(anchors) == 1):
                    findings.append(f'{field} “{quote}”与 {opposite[0]} “{opposite[1]}”方向相反。'
                                    '逐笔核实同一少派差额的留存、已计入部分或独立损失，统一正文和末值桥')
        for m in ROUNDING.finditer(sentence):
            prefix, rest = sentence[:m.start()], sentence[m.end():]
            if NEGATED.search(prefix) or re.search(r'本轮报价|原报价|基准报价', prefix):
                continue
            exact, same, move = PRICE.match(rest), SAME.match(rest), MOVE.match(rest)
            if not (exact or same or move):
                continue
            linked = [path] if path is not None else bind(prefix, paths)
            if len(linked) != 1:
                continue
            p = linked[0]
            change = p['quote'] - p['start']
            if exact:
                conflict = Decimal(exact[1]) != p['quote']
            elif same:
                conflict = change != 0 or (same[1] and Decimal(same[1]) != p['quote'])
            else:
                conflict = (change == 0 or (move[1].startswith('上') and change < 0)
                            or (move[1].startswith('下') and change > 0))
            if conflict:
                findings.append(f"{field} branches[{p['branch']}].paths[{p['path']}] "
                                f"反证连续边界 {p['continuous']:.12f}，按原约定取整为 {p['quote']:f}，"
                                f"与“{m[0]}{(exact or same or move)[0]}”不符。基准 T1 {p['start']:f} 单列")
    if findings:
        raise ValueError('t1_claims: ' + ' | '.join(dict.fromkeys(findings)))


def instructions():
    return ('按共享§6.4核对正文、cash_bridge、counter及各路径bridge。少派现金逐笔说明去向，'
            '区分仍留在期末、已含于经营价值、实际损失和未明，不能对同一差额又加又减。'
            '联动反证逐路径按未舍入边界、原最小单位及equality取整，列出变后报价和是否跨档。'
            '多路径可用branches[i].paths[j]（从0起）定位。区分反证格和不变的本轮基准报价。'
            '缺参数保留有依据的未定，各端独立选价。\n')
