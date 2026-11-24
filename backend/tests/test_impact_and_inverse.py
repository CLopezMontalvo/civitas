"""Unit tests for COFOG allocations, Tangible Impact gamification and Inverse Simulator."""

import sys
from decimal import Decimal
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.seeds.catalog_queries import (
    build_catalog_context,
    get_catalog_health_life_episodes,
    get_catalog_jurisdiction_tree,
)
from app.seeds.fiscal_catalog_2025_2026 import BUDGET_ALLOCATIONS, JURISDICTIONS
from app.services.impact_engine import build_tangible_impact
from app.services.inverse_engine import calculate_inverse_comparison
from app.services.tax_engine.orchestrator import run_full_tax_simulation


class TestImpactAndInverseEngines(unittest.TestCase):
    def test_all_jurisdictions_cofog_shares_sum_to_100(self) -> None:
        """COFOG budget allocations must sum to exactly 100.00% for every jurisdiction."""
        for jur in JURISDICTIONS:
            code = jur["code"]
            rows = [a for a in BUDGET_ALLOCATIONS if a["jurisdiction_code"] == code]
            total_pct = sum(a["share_pct"] for a in rows)
            self.assertEqual(total_pct, Decimal("100.00"), f"COFOG mismatch for {code}")

    def test_balears_and_andalucia_health_education_over_60_pct(self) -> None:
        """Illes Balears and Andalucía dedicate >60% of their budget to Health + Education."""
        for auto_code in ("ES-IB", "ES-AN"):
            rows = [a for a in BUDGET_ALLOCATIONS if a["jurisdiction_code"] == auto_code]
            health_edu = sum(a["share_pct"] for a in rows if a["cofog_code"] in ("07", "09"))
            self.assertGreaterEqual(health_edu, Decimal("60.00"))

    def test_tangible_impact_and_badges_for_employee(self) -> None:
        """Employee with 32.000 EUR unlocks civic badges and tangible public service units."""
        ctx = build_catalog_context("ES-AN-GRANADA")
        sim = run_full_tax_simulation(
            {
                "municipality_code": "ES-AN-GRANADA",
                "taxpayer_profile": "EMPLOYEE",
                "gross_annual_income_eur": "32000.00",
                "has_property": True,
                "vehicle_cvf_bracket": "CVF_12_15_99",
                "consumption": {
                    "annual_spend_vat_general_eur": "8500.00",
                    "annual_spend_vat_reduced_eur": "4800.00",
                    "annual_spend_vat_super_reduced_eur": "2200.00",
                    "annual_fuel_liters": "700.00",
                    "fuel_type": "DIESEL",
                    "annual_electricity_bill_eur": "800.00",
                    "annual_alcohol_tobacco_spend_eur": "350.00",
                },
            },
            ctx,
        )
        impact = build_tangible_impact(sim, ctx)
        self.assertIn("CONTRIBUYENTE_CONSCIENTE", impact["unlocked_badge_codes"])
        self.assertIn("PILAR_SANITARIO", impact["unlocked_badge_codes"])
        self.assertIn("SOSTEN_MUNICIPAL", impact["unlocked_badge_codes"])
        self.assertGreater(len(impact["tangible_units"]), 5)
        self.assertTrue(any(b["is_top_impact"] for b in impact["civic_badges"]))

    def test_inverse_simulator_household_comparison(self) -> None:
        """Inverse simulator computes private market equivalent vs. taxes paid with official sources."""
        ctx = build_catalog_context("ES-IB-INCA")
        inv = calculate_inverse_comparison(
            total_taxes_paid_eur=Decimal("6500.00"),
            municipality_code="ES-IB-INCA",
            family_usage={
                "primary_care_visits_per_year": 4,
                "er_visits_per_year": 1,
                "hospital_days_per_year": 1,
                "school_children_count": 1,
                "household_members_municipal_services": 2,
                "uses_public_transport_and_roads": True,
            },
            context=ctx,
        )
        # 4*95 + 1*380 + 1*1450 + 1*8900 + 2*920 + 1*920 = 13870.00 EUR
        self.assertEqual(inv["private_market_total_eur"], Decimal("13870.00"))
        self.assertEqual(inv["net_household_balance_eur"], Decimal("7370.00"))
        self.assertGreater(inv["private_to_tax_ratio"], 2.0)
        self.assertEqual(len(inv["line_items"]), 6)
        self.assertIn("6.500,00 €", inv["verdict_summary"])
        self.assertIn("13.870,00 €", inv["verdict_summary"])

    def test_jurisdiction_tree_hierarchy(self) -> None:
        """Root ES has Balears (Palma, Inca) and Andalucía (Granada, Atarfe)."""
        tree = get_catalog_jurisdiction_tree()
        self.assertEqual(tree["code"], "ES")
        self.assertEqual(len(tree["children"]), 2)
        mun_codes = {m["code"] for c in tree["children"] for m in c["children"]}
        self.assertEqual(
            mun_codes,
            {"ES-IB-PALMA", "ES-IB-INCA", "ES-AN-GRANADA", "ES-AN-ATARFE"},
        )

    def test_health_life_episodes_catalog_and_sources(self) -> None:
        """Health life episodes must contain childbirth, cancer, pneumonia and official RAE-CMBD citations."""
        episodes = get_catalog_health_life_episodes()
        self.assertGreaterEqual(len(episodes), 5)
        ep_ids = {e["id"] for e in episodes}
        self.assertIn("PARTO_PERINATAL", ep_ids)
        self.assertIn("ONCOLOGIA_MAMA_COLON", ep_ids)
        self.assertIn("NEUMONIA_GRAVE_INGRESO", ep_ids)
        self.assertIn("INFARTO_ANGIOPLASTIA_UCI", ep_ids)
        self.assertIn("TRAUMATOLOGIA_FRACTURA", ep_ids)

        parto = next(e for e in episodes if e["id"] == "PARTO_PERINATAL")
        self.assertIsNotNone(parto["postpartum_gap_note"])
        self.assertIn("posparto", parto["postpartum_gap_note"]["title"].lower())
        self.assertIn("suelo pélvico", parto["postpartum_gap_note"]["description"].lower())
        self.assertEqual(parto["source_reference"]["code"], "SNS-RAE-CMBD-GRD-2024-2025")
        self.assertIn("sanidad.gob.es", parto["source_reference"]["official_url"])

        for ep in episodes:
            self.assertGreater(ep["public_cost_eur"], Decimal("0.00"))
            self.assertGreater(ep["private_market_cost_eur"], ep["public_cost_eur"])
            self.assertIn("source_reference", ep)
            self.assertTrue(len(ep["clinical_details"]) >= 3)


if __name__ == "__main__":
    unittest.main()
