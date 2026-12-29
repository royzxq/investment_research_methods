"""Offline tests for the final researcher's prior. Never consult an account or live model."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts import earnings_scorecard as card, research_thesis as thesis

NEW = '新假设 H1｜验收增加支持增长，回款持续恶化则推翻｜annual｜年报｜分部应收账款'
REVIEW = '复评假设 H1｜未决｜保留｜年报尚未披露，未到核验窗口｜维持收入路径｜年报｜分部应收账款'
CHANGE = '跨期归因｜V50 经营路径未变，模型切换不可比｜P1 折扣维持｜T1 拟议持有回报待核'
FORECAST = dict(id='annual', metric='收入', period_start='2026-01-01', period_end='2026-12-31',
                basis='集团全年', unit='亿元', value=245)


class ThesisTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.task = dict(task_id='SH-601021', code='601021.SH', data_pack_meta={
            'evidence_cutoff':'2027-01-04T07:00:00+08:00',
            'historical_valuation_revision':{'evidence_cutoff':'2027-01-03T08:00:00+08:00'}})
        self.req = dict(valuation_date='2027-01-05', created_at='2027-01-05T05:00:00+08:00')
        self.ref = dict(schema='research-prior/v1', code=self.task['code'], cutoff='2027-01-03T08:00:00+08:00',
                        research=None, prices=None, gaps=[])
        self.initial = self.freeze()

    def freeze(self):
        with patch.object(thesis, 'query', return_value=self.ref) as call:
            result = thesis.freeze(self.root, self.req, self.task)
        self.assertEqual(call.call_args.args[-1], '2027-01-03T08:00:00+08:00')
        return result

    def issue(self, prior, body, day='2026-12-29', forecast=FORECAST):
        batch = hashlib.sha256(day.encode()).hexdigest()[:32]
        location = Path('research/investment/companies')/day/'SH-601021/synthesis'/batch
        stem = 'investment-601021-' + day
        path = location/(stem+'-research-codex.md')
        def write(name, raw):
            target = self.root/name
            target.parent.mkdir(exist_ok=True, parents=True)
            target.write_bytes(raw)
            return dict(path=name.as_posix(), sha256=hashlib.sha256(raw).hexdigest())
        data = dict(schema=card.SCHEMA, code=self.task['code'], generator='codex', valuation_date=day,
                    forecasts=[forecast], batch_id=batch)
        parts = ['fixture'] * 9
        parts[0] += '\n' + CHANGE
        parts[5] += '\n' + body
        parts[5] += '\n'+card.START+'\n```json\n'+json.dumps(data)+'\n```\n'+card.END
        thesis.render(parts, prior, [forecast])
        report = '\n\n'.join('## %d. header\n%s' % x for x in enumerate(parts)).encode()
        meta = dict(report_path=path.as_posix(), code=self.task['code'], valuation_date=day, generator='codex',
                    currency='CNY', schema_version='stock-research/v4')
        price = json.dumps(dict(meta=meta, price_map=dict(v50={'base':20}))).encode()
        self.ref['research'] = dict(valuation_date=day, available_at=day+'T21:00:00+08:00',
                                    seal_sha256='a'*64, report=write(path, report),
                                    price_map=write(location/(stem+'-price-map-codex.json'), price))
        return self.freeze()

    def test_three_rounds_preserve_original_forecast_and_separate_quotes(self):
        self.ref['prices'] = dict(valuation_date='2026-12-20', available_at='2026-12-20T18:00:00+08:00',
                                  seal_sha256='b'*64, p1=14, t1=24)
        first = self.issue(self.initial, NEW)
        self.assertIn('跨轮', thesis.summary(first))
        self.assertIn('14', thesis.summary(first))
        second = self.issue(first, REVIEW, '2026-12-30', dict(FORECAST, value=51.4, period_start='2026-10-01'))
        self.assertEqual(first['active']['H1']['origin'], second['active']['H1']['origin'])
        self.assertIn('245', str(second['active']))
        self.assertNotIn('51.4', str(second['active']))
        third = self.issue(second, '复评假设 H1｜证伪｜替换H2｜年报核实回款恶化，取消旧增长假设｜下修收入｜-｜-\n'
                          '新假设 H2｜资本覆盖分红，资本不足则推翻｜-｜半年报｜核心一级资本', '2027-01-01')
        self.assertEqual(set(third['active']), {'H2'})

    def test_bad_inputs_and_lost_unresolved_item(self):
        first = self.issue(self.initial, NEW)
        for bad in [NEW, REVIEW + '\n' + REVIEW, REVIEW.replace('未决','不详'),
                    REVIEW.replace('保留','替换H2'), REVIEW.replace('年报｜分部', '-｜分部'),
                    REVIEW.replace('分部应收账款','净利润低于20亿元'), REVIEW.replace('保留','终结').replace('年报尚未披露，未到核验窗口','-'),
                    NEW.replace('H1','H3') + '\n```\n'+REVIEW+'\n```']:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.issue(first, bad)
        with self.assertRaises(ValueError):
            self.issue(self.initial, NEW.replace('annual','absent'))
        first_report = self.ref['research']['report']
        (self.root/first_report['path']).write_text('changed')
        self.assertTrue(self.freeze()['gaps'])
        self.ref['research']['available_at'] = '2027-01-03T08:00:01+08:00'
        self.assertIsNone(self.freeze()['research'])

    def test_supported_claim_keeps_previous_verdict_without_biasing_evidence(self):
        first = self.issue(self.initial, NEW)
        supported = REVIEW.replace('未决', '支持').replace('年报尚未披露，未到核验窗口', '年报原文已证实回款改善')
        result = self.issue(first, supported, '2026-12-30')
        self.assertEqual(result['active']['H1']['verdict'], '支持')
        self.assertNotIn('支持', thesis.evidence_prompt(result))
        self.assertIn('支持', thesis.instructions(result))

    def test_leading_evidence_guidance_only_reaches_final_review_with_thesis(self):
        from scripts import research_synthesis_report as synthesis
        task = dict(self.task, name='样本', data_pack={'path':'pack.md'})
        frozen = dict(decision_review=None, ai_watchlist=None, research_baseline=None)

        def prompt():
            return synthesis._instructions(self.req, task, frozen, 'a'*64, ['A', 'B']).decode()

        self.assertNotIn('领先经营证据', prompt())
        frozen['thesis'] = self.initial
        instructions = prompt()
        for required in ('领先经营证据', '本轮同证券同口径', '不为此增删或改写监控',
                         '后续财务验证', '未披露不等于证伪'):
            self.assertIn(required, instructions)
        self.assertNotIn('领先经营证据', thesis.evidence_prompt(self.initial))

    def test_monthly_evidence_does_not_replace_financial_test_or_enter_primary_prompt(self):
        first = self.issue(self.initial, '新假设 H1｜运力扩张能带动收入。OPS_RPK 连续两月运量增速低于运力且客座率同比降则下修运量，'
                           '量价齐升才支持增长，年报核集团全年收入｜annual｜下一份月度运营公告｜旅客周转量')
        second = self.issue(first, '复评假设 H1｜未决｜保留｜运量增长但票价尚未披露｜维持收入待核｜'
                            '2026年报｜营业收入', '2027-01-01')
        self.assertEqual(first['active']['H1']['origin'], second['active']['H1']['origin'])
        self.assertIn('245亿元', second['active']['H1']['origin'])
        self.assertIn('2026年报', thesis.evidence_prompt(second))
        for text in ('OPS_RPK', '旅客周转量', '量价齐升'):
            self.assertNotIn(text, thesis.evidence_prompt(first))
            self.assertNotIn(text, thesis.evidence_prompt(second))
            self.assertIn(text, thesis.instructions(second))

    def test_unreviewed_metric_text_is_reserved_for_final_review(self):
        prior = self.issue(self.initial, NEW)
        for metric in ('利润翻倍', '毛利率走弱', '现金流转负', '分红腰斩', '看好公司股价', '海外专科门诊量'):
            with self.subTest(metric=metric):
                prior['active']['H1']['metric'] = metric
                self.assertNotIn(metric, thesis.evidence_prompt(prior))
                self.assertIn(metric, thesis.instructions(prior))

    def test_original_window_and_annual_question_survive_quarterly_card(self):
        first = self.issue(self.initial, NEW.replace('年报｜分部应收账款','2026年报｜收入'))
        next_round = self.issue(first, REVIEW.replace('年报｜分部应收账款','2027年报｜收入'), '2026-12-30')
        self.assertIn('2026年报', next_round['active']['H1']['origin'])
        self.assertIn('2027年报', next_round['active']['H1']['next_check'])
        question = thesis.evidence_prompt(next_round)
        self.assertIn('收入', question)
        self.assertIn('2026-01-01', question)
        self.assertNotIn('245', question)
        self.assertNotIn('恶化', question)
        for text in ('利润低于十亿元', '估值下调', '现金流恶化'):
            with self.assertRaises(ValueError):
                self.issue(self.initial, NEW.replace('分部应收账款', text))

    def test_research_gap_persists_but_bad_old_pair_does_not_erase_history(self):
        self.ref['gaps'] = ['缺少上一轮资料']
        missing = self.freeze()
        self.ref['gaps'] = []
        resumed = self.issue(missing, NEW)
        after = self.issue(resumed, REVIEW, '2026-12-30')
        self.assertIn('断点', thesis.summary(after))
        self.assertIn('H1', after['active'])
        self.ref['gaps'] = ['旧报价回执不完整']
        price_only = self.issue(self.initial, NEW, '2026-12-31')
        self.ref['gaps'] = []
        self.assertNotIn('断点', thesis.summary(self.issue(price_only, REVIEW, '2027-01-01')))

    def test_compact_valuation_evidence_is_not_a_price_publication(self):
        from scripts import research_consistency as audit, research_decision_review as review
        data = dict(valuation=dict(kind='dcf'), p1_basis=dict(base='low'),
                    discounts={'d_base':dict(value=0.15, reason='旧叙事')})
        fence = chr(96)*3
        text = '\n'.join([audit.START, fence+'json', json.dumps(data), fence, audit.END,
                         review.FENCE, json.dumps(dict(holding=dict(start=99, rate=.08, years=3))), fence])
        model = thesis.valuation_basis(text)
        self.assertEqual(model['kind'], 'dcf')
        self.assertEqual(model['discounts']['d_base'], '0.15')
        self.assertEqual(model['holding'], {'years':'3', 'rate':'0.08'})
        self.assertNotIn('99', str(model))
        self.assertNotIn('旧叙事', str(model))

    def test_missing_ai_is_not_first_research(self):
        result = thesis.freeze(self.root, self.req, self.task)
        self.assertTrue(result['gaps'])
        self.assertIn('待核', thesis.summary(result))
        self.assertNotEqual(thesis.summary(result), thesis.summary(self.initial))
