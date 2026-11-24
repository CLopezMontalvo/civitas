export type JurisdictionLevel = 'STATE' | 'AUTONOMOUS_COMMUNITY' | 'MUNICIPALITY';
export type TaxpayerProfile = 'EMPLOYEE' | 'SELF_EMPLOYED' | 'PENSIONER' | 'STUDENT_UNEMPLOYED';
export type ContractType = 'INDEFINITE' | 'TEMPORARY';
export type FuelType = 'GASOLINE' | 'DIESEL';

export interface SourceReference {
  code: string;
  title: string;
  legal_citation: string;
  official_url: string;
  publisher: string;
  fiscal_year: string;
}

export interface JurisdictionNode {
  code: string;
  ine_code?: string | null;
  name: string;
  level: JurisdictionLevel;
  governing_body: string;
  fiscal_year: string;
  population?: number | null;
  source_reference: SourceReference;
  children: JurisdictionNode[];
}

export interface IvtmOption {
  bracket_code: string;
  display_label: string;
  fixed_annual_quota_eur: number;
}

export interface JurisdictionDefaults {
  municipality_code: string;
  autonomous_community_code: string;
  taxpayer_profile: TaxpayerProfile;
  fiscal_year: string;
  consumption_defaults: {
    annual_spend_vat_general_eur: number;
    annual_spend_vat_reduced_eur: number;
    annual_spend_vat_super_reduced_eur: number;
    annual_fuel_liters: number;
    fuel_type: FuelType;
    annual_electricity_bill_eur: number;
    annual_alcohol_tobacco_spend_eur: number;
    governing_body: string;
    source_reference: SourceReference;
  };
  municipal_defaults: {
    default_cadastral_value_eur: number;
    ibi_rate_pct: number;
    default_vehicle_cvf_bracket: string;
    ivtm_options: IvtmOption[];
    governing_body: string;
    source_reference: SourceReference;
  };
}

export interface ConsumptionInput {
  annual_spend_vat_general_eur: number;
  annual_spend_vat_reduced_eur: number;
  annual_spend_vat_super_reduced_eur: number;
  annual_fuel_liters: number;
  fuel_type: FuelType;
  annual_electricity_bill_eur: number;
  annual_alcohol_tobacco_spend_eur: number;
}

export interface SimulationRequest {
  municipality_code: string;
  taxpayer_profile: TaxpayerProfile;
  gross_annual_income_eur: number;
  deductible_activity_expenses_eur: number;
  contract_type: ContractType;
  age: number;
  dependents_count: number;
  dependents_under_3: number;
  has_property: boolean;
  cadastral_value_eur: number | null;
  vehicle_cvf_bracket: string;
  consumption: ConsumptionInput;
}

export interface TaxLineItem {
  code: string;
  label: string;
  amount_eur: number;
  administrative_level: JurisdictionLevel;
  governing_body: string;
  fiscal_year: string;
  source_reference: SourceReference;
}

export interface CofogAllocationRow {
  administrative_level: JurisdictionLevel;
  jurisdiction_name: string;
  cofog_code: string;
  category_name: string;
  share_pct: number;
  allocated_eur: number;
  description: string;
  governing_body: string;
  fiscal_year: string;
  source_reference: SourceReference;
}

export interface TangibleUnit {
  service_code: string;
  service_name: string;
  administrative_level: JurisdictionLevel;
  cofog_code: string;
  allocated_pool_eur: number;
  public_unit_cost_eur: number;
  units_financed: number;
  equivalent_months?: number | null;
  unit_label: string;
  civic_badge_code: string;
  governing_body: string;
  fiscal_year: string;
  source_reference: SourceReference;
}

export interface CivicBadge {
  code: string;
  title: string;
  description: string;
  icon: string;
  threshold_eur: number;
  allocated_eur: number;
  unlocked: boolean;
  progress_pct: number;
  is_top_impact: boolean;
}

export interface SimulationResponse {
  fiscal_year: string;
  taxpayer_profile: TaxpayerProfile;
  state_jurisdiction: JurisdictionNode;
  autonomous_jurisdiction: JurisdictionNode;
  municipality_jurisdiction: JurisdictionNode;
  irpf: {
    taxable_base_eur: number;
    personal_family_minimum_eur: number;
    work_reduction_applied_eur: number;
    deductible_expenses_applied_eur: number;
    state_irpf_eur: number;
    autonomous_irpf_eur: number;
    total_irpf_eur: number;
    effective_irpf_rate_pct: number;
    rdl_2_2026_relief_note?: string | null;
  };
  social_security: Record<string, unknown>;
  total_social_security_eur: number;
  indirect_taxes: Record<string, number>;
  municipal_taxes: Record<string, number | string>;
  tier_distribution: {
    state_eur: number;
    autonomous_eur: number;
    municipal_eur: number;
    total_taxes_eur: number;
    effective_total_rate_pct: number;
  };
  line_items: TaxLineItem[];
  tangible_impact: {
    cofog_breakdown: {
      state: CofogAllocationRow[];
      autonomous_community: CofogAllocationRow[];
      municipality: CofogAllocationRow[];
    };
    tangible_units: TangibleUnit[];
    civic_badges: CivicBadge[];
    unlocked_badge_codes: string[];
  };
}

export interface FamilyUsage {
  primary_care_visits_per_year: number;
  er_visits_per_year: number;
  hospital_days_per_year: number;
  school_children_count: number;
  household_members_municipal_services: number;
  uses_public_transport_and_roads: boolean;
}

export interface InverseSimulationRequest {
  municipality_code: string;
  total_taxes_paid_eur: number;
  family_usage: FamilyUsage;
}

export interface InverseLineItem {
  service_code: string;
  service_name: string;
  quantity: number;
  unit_label: string;
  private_unit_cost_eur: number;
  private_total_eur: number;
  public_unit_cost_eur: number;
  public_equivalent_eur: number;
  explanation: string;
  governing_body: string;
  fiscal_year: string;
  source_reference: SourceReference;
}

export interface InverseSimulationResponse {
  total_taxes_paid_eur: number;
  private_market_total_eur: number;
  public_cost_equivalent_eur: number;
  net_household_balance_eur: number;
  private_to_tax_ratio: number | null;
  verdict_summary: string;
  line_items: InverseLineItem[];
}

export interface TaxPolicyChange {
  code: string;
  title: string;
  affected_tax: string;
  legal_instrument: string;
  change_description: string;
  empirical_justification: string;
  impact_category: string;
  governing_body: string;
  fiscal_year: string;
  source_reference: SourceReference;
}

export interface AuthTokenResponse {
  access_token: string;
  token_type: string;
  email: string;
}

export interface SavedSimulationRecord {
  id: string;
  municipality_id: string;
  fiscal_year: string;
  taxpayer_profile: string;
  input_payload: SimulationRequest;
  result_payload: SimulationResponse;
  unlocked_badges: { code: string }[];
  created_at: string;
}

export interface PostpartumGapNote {
  title: string;
  description: string;
}

export interface HealthLifeEpisode {
  id: string;
  title: string;
  category: string;
  clinical_code: string;
  stay_days: number;
  public_cost_eur: number;
  private_market_cost_eur: number;
  short_description: string;
  clinical_details: string[];
  postpartum_gap_note?: PostpartumGapNote | null;
  badge_icon: string;
  governing_body: string;
  fiscal_year: string;
  source_reference: SourceReference;
}
