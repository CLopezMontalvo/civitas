import { HttpClient, HttpParams } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';
import {
  AuthTokenResponse,
  HealthLifeEpisode,
  InverseSimulationRequest,
  InverseSimulationResponse,
  JurisdictionDefaults,
  JurisdictionNode,
  SavedSimulationRecord,
  SimulationRequest,
  SimulationResponse,
  TaxPolicyChange,
  TaxpayerProfile,
} from '../models/fiscal.models';

@Injectable({ providedIn: 'root' })
export class ApiService {
  private readonly http = inject(HttpClient);
  private readonly baseUrl = '/api/v1';

  getJurisdictionsTree(): Observable<JurisdictionNode> {
    return this.http.get<JurisdictionNode>(`${this.baseUrl}/jurisdictions/tree`);
  }

  getJurisdictionDefaults(
    municipalityCode: string,
    profile: TaxpayerProfile
  ): Observable<JurisdictionDefaults> {
    const params = new HttpParams().set('profile', profile);
    return this.http.get<JurisdictionDefaults>(
      `${this.baseUrl}/jurisdictions/${municipalityCode}/defaults`,
      { params }
    );
  }

  calculateSimulation(payload: SimulationRequest): Observable<SimulationResponse> {
    return this.http.post<SimulationResponse>(`${this.baseUrl}/simulations/calculate`, payload);
  }

  calculateInverse(payload: InverseSimulationRequest): Observable<InverseSimulationResponse> {
    return this.http.post<InverseSimulationResponse>(
      `${this.baseUrl}/simulations/inverse`,
      payload
    );
  }

  getHealthEpisodes(): Observable<HealthLifeEpisode[]> {
    return this.http.get<HealthLifeEpisode[]>(`${this.baseUrl}/simulations/health-episodes`);
  }

  getPolicyChanges(): Observable<TaxPolicyChange[]> {
    return this.http.get<TaxPolicyChange[]>(`${this.baseUrl}/policy-changes`);
  }

  register(
    email: string,
    password: string,
    preferredMunicipalityCode?: string
  ): Observable<AuthTokenResponse> {
    return this.http.post<AuthTokenResponse>(`${this.baseUrl}/auth/register`, {
      email,
      password,
      preferred_municipality_code: preferredMunicipalityCode ?? null,
    });
  }

  login(email: string, password: string): Observable<AuthTokenResponse> {
    return this.http.post<AuthTokenResponse>(`${this.baseUrl}/auth/login`, { email, password });
  }

  getSavedSimulations(): Observable<SavedSimulationRecord[]> {
    return this.http.get<SavedSimulationRecord[]>(`${this.baseUrl}/users/me/simulations`);
  }

  saveSimulation(
    inputPayload: SimulationRequest,
    resultPayload: SimulationResponse
  ): Observable<SavedSimulationRecord> {
    return this.http.post<SavedSimulationRecord>(`${this.baseUrl}/users/me/simulations`, {
      municipality_code: resultPayload.municipality_jurisdiction.code,
      fiscal_year: resultPayload.fiscal_year,
      taxpayer_profile: resultPayload.taxpayer_profile,
      input_payload: inputPayload,
      result_payload: resultPayload,
      unlocked_badges: resultPayload.tangible_impact.unlocked_badge_codes,
    });
  }
}
