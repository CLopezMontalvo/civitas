"""Unit tests for all 4 pilot municipalities, indirect taxes (Ley 22/2009), and source traceability."""

import sys
from decimal import Decimal
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.seeds.catalog_queries import build_catalog_context, get_catalog_policy_changes
from app.services.tax_engine.indirect_tax_calculator import calculate_indirect_taxes
from app.services.tax_engine.municipal_calculator import calculate_municipal_taxes
from app.services.tax_engine.orchestrator import run_full_tax_simulation


class TestMunicipalAndIndirectTaxes(unittest.TestCase):
    def test_four_pilot_municipalities_ibi_and_ivtm(self) -> None:
        """Palma (0.445%), Inca (0.610%), Granada (0.653%) and Atarfe (0.620%) calculate accurately."""
        expected_rates = {
            "ES-IB-PALMA": (Decimal("0.4450"), Decimal("445.00")),
            "ES-IB-INCA": (Decimal("0.6100"), Decimal("610.00")),
            "ES-AN-GRANADA": (Decimal("0.6530"), Decimal("653.00")),
            "ES-AN-ATARFE": (Decimal("0.6200"), Decimal("620.00")),
        }
        for mun_code, (exp_rate, exp_ibi) in expected_rates.items():
            ctx = build_catalog_context(mun_code)
            mun_res = calculate_municipal_taxes(
                cadastral_value_eur=Decimal("100000.00"),
                has_property=True,
                vehicle_cvf_bracket="CVF_8_11_99",
                municipal_ordinances=ctx["municipal_ordinances"],
            )
            self.assertEqual(mun_res["ibi_rate_pct"], exp_rate)
            self.assertEqual(mun_res["ibi_eur"], exp_ibi)
            self.assertGreater(mun_res["ivtm_eur"], Decimal("0.00"))
            self.assertEqual(mun_res["total_municipal_eur"], exp_ibi + mun_res["ivtm_eur"])

    def test_vat_50_50_and_electricity_100_ccaa_cession(self) -> None:
        """VAT splits 50/50 State/CCAA; Electricity excise (5.11269632%) goes 100% to CCAA."""
        ctx = build_catalog_context("ES-IB-PALMA")
        res = calculate_indirect_taxes(
            consumption={
                "annual_spend_vat_general_eur": Decimal("12100.00"),  # exact VAT = 2100.00
                "annual_spend_vat_reduced_eur": Decimal("0.00"),
                "annual_spend_vat_super_reduced_eur": Decimal("0.00"),
                "annual_fuel_liters": Decimal("0.00"),
                "fuel_type": "GASOLINE",
                "annual_electricity_bill_eur": Decimal("1210.00"),   # net = 1000.00 -> excise = 51.13
                "annual_alcohol_tobacco_spend_eur": Decimal("0.00"),
            },
            indirect_tax_configs=ctx["indirect_tax_configs"],
        )
        self.assertEqual(res["vat_general_21_eur"], Decimal("2100.00"))
        self.assertEqual(res["excise_electricity_eur"], Decimal("51.13"))
        self.assertEqual(res["state_indirect_eur"], Decimal("1050.00"))
        self.assertEqual(res["autonomous_indirect_eur"], Decimal("1101.13"))

    def test_full_simulation_has_governing_body_and_source_references(self) -> None:
        """Every line item in full simulation carries governing_body, fiscal_year and source_reference."""
        for mun_code in ("ES-IB-PALMA", "ES-IB-INCA", "ES-AN-GRANADA", "ES-AN-ATARFE"):
            ctx = build_catalog_context(mun_code)
            payload = {
                "municipality_code": mun_code,
                "taxpayer_profile": "STUDENT_UNEMPLOYED",
                "gross_annual_income_eur": "0.00",
                "has_property": False,
                "vehicle_cvf_bracket": "NONE",
                "consumption": {
                    "annual_spend_vat_general_eur": "3200.00",
                    "annual_spend_vat_reduced_eur": "2500.00",
                    "annual_spend_vat_super_reduced_eur": "1700.00",
                    "annual_fuel_liters": "150.00",
                    "fuel_type": "GASOLINE",
                    "annual_electricity_bill_eur": "460.00",
                    "annual_alcohol_tobacco_spend_eur": "200.00",
                },
            }
            sim = run_full_tax_simulation(payload, ctx)
            # Even with 0 income, student/unemployed proves real fiscal contribution via VAT + IIEE
            self.assertGreater(sim["tier_distribution"]["total_taxes_eur"], Decimal("500.00"))
            self.assertEqual(sim["fiscal_year"], "2025/2026")
            for item in sim["line_items"]:
                self.assertTrue(item["governing_body"])
                self.assertEqual(item["fiscal_year"], "2025/2026")
                self.assertIn("official_url", item["source_reference"])
                self.assertTrue(item["source_reference"]["legal_citation"])

    def test_policy_changes_match_fiscal_seed_spec(self) -> None:
        """All 4 empirical tax policy changes (RDL 16/2025, RDL 2/2026, PNIEC, Vivienda) are seeded."""
        changes = get_catalog_policy_changes()
        self.assertEqual(len(changes), 4)
        codes = {c["code"] for c in changes}
        self.assertEqual(
            codes,
            {
                "RDL-16-2025-CLIMA",
                "RDL-2-2026-RENTAS-BAJAS",
                "PRORROGA-2026-PNIEC",
                "LEY-12-2023-ALQUILER",
            },
        )


if __name__ == "__main__":
    unittest.main()
