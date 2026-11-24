import { CommonModule } from '@angular/common';
import { Component, input, signal } from '@angular/core';
import { CofogAllocationRow } from '../../../../core/models/fiscal.models';
import { SourcePopoverComponent } from '../../../../shared/components/source-popover/source-popover.component';
import { EuroCurrencyPipe } from '../../../../shared/pipes/euro-currency.pipe';

@Component({
  selector: 'civitas-cofog-distribution-chart',
  standalone: true,
  imports: [CommonModule, EuroCurrencyPipe, SourcePopoverComponent],
  template: `
    <section class="card">
      <div class="head-row">
        <h2>Distribución Funcional del Gasto (COFOG)</h2>
        <div class="tabs" role="tablist" aria-label="Nivel administrativo del gasto COFOG">
          <button
            id="cofog-tab-state"
            type="button"
            role="tab"
            [attr.aria-selected]="activeTab() === 'STATE'"
            aria-controls="cofog-tabpanel"
            [class.active]="activeTab() === 'STATE'"
            (click)="activeTab.set('STATE')">
            Estado (IGAE)
          </button>
          <button
            id="cofog-tab-auto"
            type="button"
            role="tab"
            [attr.aria-selected]="activeTab() === 'AUTO'"
            aria-controls="cofog-tabpanel"
            [class.active]="activeTab() === 'AUTO'"
            (click)="activeTab.set('AUTO')">
            {{ autonomousName() }}
          </button>
          <button
            id="cofog-tab-mun"
            type="button"
            role="tab"
            [attr.aria-selected]="activeTab() === 'MUN'"
            aria-controls="cofog-tabpanel"
            [class.active]="activeTab() === 'MUN'"
            (click)="activeTab.set('MUN')">
            {{ municipalityName() }}
          </button>
        </div>
      </div>

      <div
        id="cofog-tabpanel"
        role="tabpanel"
        [attr.aria-labelledby]="activeTabId()"
        class="bars-list">
        @for (row of currentRows(); track row.cofog_code) {
          <div class="bar-item">
            <div class="bar-item__header">
              <span class="bar-item__name">
                {{ row.category_name }} ({{ row.share_pct }}%)
                <civitas-source-popover
                  [source]="row.source_reference"
                  [governingBody]="row.governing_body"
                  [fiscalYear]="row.fiscal_year" />
              </span>
              <strong>{{ row.allocated_eur | euroCurrency }}</strong>
            </div>
            <div
              class="bar-track"
              role="progressbar"
              aria-valuemin="0"
              aria-valuemax="100"
              [attr.aria-valuenow]="row.share_pct"
              [attr.aria-label]="row.category_name + ': ' + row.share_pct + '%'">
              <div class="bar-fill" [style.width.%]="row.share_pct"></div>
            </div>
            <small class="bar-desc">{{ row.description }}</small>
          </div>
        }
      </div>
    </section>
  `,
  styles: [`
    .head-row {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 0.75rem;
      margin-bottom: 1rem;
      h2 { margin: 0; font-size: 1.15rem; color: var(--color-primary); }
    }
    .tabs {
      display: flex;
      gap: 0.35rem;
      flex-wrap: wrap;
      button {
        padding: 0.4rem 0.75rem;
        border-radius: var(--radius-sm);
        border: 1px solid var(--color-border-control);
        background: var(--color-surface-subtle);
        color: var(--color-text);
        font-size: 0.82rem;
        font-weight: 600;
        cursor: pointer;
        &.active { background: var(--color-primary); color: #fff; border-color: var(--color-primary); }
      }
    }
    .bars-list { display: flex; flex-direction: column; gap: 0.85rem; }
    .bar-item__header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-size: 0.88rem;
      margin-bottom: 0.25rem;
    }
    .bar-track {
      height: 10px;
      border-radius: 999px;
      background: var(--color-surface-subtle);
      border: 1px solid var(--color-border);
      overflow: hidden;
    }
    .bar-fill {
      height: 100%;
      background: linear-gradient(90deg, var(--color-primary), var(--color-civic-emerald));
      border-radius: 999px;
    }
    .bar-desc { font-size: 0.75rem; color: var(--color-text-muted); }
  `],
})
export class CofogDistributionChartComponent {
  readonly stateRows = input.required<CofogAllocationRow[]>();
  readonly autonomousRows = input.required<CofogAllocationRow[]>();
  readonly municipalityRows = input.required<CofogAllocationRow[]>();
  readonly autonomousName = input<string>('CCAA');
  readonly municipalityName = input<string>('Municipio');

  readonly activeTab = signal<'STATE' | 'AUTO' | 'MUN'>('AUTO');

  activeTabId(): string {
    const tab = this.activeTab();
    if (tab === 'STATE') return 'cofog-tab-state';
    if (tab === 'MUN') return 'cofog-tab-mun';
    return 'cofog-tab-auto';
  }

  currentRows(): CofogAllocationRow[] {
    const tab = this.activeTab();
    if (tab === 'STATE') return this.stateRows();
    if (tab === 'MUN') return this.municipalityRows();
    return this.autonomousRows();
  }
}
