"""Read-only screening of frozen latest-report inventory; writes study outputs only."""
from pathlib import Path
from decimal import Decimal
from collections import Counter
import hashlib
import json
import math
import statistics
import sys

HERE = Path(__file__).resolve().parent
METHODS = Path('/Users/xinquanzhou/Workspace/investment_research_methods')
AI = Path('/Users/xinquanzhou/Workspace/ai_investment')
sys.path.insert(0, str(METHODS / 'scripts'))
import research_consistency as consistency


def number(value):
    return float(value) if value is not None else None


def cell(value):
    if value is None:
        return '—'
    if isinstance(value, float):
        return f'{value:.3f}'
    return str(value).replace('|', '／').replace('\n', ' ')


def main():
    inventory = json.loads((HERE / 'inventory.json').read_text())
    latest_quotes = json.loads((HERE / 'consensus_snapshot.json').read_text())['latest']
    source_manifest = HERE / 'screening_sources.json'
    expected_hashes = json.loads(source_manifest.read_text()) if source_manifest.exists() else None
    rows, hashes, errors = [], {}, []
    for source in inventory:
        report_path, map_path = Path(source['report']), Path(source['path'])
        text = report_path.read_text()
        document = json.loads(map_path.read_text(), parse_float=Decimal)
        for path in (report_path, map_path):
            hashes[str(path)] = hashlib.sha256(path.read_bytes()).hexdigest()
            if expected_hashes is not None:
                assert hashes[str(path)] == expected_hashes[str(path)], f'Screening source changed: {path}'
        row = {k: source.get(k) for k in ('code', 'market', 'name', 'date', 'generator', 'report', 'path', 'published', 'available_at', 'original_market_price')}
        row['report_sha256'] = hashes[str(report_path)]
        row['map_sha256'] = hashes[str(map_path)]
        pm = document.get('price_map', {})
        row.update(mode=pm.get('mode'), v50={k: number(v) for k, v in (pm.get('v50') or {}).items()},
                   p1=number((pm.get('p1') or {}).get('base')),
                   p1_range={k: number(v) for k, v in (pm.get('p1') or {}).items() if k in ('low', 'high')},
                   controls=document.get('research_controls'), review_flags=[])
        try:
            audit = consistency.extract_audit(text)
            row['audit_schema'] = audit['schema_version']
            row['valuation_kind'] = audit['valuation']['kind']
            row['valuation_detail'] = audit['valuation']
            row['discounts'] = audit['discounts']
            row['risks'] = audit['risks']
            row['factor'] = math.prod(1 - float(audit['discounts'][key]['value']) for key in consistency.DISCOUNTS)
            row['total_haircut'] = 1 - row['factor']
            row['baseline'] = audit.get('baseline')
            try:
                consistency.validate_report(text, document, root=METHODS)
                row['declared_audit_status'] = 'passed_original_schema'
            except (ValueError, KeyError, TypeError, OSError) as exc:
                row['declared_audit_status'] = 'needs_check'
                row['audit_error'] = str(exc)
                errors.append({'code': row['code'], 'generator': row['generator'], 'error': str(exc)})
            if row['total_haircut'] >= .40:
                row['review_flags'].append('折减至少40%：核独立残余；仅为本次筛查排序')
            if row['valuation_kind'] == 'other':
                row['review_flags'].append('专项估值：原审计未自动复算完整经济模型')
            if float(audit['discounts']['r_terminal']['value']) > 0:
                row['review_flags'].append('存在终局折扣：与已资本化持续期/利润核归属')
                reason = audit['discounts']['r_terminal']['reason']
                if '隐含' in reason and any(term in reason for term in ('市值', '市价', '现价', '市场')):
                    row['review_flags'].append('终局折扣理由引用市场隐含要求：核其是否已进入本端V50')
        except (ValueError, KeyError, TypeError) as exc:
            row.update(audit_schema=None, valuation_kind=None, factor=None, total_haircut=None,
                       declared_audit_status='not_available', audit_error=str(exc))
            errors.append({'code': row['code'], 'generator': row['generator'], 'error': str(exc)})
        v50 = row['v50'].get('base')
        market = row['original_market_price']
        row['v50_to_market'] = v50 / market if v50 is not None and market else None
        row['p1_to_market'] = row['p1'] / market if row['p1'] is not None and market else None
        row['market_above_v50_high'] = (market > row['v50']['high']) if market and row['v50'].get('high') is not None else None
        if row['market_above_v50_high']:
            row['review_flags'].append('同日价高于V50高情景：待解释；不等于估值错误')
        if not row['v50']:
            row['review_flags'].append('本端不提供完整估值：不得用另一端补值')
        quote = latest_quotes.get(row['code'], {})
        row['current_consensus'] = {k: quote.get(k) for k in ('initial_purchase_price', 'selling_price', 'update_time', 'available_at')}
        rows.append(row)
    comparable = [r for r in rows if r['v50_to_market'] is not None]
    summary = {
        'scope': 'latest valuation date per security, all available generators on that date; published r2 sources included by committed quote provenance',
        'execution_date': '2026-11-15',
        'start_date': '2026-10-05',
        'stock_count': len({(r['market'], r['code']) for r in rows}),
        'report_count': len(rows),
        'published_report_count': sum(bool(r['published']) for r in rows),
        'report_only_without_quote_provenance': [{'code': r['code'], 'date': r['date'], 'generator': r['generator']} for r in rows if not r['published']],
        'schema_counts': dict(Counter(r['audit_schema'] for r in rows)),
        'model_counts': dict(Counter(r['valuation_kind'] for r in rows)),
        'audit_counts': dict(Counter(r['declared_audit_status'] for r in rows)),
        'priced_reports': sum(r['p1'] is not None for r in rows),
        'comparable_to_original_price': len(comparable),
        'market_above_v50_high_reports': sum(r['market_above_v50_high'] is True for r in rows),
        'large_haircut_reports': sum(r['total_haircut'] is not None and r['total_haircut'] >= .4 for r in rows),
        'median_haircut': statistics.median(r['total_haircut'] for r in rows if r['p1'] is not None and r['total_haircut'] is not None),
        'median_v50_to_original_price': statistics.median(r['v50_to_market'] for r in comparable),
        'median_p1_to_original_price': statistics.median(r['p1_to_market'] for r in comparable if r['p1_to_market'] is not None),
        'terminal_discount_reports': sum(r.get('discounts', {}).get('r_terminal', {}).get('value', 0) > 0 for r in rows),
        'published_revisions': sum(bool(r['published']) and '-r2.' in r['path'] for r in rows),
        'limits': 'Read-only declared arithmetic / provenance screening, not a full fundamental review, not proof of underpricing, no current-market fetch, no gate clearance or production write.',
        'errors': errors,
    }
    def default(value):
        if isinstance(value, Decimal): return float(value)
        raise TypeError(type(value).__name__)
    (HERE / 'screening.json').write_text(json.dumps({'summary': summary, 'reports': rows}, ensure_ascii=False, indent=2, default=default) + '\n')
    (HERE / 'screening_sources.json').write_text(json.dumps(hashes, ensure_ascii=False, indent=2) + '\n')
    lines = ['# 10月5日后各股票最新研报：只读筛查明细', '',
             '执行日2026-11-15。每只证券取最新估值日，同日各生成端分别列示；已发布r2按本地来源哈希纳入，未发布资料不冒充正式共识。币种按市场：HK为港元，其余为人民币。行情为原报价来源记录的历史锚，不是当前价格。筛查标记只是核查线索，不代表已证实错误。', '',
             '|股票|估值日|端|V50低/中/高|P1|五折扣%（基础/筹码/V5/治理/终局）|总折减%|原行情锚|声明审计|复核线索|',
             '|---|---|---|---|---|---|---|---|---|---|---|']
    for row in sorted(rows, key=lambda r: (r['code'], r['generator'])):
        discounts = row.get('discounts', {})
        vals = [f"[{row['name']} {row['code']}]({row['report']})", row['date'], row['generator'],
                '/'.join(cell(row['v50'].get(k)) for k in ('low', 'base', 'high')), row['p1'],
                '/'.join(cell(float(discounts[k]['value']) * 100) for k in consistency.DISCOUNTS) if discounts else '—',
                100 * row['total_haircut'] if row['total_haircut'] is not None else None,
                row['original_market_price'], row['declared_audit_status'], '；'.join(row['review_flags']) or '未命中数值筛查项；未作完整语义复评']
        lines.append('|' + '|'.join(cell(v) for v in vals) + '|')
    (HERE / 'screening.md').write_text('\n'.join(lines) + '\n')
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
