"""Unit tests for IRPF calculations across all 4 profiles, RDL 2/2026 relief, Balears & Andalucía."""

import sys
from decimal import Decimal
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.seeds.catalog_queries import build_catalog_context
from app.services.tax_engine.irpf_calculator import (
    calculate_art20_work_reduction,
    calculate_irpf,
    calculate_personal_and_family_minimum,
    calculate_progressive_quota,
)
from app.services.tax_engine.ss_calculator import calculate_employee_ss


class TestIrpfCalculator(unittest.TestCase):
    def setUp(self) -> None:
        self.palma_ctx = build_catalog_context("ES-IB-PALMA")
        self.granada_ctx = build_catalog_context("ES-AN-GRANADA")

    def test_smi_earner_rdl_2_2026_zero_irpf(self) -> None:
        """SMI earner (15.876 EUR) with RDL 2/2026 7.302 EUR reduction pays 0.00 EUR IRPF."""
        ss = calculate_employee_ss(
            Decimal("15876.00"), "INDEFINITE", self.palma_ctx["ss_rate_cfg"]["INDEFINITE"]
        )
        res = calculate_irpf(
            taxpayer_profile="EMPLOYEE",
            gross_annual_income=Decimal("15876.00"),
            deductible_activity_expenses=Decimal("0.00"),
            annual_ss_or_reta_eur=ss["annual_employee_ss_eur"],
            age=30,
            dependents_count=0,
            dependents_under_3=0,
            state_brackets=self.palma_ctx["state_irpf_brackets"],
            autonomous_brackets=self.palma_ctx["autonomous_irpf_brackets"],
            irpf_params=self.palma_ctx["irpf_params"],
        )
        self.assertEqual(res["work_reduction_applied_eur"], Decimal("7302.00"))
        self.assertEqual(res["total_irpf_eur"], Decimal("0.00"))
        self.assertIsNotNone(res["rdl_2_2026_relief_note"])

    def test_art20_linear_interpolation_between_thresholds(self) -> None:
        """Net work income between 14.852 EUR and 19.747,50 EUR receives proportional reduction."""
        param = self.palma_ctx["irpf_params"]["WORK_REDUCTION_RDL_2_2026"]
        mid = calculate_art20_work_reduction(Decimal("17300.00"), param)
        self.assertGreater(mid, Decimal("0.00"))
        self.assertLess(mid, Decimal("7302.00"))
        above = calculate_art20_work_reduction(Decimal("20000.00"), param)
        self.assertEqual(above, Decimal("0.00"))

    def test_employee_balears_vs_andalucia_scales(self) -> None:
        """Same 45.000 EUR employee produces different autonomous IRPF in Balears vs. Andalucía."""
        ss_ib = calculate_employee_ss(
            Decimal("45000.00"), "INDEFINITE", self.palma_ctx["ss_rate_cfg"]["INDEFINITE"]
        )
        res_ib = calculate_irpf(
            taxpayer_profile="EMPLOYEE",
            gross_annual_income=Decimal("45000.00"),
            deductible_activity_expenses=Decimal("0.00"),
            annual_ss_or_reta_eur=ss_ib["annual_employee_ss_eur"],
            age=40,
            dependents_count=1,
            dependents_under_3=0,
            state_brackets=self.palma_ctx["state_irpf_brackets"],
            autonomous_brackets=self.palma_ctx["autonomous_irpf_brackets"],
            irpf_params=self.palma_ctx["irpf_params"],
        )
        res_an = calculate_irpf(
            taxpayer_profile="EMPLOYEE",
            gross_annual_income=Decimal("45000.00"),
            deductible_activity_expenses=Decimal("0.00"),
            annual_ss_or_reta_eur=ss_ib["annual_employee_ss_eur"],
            age=40,
            dependents_count=1,
            dependents_under_3=0,
            state_brackets=self.granada_ctx["state_irpf_brackets"],
            autonomous_brackets=self.granada_ctx["autonomous_irpf_brackets"],
            irpf_params=self.granada_ctx["irpf_params"],
        )
        self.assertEqual(res_ib["state_irpf_eur"], res_an["state_irpf_eur"])
        self.assertNotEqual(res_ib["autonomous_irpf_eur"], res_an["autonomous_irpf_eur"])
        self.assertEqual(res_ib["personal_family_minimum_eur"], Decimal("7950.00"))

    def test_pensioner_age_minimums(self) -> None:
        """Pensioner >= 75 years receives 5.550 + 1.150 + 1.400 = 8.100 EUR personal minimum."""
        min_76 = calculate_personal_and_family_minimum(
            age=76,
            dependents_count=0,
            dependents_under_3=0,
            irpf_params=self.palma_ctx["irpf_params"],
        )
        self.assertEqual(min_76, Decimal("8100.00"))
        res = calculate_irpf(
            taxpayer_profile="PENSIONER",
            gross_annual_income=Decimal("24000.00"),
            deductible_activity_expenses=Decimal("0.00"),
            annual_ss_or_reta_eur=Decimal("0.00"),
            age=76,
            dependents_count=0,
            dependents_under_3=0,
            state_brackets=self.granada_ctx["state_irpf_brackets"],
            autonomous_brackets=self.granada_ctx["autonomous_irpf_brackets"],
            irpf_params=self.granada_ctx["irpf_params"],
        )
        self.assertGreater(res["total_irpf_eur"], Decimal("0.00"))
        self.assertEqual(res["deductible_expenses_applied_eur"], Decimal("2000.00"))

    def test_self_employed_hard_to_justify_cap(self) -> None:
        """Self-employed EDS applies 5% hard-to-justify expenses capped at 2.000 EUR/year."""
        res = calculate_irpf(
            taxpayer_profile="SELF_EMPLOYED",
            gross_annual_income=Decimal("80000.00"),
            deductible_activity_expenses=Decimal("10000.00"),
            annual_ss_or_reta_eur=Decimal("6526.32"),
            age=38,
            dependents_count=0,
            dependents_under_3=0,
            state_brackets=self.palma_ctx["state_irpf_brackets"],
            autonomous_brackets=self.palma_ctx["autonomous_irpf_brackets"],
            irpf_params=self.palma_ctx["irpf_params"],
        )
        # 5% of (80000 - 10000 - 6526.32 = 63473.68) = 3173.68 -> capped at 2000.00
        self.assertEqual(res["deductible_expenses_applied_eur"], Decimal("18526.32"))
        self.assertEqual(res["taxable_base_eur"], Decimal("61473.68"))

    def test_student_unemployed_zero_irpf(self) -> None:
        """Student/Unemployed profile returns 0.00 EUR IRPF and explanatory RDL 2/2026 note."""
        res = calculate_irpf(
            taxpayer_profile="STUDENT_UNEMPLOYED",
            gross_annual_income=Decimal("0.00"),
            deductible_activity_expenses=Decimal("0.00"),
            annual_ss_or_reta_eur=Decimal("0.00"),
            age=22,
            dependents_count=0,
            dependents_under_3=0,
            state_brackets=self.palma_ctx["state_irpf_brackets"],
            autonomous_brackets=self.palma_ctx["autonomous_irpf_brackets"],
            irpf_params=self.palma_ctx["irpf_params"],
        )
        self.assertEqual(res["total_irpf_eur"], Decimal("0.00"))
        self.assertIn("RDL 2/2026", res["rdl_2_2026_relief_note"])

    def test_state_progressive_quota_exact_bracket(self) -> None:
        """First 12.450 EUR at 9.50% yields exactly 1.182,75 EUR."""
        q = calculate_progressive_quota(Decimal("12450.00"), self.palma_ctx["state_irpf_brackets"])
        self.assertEqual(q, Decimal("1182.75"))

    def test_autonomous_minimum_override_support(self) -> None:
        """Autonomous personal minimum override changes only autonomous_irpf_eur per Ley 22/2009."""
        ss = calculate_employee_ss(
            Decimal("35000.00"), "INDEFINITE", self.palma_ctx["ss_rate_cfg"]["INDEFINITE"]
        )
        base_res = calculate_irpf(
            taxpayer_profile="EMPLOYEE",
            gross_annual_income=Decimal("35000.00"),
            deductible_activity_expenses=Decimal("0.00"),
            annual_ss_or_reta_eur=ss["annual_employee_ss_eur"],
            age=35,
            dependents_count=0,
            dependents_under_3=0,
            state_brackets=self.palma_ctx["state_irpf_brackets"],
            autonomous_brackets=self.palma_ctx["autonomous_irpf_brackets"],
            irpf_params=self.palma_ctx["irpf_params"],
        )
        override_params = {
            "PERSONAL_MIN_GENERAL": {**self.palma_ctx["irpf_params"]["PERSONAL_MIN_GENERAL"], "parameter_value": Decimal("6105.00")}
        }
        overridden_res = calculate_irpf(
            taxpayer_profile="EMPLOYEE",
            gross_annual_income=Decimal("35000.00"),
            deductible_activity_expenses=Decimal("0.00"),
            annual_ss_or_reta_eur=ss["annual_employee_ss_eur"],
            age=35,
            dependents_count=0,
            dependents_under_3=0,
            state_brackets=self.palma_ctx["state_irpf_brackets"],
            autonomous_brackets=self.palma_ctx["autonomous_irpf_brackets"],
            irpf_params=self.palma_ctx["irpf_params"],
            autonomous_irpf_params=override_params,
        )
        self.assertEqual(base_res["state_irpf_eur"], overridden_res["state_irpf_eur"])
        self.assertLess(overridden_res["autonomous_irpf_eur"], base_res["autonomous_irpf_eur"])


if __name__ == "__main__":
    unittest.main()
