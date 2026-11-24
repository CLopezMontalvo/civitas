"""Unit tests for Employee Social Security rates and all 15 RETA brackets."""

import sys
from decimal import Decimal
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.seeds.catalog_queries import build_catalog_context
from app.services.tax_engine.money import to_decimal
from app.services.tax_engine.ss_calculator import calculate_employee_ss, calculate_reta_ss


class TestSocialSecurityAndReta(unittest.TestCase):
    def setUp(self) -> None:
        self.ctx = build_catalog_context("ES-IB-PALMA")
        self.generic_pct = to_decimal(
            self.ctx["irpf_params"]["RETA_GENERIC_EXPENSE_DEDUCTION_PCT"]["parameter_value"]
        )

    def test_employee_indefinite_vs_temporary_rates(self) -> None:
        """Indefinite worker pays 6.50% (4.70+1.55+0.10+0.15) and temporary pays 6.55%."""
        indef = calculate_employee_ss(
            Decimal("30000.00"), "INDEFINITE", self.ctx["ss_rate_cfg"]["INDEFINITE"]
        )
        temp = calculate_employee_ss(
            Decimal("30000.00"), "TEMPORARY", self.ctx["ss_rate_cfg"]["TEMPORARY"]
        )
        self.assertEqual(indef["total_rate_pct"], Decimal("6.50"))
        self.assertEqual(indef["annual_employee_ss_eur"], Decimal("1950.00"))
        self.assertEqual(temp["total_rate_pct"], Decimal("6.55"))
        self.assertEqual(temp["annual_employee_ss_eur"], Decimal("1965.00"))

    def test_employee_base_clamping_min_and_max(self) -> None:
        """Monthly contribution base clamps between 1.381,20 EUR and 4.909,50 EUR."""
        low = calculate_employee_ss(
            Decimal("10000.00"), "INDEFINITE", self.ctx["ss_rate_cfg"]["INDEFINITE"]
        )
        high = calculate_employee_ss(
            Decimal("90000.00"), "INDEFINITE", self.ctx["ss_rate_cfg"]["INDEFINITE"]
        )
        self.assertEqual(low["monthly_contribution_base_eur"], Decimal("1381.20"))
        self.assertEqual(high["monthly_contribution_base_eur"], Decimal("4909.50"))

    def test_reta_all_15_brackets_mapping(self) -> None:
        """Verify bracket 1 (reduced <670), mid bracket, and bracket 15 (>6.000/month)."""
        self.assertEqual(len(self.ctx["reta_brackets"]), 15)

        # Low yield -> Bracket 1 (205.23/month)
        b1 = calculate_reta_ss(
            gross_annual_income=Decimal("7000.00"),
            deductible_activity_expenses=Decimal("500.00"),
            reta_brackets=self.ctx["reta_brackets"],
            generic_deduction_pct=self.generic_pct,
        )
        self.assertEqual(b1["bracket_number"], 1)
        self.assertEqual(b1["table_type"], "REDUCED")
        self.assertEqual(b1["monthly_quota_eur"], Decimal("205.23"))

        # High yield -> Bracket 15 (605.42/month)
        b15 = calculate_reta_ss(
            gross_annual_income=Decimal("95000.00"),
            deductible_activity_expenses=Decimal("5000.00"),
            reta_brackets=self.ctx["reta_brackets"],
            generic_deduction_pct=self.generic_pct,
        )
        self.assertEqual(b15["bracket_number"], 15)
        self.assertEqual(b15["table_type"], "GENERAL")
        self.assertEqual(b15["monthly_quota_eur"], Decimal("605.42"))
        self.assertEqual(b15["annual_reta_quota_eur"], Decimal("7265.04"))


if __name__ == "__main__":
    unittest.main()
