from pathlib import Path
from datetime import date, timedelta
import json
import re
import shutil
import tempfile
import unittest

from scripts.investment_framework_governance import check, FILES, ROOT, STRATEGY_SCOPE
from scripts.stock_framework_bundle import AI_SUPPLEMENT, PIPELINE_SUPPLEMENT, BUNDLE, STRATEGY_BUNDLE, sync


class InvestmentGovernanceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "framework").mkdir()
        for name in BUNDLE:
            shutil.copyfile(ROOT / "framework" / name, self.root / "framework" / name)

    def replace(self, name, old, new):
        path = self.root / "framework" / name
        text = path.read_text()
        self.assertIn(old, text)
        path.write_text(text.replace(old, new, 1))

    def test_current_pair_has_complete_structure(self):
        self.assertEqual(check(self.root)["status"], "passed")

    def test_cash_requires_signed_pair_and_matching_shared_scope(self):
        marker = "<!-- stock-t1-cash: v1 -->"
        for name in FILES:
            path = self.root / "framework" / name
            original = path.read_text()
            for wrong in ("", marker + "\n" + marker, marker.replace("v1", "v2")):
                path.write_text(original.replace(marker, wrong))
                with self.assertRaisesRegex(ValueError, "T1 cash marker"):
                    check(self.root)
            path.write_text(original)
        self.replace("stock_research_common.md", "stock-common-v15", "stock-common-v14")
        sync(self.root)
        with self.assertRaisesRegex(ValueError, "matching ordinary"):
            check(self.root)

    def test_claims_require_both_editions(self):
        marker = "<!-- stock-t1-claims: v1 -->"
        for name in FILES:
            path = self.root / "framework" / name
            original = path.read_text()
            for wrong in ("", marker + "\n" + marker, marker.replace("v1", "v2")):
                path.write_text(original.replace(marker, wrong))
                with self.assertRaisesRegex(ValueError, "T1 claims marker"):
                    check(self.root)
            path.write_text(original)

    def test_numeric_review_must_match_both_editions(self):
        marker = "<!-- stock-numeric-review: v1 -->"
        for name in FILES:
            path = self.root / "framework" / name
            original = path.read_text()
            for wrong in ("", marker + "\n" + marker, marker.replace("v1", "v2")):
                path.write_text(original.replace(marker, wrong))
                with self.assertRaisesRegex(ValueError, "numeric review marker"):
                    check(self.root)
            path.write_text(original)

    def test_holding_delivery_requires_the_same_marker_in_both_editions(self):
        self.replace(FILES[1], '<!-- stock-holding-disposition: v1 -->', '')
        with self.assertRaisesRegex(ValueError, 'holding disposition'):
            check(self.root)

    def test_both_editions_must_bind_the_same_preflight(self):
        marker = "<!-- stock-delivery-preflight: v1 -->"
        for name in FILES:
            path = self.root / "framework" / name
            original = path.read_text()
            for wrong in ("", marker + "\n" + marker, marker.replace("v1", "v2")):
                path.write_text(original.replace(marker, wrong))
                with self.assertRaisesRegex(ValueError, "delivery preflight marker"):
                    check(self.root)
            path.write_text(original)

    def test_d5_stage_marker_is_part_of_both_editions(self):
        marker = "<!-- d5-instance-stage: v1 -->"
        self.replace(FILES[1], marker, marker + "\n" + marker)
        with self.assertRaisesRegex(ValueError, "D5 stage marker"):
            check(self.root)
        self.replace(FILES[1], marker + "\n" + marker, "")
        with self.assertRaisesRegex(ValueError, "D5 stage marker"):
            check(self.root)
        self.replace(FILES[0], marker, "")
        with self.assertRaisesRegex(ValueError, "D5 stage marker"):
            check(self.root)

    def test_missing_and_duplicate_rule_definition_are_rejected(self):
        self.replace(FILES[1], "- **R21 ", "- **R20 ")
        with self.assertRaisesRegex(ValueError, "definitions"):
            check(self.root)

    def test_undefined_reference_is_rejected(self):
        path = self.root / "framework" / FILES[1]
        path.write_text(path.read_text() + "\n[R99]\n")
        with self.assertRaisesRegex(ValueError, "Undefined"):
            check(self.root)

    def test_new_rule_cannot_be_missing_duplicated_or_renumbered(self):
        path = self.root / "framework" / FILES[1]
        original = path.read_text()
        for replacement in ("- **ETF ", "- **R21 ", "- **R23 "):
            with self.subTest(replacement=replacement):
                path.write_text(original.replace("- **R22 ", replacement, 1))
                with self.assertRaisesRegex(ValueError, "definitions"):
                    check(self.root)
        path.write_text(original + "\n- **R22 duplicate**\n")
        with self.assertRaisesRegex(ValueError, "definitions"):
            check(self.root)

    def test_only_one_copy_refreshing_state_is_rejected(self):
        text = (self.root / "framework" / FILES[0]).read_text()
        block = re.search(r"<!-- investment-state:start -->\s*```json\s*(.*?)\s*```", text, re.S)
        old_day = json.loads(block[1])["as_of"]
        new_day = (date.fromisoformat(old_day) + timedelta(days=1)).isoformat()
        self.replace(FILES[0], f'"as_of": "{old_day}"', f'"as_of": "{new_day}"')
        with self.assertRaisesRegex(ValueError, "observation snapshots differ"):
            check(self.root)

    def test_state_block_cannot_hide_a_rule_field(self):
        self.replace(FILES[0], '"schema": "investment-state/v1"',
                     '"schema": "investment-state/v1", "threshold": 123')
        with self.assertRaises(ValueError):
            check(self.root)

    def test_migrated_rule_cannot_be_reactivated_by_a_compact_reference(self):
        path = self.root / "framework" / FILES[1]
        path.write_text(path.read_text() + "\n稳态现金流依赖[R9]放行。\n")
        with self.assertRaisesRegex(ValueError, "active compact reference"):
            check(self.root)

    def test_scope_and_migration_destination_cannot_silently_disappear(self):
        self.replace(FILES[0], STRATEGY_SCOPE, "")
        with self.assertRaisesRegex(ValueError, "Strategy scope"):
            check(self.root)

    def test_missing_migrated_model_is_rejected_even_after_hash_sync(self):
        self.replace("dividend_framework.md", "### HD4A ", "### Archived model ")
        sync(self.root)
        with self.assertRaisesRegex(ValueError, "HD4A"):
            check(self.root)

    def test_legacy_six_file_bundle_keeps_its_original_scope(self):
        # snapshot/v2 already existed before R9's full migration.
        frozen = ROOT / "research/investment/weekly/2026-11-17/evidence/investment-2026-11-17-handoff-r2-methods"
        for name in STRATEGY_BUNDLE:
            shutil.copyfile(frozen / name, self.root / "framework" / name)
        self.assertEqual(check(self.root)["strategy_scope"], "legacy")

    def test_ai_supplement_must_be_reachable_from_both_editions(self):
        self.replace(FILES[1], f"]({AI_SUPPLEMENT})", "（已移除）")
        with self.assertRaisesRegex(ValueError, "ai_business_supplement"):
            check(self.root)

    def test_pipeline_entry_keeps_the_same_trigger_in_both_editions(self):
        self.replace(FILES[1], "仅当少数核心管线的成败会明显改变公司整体估值时", "凡医药公司")
        with self.assertRaisesRegex(ValueError, PIPELINE_SUPPLEMENT):
            check(self.root)


if __name__ == "__main__":
    unittest.main()
