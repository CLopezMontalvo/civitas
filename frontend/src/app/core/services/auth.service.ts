import { Injectable, computed, inject, signal } from '@angular/core';
import { tap } from 'rxjs';
import { AuthTokenResponse, SavedSimulationRecord, SimulationRequest, SimulationResponse } from '../models/fiscal.models';
import { ApiService } from './api.service';

const TOKEN_KEY = 'civitas_jwt_token';
const EMAIL_KEY = 'civitas_user_email';

@Injectable({ providedIn: 'root' })
export class AuthService {
  private readonly api = inject(ApiService);

  readonly token = signal<string | null>(this.readStorage(TOKEN_KEY));
  readonly userEmail = signal<string | null>(this.readStorage(EMAIL_KEY));
  readonly savedSimulations = signal<SavedSimulationRecord[]>([]);
  readonly isAuthenticated = computed(() => Boolean(this.token()));

  login(email: string, password: string) {
    return this.api.login(email, password).pipe(tap((res) => this.persistAuth(res)));
  }

  register(email: string, password: string, preferredMunicipalityCode?: string) {
    return this.api
      .register(email, password, preferredMunicipalityCode)
      .pipe(tap((res) => this.persistAuth(res)));
  }

  logout(): void {
    this.token.set(null);
    this.userEmail.set(null);
    this.savedSimulations.set([]);
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(EMAIL_KEY);
  }

  refreshHistory(): void {
    if (!this.isAuthenticated()) {
      return;
    }
    this.api.getSavedSimulations().subscribe({
      next: (rows) => this.savedSimulations.set(rows),
    });
  }

  saveCurrentSimulation(input: SimulationRequest, result: SimulationResponse) {
    return this.api.saveSimulation(input, result).pipe(
      tap((saved) => {
        this.savedSimulations.update((prev) => [saved, ...prev]);
      })
    );
  }

  private persistAuth(res: AuthTokenResponse): void {
    this.token.set(res.access_token);
    this.userEmail.set(res.email);
    localStorage.setItem(TOKEN_KEY, res.access_token);
    localStorage.setItem(EMAIL_KEY, res.email);
    this.refreshHistory();
  }

  private readStorage(key: string): string | null {
    try {
      return localStorage.getItem(key);
    } catch {
      return null;
    }
  }
}
