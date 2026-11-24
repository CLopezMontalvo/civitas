import { CommonModule } from '@angular/common';
import { Component, OnInit, inject } from '@angular/core';
import { RouterLink } from '@angular/router';
import { SimulationStateService } from '../../core/services/simulation-state.service';
import { EuroCurrencyPipe } from '../../shared/pipes/euro-currency.pipe';
import { CivicBadgesShowcaseComponent } from './components/civic-badges-showcase/civic-badges-showcase.component';
import { CofogDistributionChartComponent } from './components/cofog-distribution-chart/cofog-distribution-chart.component';
import { TangibleUnitsGridComponent } from './components/tangible-units-grid/tangible-units-grid.component';

@Component({
  selector: 'civitas-impact-dashboard',
  standalone: true,
  imports: [
    CommonModule,
    RouterLink,
    EuroCurrencyPipe,
    TangibleUnitsGridComponent,
    CofogDistributionChartComponent,
    CivicBadgesShowcaseComponent,
  ],
  template: `
    <div class="civitas-container page-stack">
      @if (state.simulationResult(); as res) {
        <header class="impact-banner card">
          <div>
            <h1>Tu Impacto Tangible en {{ res.municipality_jurisdiction.name }} ({{ res.autonomous_jurisdiction.name }})</h1>
            <p>
              Con tu aportación anual de <strong>{{ res.tier_distribution.total_taxes_eur | euroCurrency }}</strong>
              sostienes directamente la sanidad pública, educación y servicios urbanos.
            </p>
          </div>
          <div class="impact-banner__actions">
            <a routerLink="/simulador" class="btn btn--secondary">
              ← Ajustar datos
            </a>
            <a routerLink="/simulador-inverso" class="btn btn--primary">
              Abrir Simulador Inverso →
            </a>
          </div>
        </header>

        <civitas-civic-badges-showcase [badges]="res.tangible_impact.civic_badges" />
        <civitas-tangible-units-grid [units]="res.tangible_impact.tangible_units" />
        <civitas-cofog-distribution-chart
          [stateRows]="res.tangible_impact.cofog_breakdown.state"
          [autonomousRows]="res.tangible_impact.cofog_breakdown.autonomous_community"
          [municipalityRows]="res.tangible_impact.cofog_breakdown.municipality"
          [autonomousName]="res.autonomous_jurisdiction.name"
          [municipalityName]="res.municipality_jurisdiction.name" />
      } @else {
        <div class="card">
          <p>Calcula primero tu simulación para desbloquear tu Impacto Tangible.</p>
          <a routerLink="/simulador" class="btn btn--primary">Ir al Simulador</a>
        </div>
      }
    </div>
  `,
  styles: [`
    .page-stack { display: flex; flex-direction: column; gap: 1.25rem; }
    .impact-banner {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 1rem;
      border-left: 5px solid var(--color-civic-emerald);
      h1 { margin: 0 0 0.25rem; font-size: 1.35rem; color: var(--color-primary); }
      p { margin: 0; font-size: 0.92rem; color: var(--color-text-secondary); }
    }
    .impact-banner__actions {
      display: flex;
      align-items: center;
      gap: 0.65rem;
      flex-wrap: wrap;
    }
  `],
})
export class ImpactDashboardComponent implements OnInit {
  readonly state = inject(SimulationStateService);

  ngOnInit(): void {
    this.state.loadInitialTree();
  }
}
