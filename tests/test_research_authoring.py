import json
from pathlib import Path
import re
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import research_acceptance, research_authoring as authoring, research_consistency, research_runner, stock_price_map
from test_valuation_input_bridges import bridged
from test_valuation_neutral import current


class AuthoringTests(unittest.TestCase):
    def test_generated_check_and_render_options_follow_frozen_method(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            task = dict(code='09988.HK', name='Test', data_pack_meta={})
            for marked in (False, True):
                frozen = dict(targets=dict(report_path='report.md', price_map_path='price.json'),
                              frameworks={}, research_baseline=None, d5_instances=marked)
                for generator in ('codex', 'dsh'):
                    folder = root/str(marked)/generator
                    for attempt in (folder, folder/'retry-1'):
                        note = authoring.prepare(attempt, root, root, root, dict(valuation_date='2026-12-11'),
                                                 task, generator, frozen, research_runner.write_new)
                        guide = (attempt/'runner/authoring/format.md').read_text()
                        for command in ('render', 'check'):
                            expected = command + ' --d5-instances'
                            self.assertEqual(expected in note, marked)
                            self.assertEqual('research_consistency.py ' + expected in guide, marked)
                        self.assertNotIn('stock_price_map.py check --d5-instances', guide)

    def test_decimal_option_follows_frozen_method_on_render_and_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            task = dict(code='09988.HK', name='Test', data_pack_meta={})
            for generator in ('codex', 'dsh'):
                for marked in (False, True, 'numeric', 'claims'):
                    prior = dict(t1_cash='v1', t1_direction='v1', t1_selection='v1')
                    if marked:
                        prior.update(delivery_preflight='v1')
                    if marked in ('numeric', 'claims'):
                        prior.update(numeric_review='v1')
                    if marked == 'claims':
                        prior.update(t1_claims='v1')
                    frozen = dict(targets=dict(report_path='report.md', price_map_path='price.json'),
                                  frameworks={}, research_baseline=None, d5_instances=True, decision_review=prior)
                    folder = root/str(marked)/generator
                    for attempt in (folder, folder/'retry-1'):
                        note = authoring.prepare(attempt,root,root,root,dict(valuation_date='2026-12-11'),
                                                 task,generator,frozen,research_runner.write_new)
                        guide = (attempt/'runner/authoring/format.md').read_text()
                        for output in (note, guide):
                            self.assertEqual(output.count(' --delivery-preflight'), 2 if marked else 0)
                            self.assertEqual('render --d5-instances --delivery-preflight' in output, bool(marked))
                            self.assertEqual(output.count(' --numeric-review'), 2 if marked in ('numeric', 'claims') else 0)
                            self.assertEqual(output.count(' --t1-claims'), int(marked == 'claims'))

    def test_section_addresses_partition_original_sed_lines(self):
        text = ('# 历史报告\r\n## 0. 范围\n保留\u2028同一行\n'
                '```markdown\n## 示例标题\n```\n## 7. 条件\n'
                '<!-- research-checks:start -->\n## 生成表内标题\n<!-- research-checks:end -->\n'
                '约束的额外说明\n## 8. 结论\n确认窗口\n')
        index = authoring.section_index(text, history=True)
        self.assertEqual(index.splitlines(), [
            '- `1,1p` # 历史报告', '- `2,6p` ## 0. 范围', '- `7,7p` ## 7. 条件',
            '- `8,10p` 核算表：估值计算与价格', '- `11,11p` ## 7. 条件（续）',
            '- `12,13p` ## 8. 结论'])
        # Unpaired, overlapping or quoted examples never hide historical prose.
        for example in (text.replace(research_consistency.VIEW_END, ''),
                        text.replace('## 生成表内标题', research_acceptance.START)
                            .replace('约束的额外说明', research_acceptance.END),
                        '```text\n' + research_consistency.START + '\n' + research_consistency.END + '\n```'):
            self.assertFalse(any(label in authoring.section_index(example, history=True)
                                 for _, _, label in authoring.BLOCKS))
        self.assertIn('4.1D', authoring.section_index('#### 4.1D\n规则正文'))

    def test_reading_guide_keeps_original_clearance_evidence_and_strategy_material(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            baseline = root/'previous.md'
            evidence = 'p.17 Cash previously classified as customer prepayments'
            rule = dict(id='cash', status='clear', clearance={'evidence': [evidence]})
            baseline.write_text('# Prior\n' + research_consistency.START + '\n```json\n'
                                + json.dumps(dict(constraints=[rule])) + '\n```\n' + research_consistency.END)
            frameworks = {}
            for name in ('dividend_framework.md', 'dividend_framework_compact.md', 'dividend_report_template.md',
                         'stock_research_common.md', 'ai_business_supplement.md', 'drug_pipeline_supplement.md'):
                research_runner.write_new(root/'framework-snapshot'/name, b'# Method')
                frameworks[name] = research_runner.sha(b'# Method')
            frozen = dict(targets=dict(report_path='report.md', price_map_path='price.json'), frameworks=frameworks,
                          research_baseline=dict(report_path=baseline.name, sha256=research_runner.sha(baseline.read_bytes())))
            for route in ('dividend', 'non_dividend'):
                task = dict(code='09988.HK', name='Test', data_pack_meta=dict(research_route=dict(strategy=route)))
                folder = root/route
                authoring.prepare(folder, root, root, root, {'valuation_date': '2026-12-11'}, task,
                                  'codex', frozen, research_runner.write_new)
                guide = (folder/'runner/authoring/reading.md').read_text()
                lo, hi = re.search(r'`(\d+),(\d+)p` 原始审计', guide).groups()
                original_block = '\n'.join(baseline.read_text().splitlines()[int(lo)-1:int(hi)])
                self.assertEqual(research_consistency.extract_audit(original_block)['constraints'], [rule])
                self.assertIn('stock_research_common.md', guide)
                for method in frameworks:
                    if method.startswith('dividend'):
                        self.assertEqual(method in guide, route == 'dividend')
                    if method.endswith('_supplement.md'):
                        self.assertEqual(method in guide, route == 'non_dividend')

    def test_blank_forms_match_current_model_and_fail_closed_until_authored(self):
        audit, document = current()
        kit = authoring.forms(audit['identity'], document['meta']['name'], document['meta']['report_path'], None)
        template = kit['audit.json']
        for field in ('kind', 'unit', 'currency', 'fx_to_quote'):
            self.assertIsNone(kit['price-input.json']['valuation'][field])
        self.assertEqual(set(template), set(audit))
        self.assertEqual(set(template['valuation_review']), set(audit['valuation_review']))
        self.assertEqual(set(template['discounts']), set(audit['discounts']))
        self.assertEqual(set(kit['valuation-models.json']['profit_pe']), set(audit['valuation']))
        self.assertEqual(set(kit['valuation-models.json']['profit_pe']['scenarios']['base']),
                         set(audit['valuation']['scenarios']['base']))
        dcf = kit['valuation-models.json']['dcf_fcff']
        actual_dcf = bridged()
        self.assertEqual(set(dcf), set(actual_dcf))
        segment = dcf['scenarios']['base']['segments'][0]
        actual_segment = actual_dcf['scenarios']['base']['segments'][0]
        self.assertEqual(set(segment), set(actual_segment))
        self.assertEqual(set(segment['terminal']), set(actual_segment['terminal']))
        self.assertEqual(set(segment['years'][0]), set(actual_segment['years'][0]))
        self.assertIsNone(template['valuation'])
        self.assertIsNone(template['baseline'])
        with self.assertRaises(ValueError):
            stock_price_map.build_document(kit['price-input.json'])
        with self.assertRaises(ValueError):
            research_acceptance.validate_claims(kit['acceptance.json'], audit)


if __name__ == '__main__':
    unittest.main()
