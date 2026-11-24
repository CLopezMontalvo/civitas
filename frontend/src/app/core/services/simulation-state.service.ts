import { Injectable, computed, effect, inject, signal } from '@angular/core';
import { Subject, debounceTime } from 'rxjs';
import {
  FamilyUsage,
  HealthLifeEpisode,
  InverseSimulationResponse,
  JurisdictionDefaults,
  JurisdictionNode,
  SavedSimulationRecord,
  SimulationRequest,
  SimulationResponse,
  TaxpayerProfile,
} from '../models/fiscal.models';
import { ApiService } from './api.service';

const STORAGE_KEY = 'civitas_anonymous_session_v1';

interface StoredSession {
  communityCode: string;
  input: SimulationRequest;
  result: SimulationResponse | null;
  familyUsage: FamilyUsage;
}

const DEFAULT_REQUEST: SimulationRequest = {
  municipality_code: 'ES-IB-PALMA',
  taxpayer_profile: 'EMPLOYEE',
  gross_annual_income_eur: 28000,
  deductible_activity_expenses_eur: 0,
  contract_type: 'INDEFINITE',
  age: 35,
  dependents_count: 0,
  dependents_under_3: 0,
  has_property: true,
  cadastral_value_eur: 85000,
  vehicle_cvf_bracket: 'CVF_8_11_99',
  consumption: {
    annual_spend_vat_general_eur: 9200,
    annual_spend_vat_reduced_eur: 5100,
    annual_spend_vat_super_reduced_eur: 2400,
    annual_fuel_liters: 680,
    fuel_type: 'GASOLINE',
    annual_electricity_bill_eur: 840,
    annual_alcohol_tobacco_spend_eur: 420,
  },
};

const DEFAULT_FAMILY_USAGE: FamilyUsage = {
  primary_care_visits_per_year: 4,
  er_visits_per_year: 1,
  hospital_days_per_year: 0,
  school_children_count: 1,
  household_members_municipal_services: 2,
  uses_public_transport_and_roads: true,
};

@Injectable({ providedIn: 'root' })
export class SimulationStateService {
  private readonly api = inject(ApiService);
  private readonly recalcTrigger$ = new Subject<void>();

  readonly jurisdictionTree = signal<JurisdictionNode | null>(null);
  readonly selectedCommunityCode = signal<string>('ES-IB');
  readonly simulationInput = signal<SimulationRequest>(DEFAULT_REQUEST);
  readonly activeDefaults = signal<JurisdictionDefaults | null>(null);
  readonly simulationResult = signal<SimulationResponse | null>(null);
  readonly familyUsage = signal<FamilyUsage>(DEFAULT_FAMILY_USAGE);
  readonly inverseResult = signal<InverseSimulationResponse | null>(null);
  readonly healthEpisodes = signal<HealthLifeEpisode[]>([]);
  readonly isLoadingEpisodes = signal<boolean>(false);
  readonly isCalculating = signal<boolean>(false);
  readonly errorMessage = signal<string | null>(null);

  readonly annualHealthTaxContributionEur = computed<number>(() => {
    const sim = this.simulationResult();
    if (!sim) {
      return 0;
    }
    const stateHealth =
      sim.tangible_impact?.cofog_breakdown?.state
        ?.filter((c) => c.cofog_code === '07')
        .reduce((acc, c) => acc + c.allocated_eur, 0) ?? 0;
    const autoHealth =
      sim.tangible_impact?.cofog_breakdown?.autonomous_community
        ?.filter((c) => c.cofog_code === '07')
        .reduce((acc, c) => acc + c.allocated_eur, 0) ?? 0;
    return stateHealth + autoHealth;
  });

  readonly autonomousCommunities = computed<JurisdictionNode[]>(() => {
    return this.jurisdictionTree()?.children ?? [];
  });

  readonly selectedCommunity = computed<JurisdictionNode | null>(() => {
    const code = this.selectedCommunityCode();
    return this.autonomousCommunities().find((c) => c.code === code) ?? null;
  });

  readonly availableMunicipalities = computed<JurisdictionNode[]>(() => {
    return this.selectedCommunity()?.children ?? [];
  });

  readonly selectedMunicipality = computed<JurisdictionNode | null>(() => {
    const munCode = this.simulationInput().municipality_code;
    return this.availableMunicipalities().find((m) => m.code === munCode) ?? null;
  });

  readonly totalTaxesEur = computed<number>(() => {
    return this.simulationResult()?.tier_distribution.total_taxes_eur ?? 0;
  });

  constructor() {
    this.restoreFromLocalStorage();

    this.recalcTrigger$.pipe(debounceTime(300)).subscribe(() => {
      this.runSimulation();
    });

    effect(() => {
      const snapshot: StoredSession = {
        communityCode: this.selectedCommunityCode(),
        input: this.simulationInput(),
        result: this.simulationResult(),
        familyUsage: this.familyUsage(),
      };
      try {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(snapshot));
      } catch {
        // Ignore storage quota exceptions
      }
    });
  }

  loadInitialTree(): void {
    if (this.jurisdictionTree()) {
      return;
    }
    this.api.getJurisdictionsTree().subscribe({
      next: (tree) => {
        this.jurisdictionTree.set(tree);
        const currentMun = this.simulationInput().municipality_code;
        const currentProfile = this.simulationInput().taxpayer_profile;
        this.loadDefaults(currentMun, currentProfile, false);
        if (!this.simulationResult()) {
          this.runSimulation();
        }
      },
      error: () => {
        this.errorMessage.set(
          'No se pudo conectar con la API de CIVITAS. Verifica que el backend esté activo.'
        );
      },
    });
  }

  selectCommunity(communityCode: string): void {
    this.selectedCommunityCode.set(communityCode);
    const community = this.autonomousCommunities().find((c) => c.code === communityCode);
    const firstMun = community?.children[0]?.code;
    if (firstMun) {
      this.selectMunicipality(firstMun);
    }
  }

  selectMunicipality(municipalityCode: string): void {
    const profile = this.simulationInput().taxpayer_profile;
    this.simulationInput.update((prev) => ({
      ...prev,
      municipality_code: municipalityCode,
    }));
    this.loadDefaults(municipalityCode, profile, true);
  }

  selectProfile(profile: TaxpayerProfile): void {
    const defaultIncome =
      profile === 'EMPLOYEE'
        ? 28000
        : profile === 'SELF_EMPLOYED'
          ? 34000
          : profile === 'PENSIONER'
            ? 21500
            : 0;

    this.simulationInput.update((prev) => ({
      ...prev,
      taxpayer_profile: profile,
      gross_annual_income_eur: defaultIncome,
      deductible_activity_expenses_eur: profile === 'SELF_EMPLOYED' ? 4200 : 0,
      age: profile === 'PENSIONER' ? 68 : profile === 'STUDENT_UNEMPLOYED' ? 23 : 35,
    }));
    this.loadDefaults(this.simulationInput().municipality_code, profile, true);
  }

  loadDefaults(municipalityCode: string, profile: TaxpayerProfile, applyToSliders: boolean): void {
    this.api.getJurisdictionDefaults(municipalityCode, profile).subscribe({
      next: (defaults) => {
        this.activeDefaults.set(defaults);
        if (applyToSliders) {
          this.simulationInput.update((prev) => ({
            ...prev,
            cadastral_value_eur: defaults.municipal_defaults.default_cadastral_value_eur,
            consumption: {
              ...prev.consumption,
              annual_spend_vat_general_eur:
                defaults.consumption_defaults.annual_spend_vat_general_eur,
              annual_spend_vat_reduced_eur:
                defaults.consumption_defaults.annual_spend_vat_reduced_eur,
              annual_spend_vat_super_reduced_eur:
                defaults.consumption_defaults.annual_spend_vat_super_reduced_eur,
              annual_fuel_liters: defaults.consumption_defaults.annual_fuel_liters,
              annual_electricity_bill_eur:
                defaults.consumption_defaults.annual_electricity_bill_eur,
              annual_alcohol_tobacco_spend_eur:
                defaults.consumption_defaults.annual_alcohol_tobacco_spend_eur,
            },
          }));
          this.runSimulation();
        }
      },
    });
  }

  updateInput(partial: Partial<SimulationRequest>): void {
    this.simulationInput.update((prev) => ({ ...prev, ...partial }));
    this.recalcTrigger$.next();
  }

  loadSavedSimulation(record: SavedSimulationRecord): void {
    const autoCode = record.result_payload?.autonomous_jurisdiction?.code;
    if (autoCode) {
      this.selectedCommunityCode.set(autoCode);
    }
    this.simulationInput.set(record.input_payload);
    this.simulationResult.set(record.result_payload);
    this.runInverseSimulation();
  }

  runSimulation(): void {
    this.isCalculating.set(true);
    this.errorMessage.set(null);
    this.api.calculateSimulation(this.simulationInput()).subscribe({
      next: (res) => {
        this.simulationResult.set(res);
        this.isCalculating.set(false);
        this.runInverseSimulation();
      },
      error: () => {
        this.isCalculating.set(false);
        this.errorMessage.set('Error al calcular la simulación fiscal.');
      },
    });
  }

  updateFamilyUsage(partial: Partial<FamilyUsage>): void {
    this.familyUsage.update((prev) => ({ ...prev, ...partial }));
    this.runInverseSimulation();
  }

  runInverseSimulation(): void {
    const result = this.simulationResult();
    if (!result) {
      return;
    }
    this.api
      .calculateInverse({
        municipality_code: result.municipality_jurisdiction.code,
        total_taxes_paid_eur: result.tier_distribution.total_taxes_eur,
        family_usage: this.familyUsage(),
      })
      .subscribe({
        next: (inv) => this.inverseResult.set(inv),
      });
  }

  loadHealthEpisodes(): void {
    if (this.healthEpisodes().length > 0 || this.isLoadingEpisodes()) {
      return;
    }
    this.isLoadingEpisodes.set(true);
    this.api.getHealthEpisodes().subscribe({
      next: (episodes) => {
        this.healthEpisodes.set(episodes);
        this.isLoadingEpisodes.set(false);
      },
      error: () => {
        this.isLoadingEpisodes.set(false);
      },
    });
  }

  private restoreFromLocalStorage(): void {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) {
        return;
      }
      const parsed = JSON.parse(raw) as StoredSession;
      if (parsed.communityCode) this.selectedCommunityCode.set(parsed.communityCode);
      if (parsed.input) this.simulationInput.set(parsed.input);
      if (parsed.result) this.simulationResult.set(parsed.result);
      if (parsed.familyUsage) this.familyUsage.set(parsed.familyUsage);
    } catch {
      // Ignore corrupt local state
    }
  }
}
