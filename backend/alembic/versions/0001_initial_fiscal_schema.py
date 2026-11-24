"""Initial CIVITAS PostgreSQL 16 fiscal and transparency schema.

Revision ID: 0001_initial
Revises:
Create Date: 2026-11-20 00:00:00.000000
"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    jurisdiction_level_enum = postgresql.ENUM(
        "STATE",
        "AUTONOMOUS_COMMUNITY",
        "MUNICIPALITY",
        name="jurisdiction_level",
        create_type=False,
    )
    jurisdiction_level_enum.create(op.get_bind(), checkfirst=True)

    op.create_table(
        "source_references",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("code", sa.String(80), nullable=False, unique=True),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("legal_citation", sa.Text(), nullable=False),
        sa.Column("official_url", sa.String(500), nullable=False),
        sa.Column("publisher", sa.String(180), nullable=False),
        sa.Column("fiscal_year", sa.String(15), nullable=False, server_default="2025/2026"),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("NOW()"),
        ),
    )
    op.create_index("ix_source_references_code", "source_references", ["code"], unique=True)

    op.create_table(
        "jurisdictions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "parent_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("jurisdictions.id", ondelete="RESTRICT"),
            nullable=True,
        ),
        sa.Column("code", sa.String(32), nullable=False, unique=True),
        sa.Column("ine_code", sa.String(10), nullable=True),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("level", jurisdiction_level_enum, nullable=False),
        sa.Column("governing_body", sa.String(255), nullable=False),
        sa.Column("fiscal_year", sa.String(15), nullable=False, server_default="2025/2026"),
        sa.Column("population", sa.Integer(), nullable=True),
        sa.Column(
            "source_reference_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("source_references.id"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "(level = 'STATE' AND parent_id IS NULL) OR "
            "(level IN ('AUTONOMOUS_COMMUNITY', 'MUNICIPALITY') AND parent_id IS NOT NULL)",
            name="chk_hierarchy_root",
        ),
    )
    op.create_index("ix_jurisdictions_code", "jurisdictions", ["code"], unique=True)

    op.create_table(
        "irpf_brackets",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "jurisdiction_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("jurisdictions.id"),
            nullable=False,
        ),
        sa.Column("bracket_order", sa.SmallInteger(), nullable=False),
        sa.Column("min_amount", sa.Numeric(12, 2), nullable=False),
        sa.Column("max_amount", sa.Numeric(12, 2), nullable=True),
        sa.Column("marginal_rate", sa.Numeric(5, 2), nullable=False),
        sa.Column("governing_body", sa.String(255), nullable=False),
        sa.Column("fiscal_year", sa.String(15), nullable=False, server_default="2025/2026"),
        sa.Column(
            "source_reference_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("source_references.id"),
            nullable=False,
        ),
        sa.UniqueConstraint("jurisdiction_id", "fiscal_year", "bracket_order", name="uq_irpf_bracket"),
    )
    op.create_index("ix_irpf_brackets_jurisdiction_id", "irpf_brackets", ["jurisdiction_id"])

    op.create_table(
        "irpf_parameters",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "jurisdiction_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("jurisdictions.id"),
            nullable=False,
        ),
        sa.Column("parameter_key", sa.String(80), nullable=False),
        sa.Column("parameter_value", sa.Numeric(12, 2), nullable=False),
        sa.Column(
            "rule_metadata",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
            server_default=sa.text("'{}'::jsonb"),
        ),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("governing_body", sa.String(255), nullable=False),
        sa.Column("fiscal_year", sa.String(15), nullable=False, server_default="2025/2026"),
        sa.Column(
            "source_reference_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("source_references.id"),
            nullable=False,
        ),
        sa.UniqueConstraint("jurisdiction_id", "fiscal_year", "parameter_key", name="uq_irpf_param"),
    )
    op.create_index("ix_irpf_parameters_jurisdiction_id", "irpf_parameters", ["jurisdiction_id"])

    op.create_table(
        "social_security_rates",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "jurisdiction_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("jurisdictions.id"),
            nullable=False,
        ),
        sa.Column("contract_type", sa.String(30), nullable=False),
        sa.Column("common_contingencies_worker_pct", sa.Numeric(5, 2), nullable=False),
        sa.Column("unemployment_worker_pct", sa.Numeric(5, 2), nullable=False),
        sa.Column("professional_training_worker_pct", sa.Numeric(5, 2), nullable=False),
        sa.Column("mei_worker_pct", sa.Numeric(5, 2), nullable=False),
        sa.Column("min_monthly_base_eur", sa.Numeric(10, 2), nullable=False),
        sa.Column("max_monthly_base_eur", sa.Numeric(10, 2), nullable=False),
        sa.Column("governing_body", sa.String(255), nullable=False),
        sa.Column("fiscal_year", sa.String(15), nullable=False, server_default="2025/2026"),
        sa.Column(
            "source_reference_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("source_references.id"),
            nullable=False,
        ),
        sa.UniqueConstraint("jurisdiction_id", "fiscal_year", "contract_type", name="uq_ss_rate"),
    )

    op.create_table(
        "reta_brackets",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "jurisdiction_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("jurisdictions.id"),
            nullable=False,
        ),
        sa.Column("bracket_number", sa.SmallInteger(), nullable=False),
        sa.Column("table_type", sa.String(20), nullable=False),
        sa.Column("min_monthly_net_income", sa.Numeric(10, 2), nullable=False),
        sa.Column("max_monthly_net_income", sa.Numeric(10, 2), nullable=True),
        sa.Column("min_contribution_base", sa.Numeric(10, 2), nullable=False),
        sa.Column("max_contribution_base", sa.Numeric(10, 2), nullable=False),
        sa.Column("contribution_rate_pct", sa.Numeric(5, 2), nullable=False),
        sa.Column("min_monthly_quota_eur", sa.Numeric(10, 2), nullable=False),
        sa.Column("governing_body", sa.String(255), nullable=False),
        sa.Column("fiscal_year", sa.String(15), nullable=False, server_default="2025/2026"),
        sa.Column(
            "source_reference_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("source_references.id"),
            nullable=False,
        ),
        sa.CheckConstraint("bracket_number BETWEEN 1 AND 15", name="chk_reta_bracket_1_15"),
        sa.UniqueConstraint("jurisdiction_id", "fiscal_year", "bracket_number", name="uq_reta_bracket"),
    )

    op.create_table(
        "indirect_taxes",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "jurisdiction_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("jurisdictions.id"),
            nullable=False,
        ),
        sa.Column("tax_code", sa.String(50), nullable=False, unique=True),
        sa.Column("tax_category", sa.String(30), nullable=False),
        sa.Column("display_name", sa.String(150), nullable=False),
        sa.Column("calculation_method", sa.String(30), nullable=False),
        sa.Column("rate_value", sa.Numeric(12, 8), nullable=False),
        sa.Column("state_share_pct", sa.Numeric(5, 2), nullable=False),
        sa.Column("autonomous_share_pct", sa.Numeric(5, 2), nullable=False),
        sa.Column("governing_body", sa.String(255), nullable=False),
        sa.Column("fiscal_year", sa.String(15), nullable=False, server_default="2025/2026"),
        sa.Column(
            "source_reference_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("source_references.id"),
            nullable=False,
        ),
        sa.CheckConstraint("state_share_pct + autonomous_share_pct = 100.00", name="chk_shares_sum_100"),
    )
    op.create_index("ix_indirect_taxes_tax_code", "indirect_taxes", ["tax_code"], unique=True)

    op.create_table(
        "municipal_ordinances",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "jurisdiction_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("jurisdictions.id"),
            nullable=False,
        ),
        sa.Column("tax_type", sa.String(30), nullable=False),
        sa.Column("bracket_code", sa.String(40), nullable=False),
        sa.Column("display_label", sa.String(150), nullable=False),
        sa.Column("tax_rate_pct", sa.Numeric(6, 4), nullable=True),
        sa.Column("fixed_annual_quota_eur", sa.Numeric(10, 2), nullable=True),
        sa.Column("default_reference_base_eur", sa.Numeric(12, 2), nullable=True),
        sa.Column("governing_body", sa.String(255), nullable=False),
        sa.Column("fiscal_year", sa.String(15), nullable=False, server_default="2025/2026"),
        sa.Column(
            "source_reference_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("source_references.id"),
            nullable=False,
        ),
        sa.UniqueConstraint(
            "jurisdiction_id", "fiscal_year", "tax_type", "bracket_code", name="uq_municipal_ordinance"
        ),
    )
    op.create_index(
        "ix_municipal_ordinances_jurisdiction_id", "municipal_ordinances", ["jurisdiction_id"]
    )

    op.create_table(
        "ine_consumption_baselines",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "jurisdiction_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("jurisdictions.id"),
            nullable=False,
        ),
        sa.Column("taxpayer_profile", sa.String(40), nullable=False),
        sa.Column("annual_spend_vat_general_eur", sa.Numeric(10, 2), nullable=False),
        sa.Column("annual_spend_vat_reduced_eur", sa.Numeric(10, 2), nullable=False),
        sa.Column("annual_spend_vat_super_reduced_eur", sa.Numeric(10, 2), nullable=False),
        sa.Column("annual_fuel_liters", sa.Numeric(10, 2), nullable=False),
        sa.Column("annual_electricity_bill_eur", sa.Numeric(10, 2), nullable=False),
        sa.Column("annual_alcohol_tobacco_spend_eur", sa.Numeric(10, 2), nullable=False),
        sa.Column("governing_body", sa.String(255), nullable=False),
        sa.Column("fiscal_year", sa.String(15), nullable=False, server_default="2025/2026"),
        sa.Column(
            "source_reference_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("source_references.id"),
            nullable=False,
        ),
        sa.UniqueConstraint(
            "jurisdiction_id", "fiscal_year", "taxpayer_profile", name="uq_ine_consumption_baseline"
        ),
    )

    op.create_table(
        "tax_policy_changes",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "jurisdiction_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("jurisdictions.id"),
            nullable=False,
        ),
        sa.Column("code", sa.String(60), nullable=False, unique=True),
        sa.Column("title", sa.String(220), nullable=False),
        sa.Column("affected_tax", sa.String(100), nullable=False),
        sa.Column("legal_instrument", sa.String(150), nullable=False),
        sa.Column("change_description", sa.Text(), nullable=False),
        sa.Column("empirical_justification", sa.Text(), nullable=False),
        sa.Column("impact_category", sa.String(50), nullable=False),
        sa.Column("governing_body", sa.String(255), nullable=False),
        sa.Column("fiscal_year", sa.String(15), nullable=False, server_default="2025/2026"),
        sa.Column(
            "source_reference_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("source_references.id"),
            nullable=False,
        ),
    )
    op.create_index("ix_tax_policy_changes_jurisdiction_id", "tax_policy_changes", ["jurisdiction_id"])

    op.create_table(
        "budget_allocations",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "jurisdiction_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("jurisdictions.id"),
            nullable=False,
        ),
        sa.Column("cofog_code", sa.String(10), nullable=False),
        sa.Column("category_name", sa.String(150), nullable=False),
        sa.Column("share_pct", sa.Numeric(5, 2), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("governing_body", sa.String(255), nullable=False),
        sa.Column("fiscal_year", sa.String(15), nullable=False, server_default="2025/2026"),
        sa.Column(
            "source_reference_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("source_references.id"),
            nullable=False,
        ),
        sa.UniqueConstraint("jurisdiction_id", "fiscal_year", "cofog_code", name="uq_budget_cofog"),
    )
    op.create_index("ix_budget_allocations_jurisdiction_id", "budget_allocations", ["jurisdiction_id"])

    op.create_table(
        "public_service_unit_costs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "jurisdiction_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("jurisdictions.id"),
            nullable=False,
        ),
        sa.Column("service_code", sa.String(60), nullable=False, unique=True),
        sa.Column("service_name", sa.String(180), nullable=False),
        sa.Column("administrative_level", jurisdiction_level_enum, nullable=False),
        sa.Column("cofog_code", sa.String(10), nullable=False),
        sa.Column("unit_name_singular", sa.String(80), nullable=False),
        sa.Column("unit_name_plural", sa.String(80), nullable=False),
        sa.Column("public_unit_cost_eur", sa.Numeric(10, 2), nullable=False),
        sa.Column("private_market_unit_cost_eur", sa.Numeric(10, 2), nullable=False),
        sa.Column("private_market_explanation", sa.Text(), nullable=False),
        sa.Column("civic_badge_code", sa.String(50), nullable=False),
        sa.Column("civic_badge_title", sa.String(100), nullable=False),
        sa.Column("governing_body", sa.String(255), nullable=False),
        sa.Column("fiscal_year", sa.String(15), nullable=False, server_default="2025/2026"),
        sa.Column(
            "source_reference_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("source_references.id"),
            nullable=False,
        ),
    )
    op.create_index(
        "ix_public_service_unit_costs_jurisdiction_id",
        "public_service_unit_costs",
        ["jurisdiction_id"],
    )

    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column(
            "preferred_municipality_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("jurisdictions.id"),
            nullable=True,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("NOW()"),
        ),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    op.create_table(
        "saved_simulations",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "municipality_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("jurisdictions.id"),
            nullable=False,
        ),
        sa.Column("fiscal_year", sa.String(15), nullable=False, server_default="2025/2026"),
        sa.Column("taxpayer_profile", sa.String(40), nullable=False),
        sa.Column("input_payload", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("result_payload", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column(
            "unlocked_badges",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
            server_default=sa.text("'[]'::jsonb"),
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("NOW()"),
        ),
    )
    op.create_index("ix_saved_simulations_user_id", "saved_simulations", ["user_id"])

    op.create_table(
        "anonymous_aggregated_metrics",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "municipality_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("jurisdictions.id"),
            nullable=False,
        ),
        sa.Column("fiscal_year", sa.String(15), nullable=False, server_default="2025/2026"),
        sa.Column("taxpayer_profile", sa.String(40), nullable=False),
        sa.Column("income_bracket_label", sa.String(40), nullable=False),
        sa.Column("simulations_count", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("avg_total_tax_eur", sa.Numeric(12, 2), nullable=False),
        sa.Column("avg_effective_rate_pct", sa.Numeric(5, 2), nullable=False),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("NOW()"),
        ),
        sa.UniqueConstraint(
            "municipality_id",
            "fiscal_year",
            "taxpayer_profile",
            "income_bracket_label",
            name="uq_anon_metric",
        ),
    )


def downgrade() -> None:
    op.drop_table("anonymous_aggregated_metrics")
    op.drop_index("ix_saved_simulations_user_id", table_name="saved_simulations")
    op.drop_table("saved_simulations")
    op.drop_index("ix_users_email", table_name="users")
    op.drop_table("users")
    op.drop_index("ix_public_service_unit_costs_jurisdiction_id", table_name="public_service_unit_costs")
    op.drop_table("public_service_unit_costs")
    op.drop_index("ix_budget_allocations_jurisdiction_id", table_name="budget_allocations")
    op.drop_table("budget_allocations")
    op.drop_index("ix_tax_policy_changes_jurisdiction_id", table_name="tax_policy_changes")
    op.drop_table("tax_policy_changes")
    op.drop_table("ine_consumption_baselines")
    op.drop_index("ix_municipal_ordinances_jurisdiction_id", table_name="municipal_ordinances")
    op.drop_table("municipal_ordinances")
    op.drop_index("ix_indirect_taxes_tax_code", table_name="indirect_taxes")
    op.drop_table("indirect_taxes")
    op.drop_table("reta_brackets")
    op.drop_table("social_security_rates")
    op.drop_index("ix_irpf_parameters_jurisdiction_id", table_name="irpf_parameters")
    op.drop_table("irpf_parameters")
    op.drop_index("ix_irpf_brackets_jurisdiction_id", table_name="irpf_brackets")
    op.drop_table("irpf_brackets")
    op.drop_index("ix_jurisdictions_code", table_name="jurisdictions")
    op.drop_table("jurisdictions")
    op.drop_index("ix_source_references_code", table_name="source_references")
    op.drop_table("source_references")
    sa.Enum(name="jurisdiction_level").drop(op.get_bind(), checkfirst=True)
