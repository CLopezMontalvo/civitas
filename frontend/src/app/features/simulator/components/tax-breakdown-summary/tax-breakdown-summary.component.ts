import { CommonModule } from '@angular/common';
import { Component, inject, signal } from '@angular/core';
import { RouterLink } from '@angular/router';
import { AuthService } from '../../../../core/services/auth.service';
import { SimulationStateService } from '../../../../core/services/simulation-state.service';
import { SourcePopoverComponent } from '../../../../shared/components/source-popover/source-popover.component';
import { EuroCurrencyPipe } from '../../../../shared/pipes/euro-currency.pipe';

@Component({
  selector: 'civitas-tax-breakdown-summary',
  standalone: true,
  imports: [CommonModule, RouterLink, EuroCurrencyPipe, SourcePopoverComponent],
  template: `
    @if (state.simulationResult(); as res) {
      <section class="card summary-card">
        <div class="summary-top">
          <div aria-live="polite" aria-atomic="true">
            <span class="eyebrow">Aportación Fiscal Total Anual ({{ res.fiscal_year }})</span>
            <div class="total-amount">{{ res.tier_distribution.total_taxes_eur | euroCurrency }}</div>
            <p class="effective-rate">
              Tipo efectivo total: <strong>{{ res.tier_distribution.effective_total_rate_pct }}%</strong>
              @if (res.irpf.rdl_2_2026_relief_note) {
                · <span class="relief-note">{{ res.irpf.rdl_2_2026_relief_note }}</span>
              }
            </p>
          </div>
          <div class="summary-cta">
            <a routerLink="/impacto" class="btn btn--emerald">Ver mi Impacto Tangible →</a>
            <a routerLink="/simulador-inverso" class="btn btn--secondary">¿Y sin lo público? →</a>
            @if (auth.isAuthenticated()) {
              <button
                type="button"
                class="btn btn--ghost"
                [disabled]="isSaving()"
                (click)="saveToAccount()">
                {{ isSaving() ? 'Guardando...' : 'Guardar en mi historial' }}
              </button>
            }
          </div>
        </div>

        @if (saveMessage()) {
          <p class="save-feedback" role="status" aria-live="polite">{{ saveMessage() }}</p>
        }

        <div class="grid-3 tiers-row">
          <div class="tier-box tier-box--state">
            <span class="tier-label">Estado y Seguridad Social</span>
            <strong>{{ res.tier_distribution.state_eur | euroCurrency }}</strong>
            <small>{{ res.state_jurisdiction.governing_body }}</small>
          </div>
          <div class="tier-box tier-box--auto">
            <span class="tier-label">Comunidad Autónoma ({{ res.autonomous_jurisdiction.name }})</span>
            <strong>{{ res.tier_distribution.autonomous_eur | euroCurrency }}</strong>
            <small>IRPF autonómico + 50% IVA + IIEE cedidos</small>
          </div>
          <div class="tier-box tier-box--mun">
            <span class="tier-label">Ayuntamiento ({{ res.municipality_jurisdiction.name }})</span>
            <strong>{{ res.tier_distribution.municipal_eur | euroCurrency }}</strong>
            <small>100% IBI Urbano e IVTM</small>
          </div>
        </div>

        <h3 class="breakdown-title">Desglose por impuesto y trazabilidad legal</h3>
        <div class="items-list">
          @for (item of res.line_items; track item.code) {
            <div class="item-row">
              <div class="item-row__left">
                <span class="item-row__label">{{ item.label }}</span>
                <civitas-source-popover
                  [source]="item.source_reference"
                  [governingBody]="item.governing_body"
                  [fiscalYear]="item.fiscal_year" />
              </div>
              <strong class="item-row__amount">{{ item.amount_eur | euroCurrency }}</strong>
            </div>
          }
        </div>
      </section>
    }
  `,
  styles: [`
    .summary-card { border-top: 4px solid var(--color-primary); }
    .summary-top {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      flex-wrap: wrap;
      gap: 1rem;
      margin-bottom: 1.25rem;
    }
    .eyebrow { font-size: 0.78rem; font-weight: 700; text-transform: uppercase; color: var(--color-text-muted); }
    .total-amount { font-size: 2.1rem; font-weight: 800; color: var(--color-primary); line-height: 1.15; }
    .effective-rate { margin: 0.3rem 0 0; font-size: 0.85rem; color: var(--color-text-secondary); }
    .relief-note { color: var(--color-civic-emerald); font-weight: 600; }
    .summary-cta { display: flex; flex-wrap: wrap; gap: 0.5rem; }
    .save-feedback {
      margin: 0 0 1rem;
      padding: 0.55rem 0.85rem;
      border-radius: var(--radius-sm);
      background: var(--color-civic-emerald-soft);
      color: #134e4a;
      font-size: 0.85rem;
      font-weight: 600;
    }
    .tiers-row { margin-bottom: 1.25rem; }
    .tier-box {
      padding: 0.9rem;
      border-radius: var(--radius-sm);
      background: var(--color-surface-subtle);
      border: 1px solid var(--color-border-subtle);
      display: flex;
      flex-direction: column;
      gap: 0.2rem;
      strong { font-size: 1.35rem; color: var(--color-primary); }
      small { font-size: 0.74rem; color: var(--color-text-muted); }
      &--state { border-left: 4px solid var(--color-primary); }
      &--auto { border-left: 4px solid var(--color-civic-emerald); }
      &--mun { border-left: 4px solid var(--color-municipal); }
    }
    .tier-label { font-size: 0.78rem; font-weight: 700; color: var(--color-text-secondary); }
    .breakdown-title { font-size: 0.95rem; margin: 0 0 0.65rem; color: var(--color-primary); }
    .items-list { display: flex; flex-direction: column; gap: 0.45rem; }
    .item-row {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 0.35rem 1rem;
      padding: 0.55rem 0.75rem;
      border-radius: var(--radius-sm);
      background: var(--color-surface-subtle);
      border: 1px solid var(--color-border-subtle);
    }
    .item-row__left { display: flex; align-items: center; flex-wrap: wrap; font-size: 0.88rem; min-width: 0; }
    .item-row__amount { font-size: 0.95rem; color: var(--color-primary); white-space: nowrap; margin-left: auto; }
  `],
})
export class TaxBreakdownSummaryComponent {
  readonly state = inject(SimulationStateService);
  readonly auth = inject(AuthService);

  readonly isSaving = signal<boolean>(false);
  readonly saveMessage = signal<string | null>(null);

  saveToAccount(): void {
    const res = this.state.simulationResult();
    if (!res) return;
    this.isSaving.set(true);
    this.saveMessage.set(null);
    this.auth.saveCurrentSimulation(this.state.simulationInput(), res).subscribe({
      next: () => {
        this.isSaving.set(false);
        this.saveMessage.set('Simulación guardada correctamente en tu historial.');
      },
      error: () => {
        this.isSaving.set(false);
        this.saveMessage.set('No se pudo guardar la simulación en este momento.');
      },
    });
  }
}
