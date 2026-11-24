"""Exports all SQLAlchemy 2.0 models so Alembic metadata discovers every table."""

from app.models.budget_impact import BudgetAllocation, PublicServiceUnitCost
from app.models.jurisdiction import Jurisdiction, JurisdictionLevel
from app.models.policy_change import TaxPolicyChange
from app.models.source_reference import SourceReference
from app.models.tax_parameters import (
    IndirectTax,
    IneConsumptionBaseline,
    IrpfBracket,
    IrpfParameter,
    MunicipalOrdinance,
    RetaBracket,
    SocialSecurityRate,
)
from app.models.user_simulation import AnonymousAggregatedMetric, SavedSimulation, User

__all__ = [
    "AnonymousAggregatedMetric",
    "BudgetAllocation",
    "IndirectTax",
    "IneConsumptionBaseline",
    "IrpfBracket",
    "IrpfParameter",
    "Jurisdiction",
    "JurisdictionLevel",
    "MunicipalOrdinance",
    "PublicServiceUnitCost",
    "RetaBracket",
    "SavedSimulation",
    "SocialSecurityRate",
    "SourceReference",
    "TaxPolicyChange",
    "User",
]
