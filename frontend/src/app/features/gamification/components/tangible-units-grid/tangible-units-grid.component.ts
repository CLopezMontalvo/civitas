import { CommonModule } from '@angular/common';
import { Component, input } from '@angular/core';
import { TangibleUnit } from '../../../../core/models/fiscal.models';
import { SourcePopoverComponent } from '../../../../shared/components/source-popover/source-popover.component';
import { EuroCurrencyPipe } from '../../../../shared/pipes/euro-currency.pipe';

@Component({
  selector: 'civitas-tangible-units-grid',
  standalone: true,
  imports: [CommonModule, EuroCurrencyPipe, SourcePopoverComponent],
  template: `
    <section class="card">
      <h2>Impacto Tangible de tu Aportación</h2>
      <p class="subtitle">
        Conversión directa de tus euros aportados en unidades reales de servicios públicos según costes unitarios oficiales.
      </p>

      <div class="grid-3">
        @for (unit of units(); track unit.service_code) {
          <article class="unit-card">
            <div class="unit-card__head">
              <span class="level-tag">{{ levelLabel(unit.administrative_level) }}</span>
              <civitas-source-popover
                [source]="unit.source_reference"
                [governingBody]="unit.governing_body"
                [fiscalYear]="unit.fiscal_year" />
            </div>

            <div class="unit-card__value">{{ unit.units_financed | number:'1.1-2' }}</div>
            <div class="unit-card__label">{{ unit.unit_label }}</div>

            @if (unit.equivalent_months !== null && unit.equivalent_months !== undefined) {
              <div class="unit-card__months">≈ {{ unit.equivalent_months }} meses cubiertos</div>
            }

            <div class="unit-card__meta">
              <span>Partida destinada: <strong>{{ unit.allocated_pool_eur | euroCurrency }}</strong></span>
              <span>Coste unitario oficial: {{ unit.public_unit_cost_eur | euroCurrency }}</span>
            </div>
          </article>
        }
      </div>
    </section>
  `,
  styles: [`
    h2 { margin: 0; font-size: 1.15rem; color: var(--color-primary); }
    .subtitle { margin: 0.25rem 0 1rem; font-size: 0.85rem; color: var(--color-text-muted); }
    .unit-card {
      background: var(--color-surface-subtle);
      border: 1px solid var(--color-border);
      border-radius: var(--radius-sm);
      padding: 1rem;
      display: flex;
      flex-direction: column;
      gap: 0.35rem;
    }
    .unit-card__head { display: flex; justify-content: space-between; align-items: center; }
    .level-tag {
      font-size: 0.7rem;
      font-weight: 700;
      text-transform: uppercase;
      color: var(--color-primary);
      background: #e2e8f0;
      padding: 0.12rem 0.5rem;
      border-radius: 999px;
    }
    .unit-card__value { font-size: 1.85rem; font-weight: 800; color: var(--color-civic-emerald); line-height: 1.1; margin-top: 0.25rem; }
    .unit-card__label { font-size: 0.9rem; font-weight: 600; color: var(--color-primary); }
    .unit-card__months { font-size: 0.78rem; font-weight: 600; color: var(--color-amber); }
    .unit-card__meta {
      margin-top: auto;
      padding-top: 0.5rem;
      border-top: 1px solid var(--color-border);
      display: flex;
      flex-direction: column;
      font-size: 0.76rem;
      color: var(--color-text-secondary);
    }
  `],
})
export class TangibleUnitsGridComponent {
  readonly units = input.required<TangibleUnit[]>();

  levelLabel(level: string): string {
    if (level === 'STATE') return 'Estatal';
    if (level === 'AUTONOMOUS_COMMUNITY') return 'Autonómico';
    return 'Municipal';
  }
}
