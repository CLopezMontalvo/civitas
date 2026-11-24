import { CommonModule } from '@angular/common';
import { Component, OnInit, inject } from '@angular/core';
import { SimulationStateService } from '../../core/services/simulation-state.service';
import { HybridConsumptionSlidersComponent } from './components/hybrid-consumption-sliders/hybrid-consumption-sliders.component';
import { IncomeFormComponent } from './components/income-form/income-form.component';
import { TaxBreakdownSummaryComponent } from './components/tax-breakdown-summary/tax-breakdown-summary.component';
import { TerritoryProfileSelectorComponent } from './components/territory-profile-selector/territory-profile-selector.component';

@Component({
  selector: 'civitas-simulator-page',
  standalone: true,
  imports: [
    CommonModule,
    TerritoryProfileSelectorComponent,
    IncomeFormComponent,
    HybridConsumptionSlidersComponent,
    TaxBreakdownSummaryComponent,
  ],
  template: `
    <div class="civitas-container page-stack">
      <header class="hero">
        <h1>Descubre qué servicios públicos financias con cada euro</h1>
        <p>
          Simulador fiscal transparente para España (2025/2026) con cálculo multinivel entre
          <strong>Estado</strong>, <strong>Comunidad Autónoma</strong> y <strong>Ayuntamiento</strong>.
        </p>
      </header>

      @if (state.errorMessage()) {
        <div class="card error-box" role="alert">{{ state.errorMessage() }}</div>
      }

      <civitas-territory-profile-selector />
      <civitas-income-form />
      <civitas-hybrid-consumption-sliders />
      <civitas-tax-breakdown-summary />
    </div>
  `,
  styles: [`
    .page-stack { display: flex; flex-direction: column; gap: 1.25rem; }
    .hero {
      h1 { margin: 0 0 0.35rem; font-size: 1.65rem; color: var(--color-primary); }
      p { margin: 0; color: var(--color-text-secondary); font-size: 0.98rem; }
    }
    .error-box { border-color: var(--color-danger); color: var(--color-danger); font-weight: 600; }
  `],
})
export class SimulatorPageComponent implements OnInit {
  readonly state = inject(SimulationStateService);

  ngOnInit(): void {
    this.state.loadInitialTree();
  }
}
