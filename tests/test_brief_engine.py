import unittest

import brief_engine as be


class TestDealBriefCopilot(unittest.TestCase):
    def test_all_presets_build_cleanly(self) -> None:
        for key, preset in be.PRESETS.items():
            brief = be.build_brief(
                account=preset["account"],
                vertical=preset["vertical"],
                persona=preset["persona"],
                motion=preset["motion"],
                deal_usd=preset["deal_usd"],
                signals=preset["signals"],
            )
            self.assertEqual(len(brief["scenarios"]), 3)
            self.assertEqual(len(brief["discovery_questions"]), 5)
            self.assertEqual(len(brief["objections"]), 3)
            self.assertGreater(brief["scenarios"][2]["impact_aed"], brief["scenarios"][0]["impact_aed"])

    def test_custom_account_markdown(self) -> None:
        brief = be.build_brief(
            account="Gulf Logistics Co",
            vertical="logistics_qcommerce",
            persona="CIO",
            motion="cloud_data_platform",
            deal_usd=750_000,
            signals="Consolidating ERP data lakes; cutting warehouse latency; UAE data residency mandatory.",
        )
        md = be.render_markdown(brief)
        self.assertIn("Executive Deal Brief: Gulf Logistics Co", md)
        self.assertIn("AED", md)
        self.assertIn("30-60-90 Day Land-and-Expand Plan", md)
        self.assertEqual(len(brief["signal_themes"]), 3)


if __name__ == "__main__":
    unittest.main()
