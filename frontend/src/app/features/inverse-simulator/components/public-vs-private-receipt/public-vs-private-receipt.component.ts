import { CommonModule } from '@angular/common';
import { Component, input } from '@angular/core';
import { InverseSimulationResponse } from '../../../../core/models/fiscal.models';
import { SourcePopoverComponent } from '../../../../shared/components/source-popover/source-popover.component';
import { EuroCurrencyPipe } from '../../../../shared/pipes/euro-currency.pipe';

@Component({
  selector: 'civitas-public-vs-private-receipt',
  standalone: true,
  imports: [CommonModule, EuroCurrencyPipe, SourcePopoverComponent],
  template: `
    <section class="card receipt-card">
      <div aria-live="polite" aria-atomic="true">
        <div class="grid-3 compare-kpis">
          <div class="kpi">
            <span class="kpi-label">Tu aportación fiscal real</span>
            <strong class="kpi-val kpi-val--tax">{{ inverse().total_taxes_paid_eur | euroCurrency }}</strong>
          </div>
          <div class="kpi">
            <span class="kpi-label">Coste en mercado privado</span>
            <strong class="kpi-val kpi-val--priv">{{ inverse().private_market_total_eur | euroCurrency }}</strong>
          </div>
          <div class="kpi">
            <span class="kpi-label">Saldo social del hogar</span>
            <strong
              class="kpi-val"
              [class.kpi-val--pos]="inverse().net_household_balance_eur >= 0"
              [class.kpi-val--tax]="inverse().net_household_balance_eur < 0">
              {{ inverse().net_household_balance_eur | euroCurrency }}
            </strong>
          </div>
        </div>

        <p class="verdict">{{ inverse().verdict_summary }}</p>
      </div>

      <div class="receipt-table">
        @for (row of inverse().line_items; track row.service_code) {
          <div class="receipt-row">
            <div>
              <div class="receipt-row__title">
                {{ row.service_name }} ({{ row.quantity }} {{ row.unit_label }})
                <civitas-source-popover
                  [source]="row.source_reference"
                  [governingBody]="row.governing_body"
                  [fiscalYear]="row.fiscal_year" />
              </div>
              <small class="receipt-row__note">{{ row.explanation }}</small>
            </div>
            <div class="receipt-row__prices">
              <strong>{{ row.private_total_eur | euroCurrency }}</strong>
              <small>Coste público: {{ row.public_equivalent_eur | euroCurrency }}</small>
            </div>
          </div>
        }
      </div>
    </section>
  `,
  styles: [`
    .receipt-card { border-top: 4px solid var(--color-amber); }
    .compare-kpis { margin-bottom: 1rem; }
    .kpi {
      background: var(--color-surface-subtle);
      border: 1px solid var(--color-border-subtle);
      border-radius: var(--radius-sm);
      padding: 0.9rem;
      display: flex;
      flex-direction: column;
      gap: 0.25rem;
    }
    .kpi-label { font-size: 0.78rem; font-weight: 700; color: var(--color-text-secondary); }
    .kpi-val { font-size: 1.55rem; font-weight: 800; }
    .kpi-val--tax { color: var(--color-primary); }
    .kpi-val--priv { color: var(--color-amber); }
    .kpi-val--pos { color: var(--color-civic-emerald); }
    .verdict {
      background: #fffbeb;
      border: 1px solid #fde68a;
      border-radius: var(--radius-sm);
      padding: 0.85rem 1rem;
      font-size: 0.9rem;
      color: #78350f;
      margin: 0 0 1rem;
    }
    .receipt-table { display: flex; flex-direction: column; gap: 0.65rem; }
    .receipt-row {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      flex-wrap: wrap;
      gap: 0.65rem 1rem;
      padding: 0.75rem;
      background: var(--color-surface-subtle);
      border: 1px solid var(--color-border-subtle);
      border-radius: var(--radius-sm);
    }
    .receipt-row__title { font-size: 0.9rem; font-weight: 600; color: var(--color-primary); }
    .receipt-row__note { display: block; font-size: 0.76rem; color: var(--color-text-muted); margin-top: 0.2rem; }
    .receipt-row__prices {
      text-align: right;
      white-space: nowrap;
      margin-left: auto;
      strong { display: block; font-size: 1rem; color: var(--color-amber); }
      small { font-size: 0.74rem; color: var(--color-civic-emerald); }
    }
  `],
})
export class PublicVsPrivateReceiptComponent {
  readonly inverse = input.required<InverseSimulationResponse>();
}
