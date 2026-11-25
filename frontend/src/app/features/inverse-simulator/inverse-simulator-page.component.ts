import { CommonModule } from '@angular/common';
import { Component, OnInit, inject, signal } from '@angular/core';
import { RouterLink } from '@angular/router';
import { SimulationStateService } from '../../core/services/simulation-state.service';
import { FamilyUsageConfiguratorComponent } from './components/family-usage-configurator/family-usage-configurator.component';
import { HealthEpisodesCatalogComponent } from './components/health-episodes-catalog/health-episodes-catalog.component';
import { PublicVsPrivateReceiptComponent } from './components/public-vs-private-receipt/public-vs-private-receipt.component';

type SimulatorMode = 'DAILY' | 'HEALTH_EPISODES';

@Component({
  selector: 'civitas-inverse-simulator-page',
  standalone: true,
  imports: [
    CommonModule,
    RouterLink,
    FamilyUsageConfiguratorComponent,
    PublicVsPrivateReceiptComponent,
    HealthEpisodesCatalogComponent,
  ],
  template: `
    <div class="civitas-container page-stack">
      <header class="hero">
        <h1>Simulador Inverso: ¿Qué pasaría si no existiera lo público?</h1>
        <p>
          Contrasta tus impuestos reales con el coste equivalente que afrontaría tu hogar pagando sanidad,
          educación, infraestructuras y servicios urbanos a precios de mercado privado sin subvención.
        </p>
      </header>

      <!-- Clean 2-Mode Tab Selector -->
      <nav class="mode-nav" aria-label="Modo de simulación comparativa">
        <div class="tab-list" role="tablist">
          <button
            type="button"
            role="tab"
            id="tab-daily"
            class="tab-btn"
            [class.tab-btn--active]="activeMode() === 'DAILY'"
            [attr.aria-selected]="activeMode() === 'DAILY'"
            [attr.tabindex]="activeMode() === 'DAILY' ? 0 : -1"
            aria-controls="panel-daily"
            (click)="setMode('DAILY')"
            (keydown)="onKeydown($event, 'DAILY')">
            <span class="tab-icon" aria-hidden="true">📅</span>
            <span>Día a Día del Hogar (Gasto Anual)</span>
          </button>

          <button
            type="button"
            role="tab"
            id="tab-health"
            class="tab-btn"
            [class.tab-btn--active]="activeMode() === 'HEALTH_EPISODES'"
            [attr.aria-selected]="activeMode() === 'HEALTH_EPISODES'"
            [attr.tabindex]="activeMode() === 'HEALTH_EPISODES' ? 0 : -1"
            aria-controls="panel-health"
            (click)="setMode('HEALTH_EPISODES')"
            (keydown)="onKeydown($event, 'HEALTH_EPISODES')">
            <span class="tab-icon" aria-hidden="true">🏥</span>
            <span>Hitos Vitales y Salud (Parto, Cáncer, UCI...)</span>
            <span class="tab-pill">Nuevo</span>
          </button>
        </div>
      </nav>

      <!-- Panel 1: Recurrent Daily Household Usage -->
      @if (activeMode() === 'DAILY') {
        <section id="panel-daily" role="tabpanel" aria-labelledby="tab-daily" class="mode-panel">
          <civitas-family-usage-configurator />

          @if (state.inverseResult(); as inv) {
            <civitas-public-vs-private-receipt [inverse]="inv" />
          } @else {
            <div class="card empty-prompt">
              <p>Calcula primero tu simulación fiscal para generar tu factura comparativa personalizada.</p>
              <a routerLink="/simulador" class="btn btn--primary">Ir al Simulador Fiscal</a>
            </div>
          }
        </section>
      }

      <!-- Panel 2: Health Life Episodes Catalog -->
      @if (activeMode() === 'HEALTH_EPISODES') {
        <section id="panel-health" role="tabpanel" aria-labelledby="tab-health" class="mode-panel">
          <civitas-health-episodes-catalog />
        </section>
      }

      <nav class="card explore-nav" aria-label="Navegación complementaria entre secciones">
        <div>
          <h3>Continúa explorando tu realidad fiscal</h3>
          <p>Comprueba las reformas normativas vigentes o revisa tus unidades financiadas.</p>
        </div>
        <div class="explore-nav__actions">
          <a routerLink="/impacto" class="btn btn--secondary">
            ← Ver Impacto Tangible
          </a>
          <a routerLink="/cambios-normativos" class="btn btn--primary">
            Cambios Normativos 2025/2026 →
          </a>
        </div>
      </nav>
    </div>
  `,
  styles: [`
    .page-stack {
      display: flex;
      flex-direction: column;
      gap: 1.25rem;
    }

    .hero {
      h1 {
        margin: 0 0 0.35rem;
        font-size: 1.55rem;
        color: var(--color-primary);
      }
      p {
        margin: 0;
        color: var(--color-text-secondary);
        font-size: 0.95rem;
        line-height: 1.5;
      }
    }

    .mode-nav {
      border-bottom: 2px solid var(--color-border);
      padding-bottom: 0;
    }

    .tab-list {
      display: flex;
      gap: 0.5rem;
      overflow-x: auto;
      scrollbar-width: thin;
    }

    .tab-btn {
      display: inline-flex;
      align-items: center;
      gap: 0.5rem;
      padding: 0.75rem 1.25rem;
      background: rgba(255, 255, 255, 0.65);
      border: 1px solid var(--color-border);
      border-bottom: none;
      border-radius: var(--radius-sm) var(--radius-sm) 0 0;
      margin-bottom: -2px;
      font-size: 0.92rem;
      font-weight: 600;
      color: var(--color-text-secondary);
      cursor: pointer;
      white-space: nowrap;
      transition: all 0.15s ease;
      min-height: 44px;

      &:hover {
        background: #ffffff;
        color: var(--color-primary);
      }

      &:focus-visible {
        outline: 2px solid var(--color-primary);
        outline-offset: -2px;
      }
    }

    .tab-btn--active {
      color: var(--color-primary);
      background: #ffffff;
      border-color: var(--color-border);
      border-top: 3px solid var(--color-primary);
      font-weight: 700;
      box-shadow: 0 -2px 6px rgba(15, 23, 42, 0.04);
    }

    .tab-icon {
      font-size: 1.1rem;
      line-height: 1;
    }

    .tab-pill {
      font-size: 0.68rem;
      font-weight: 700;
      text-transform: uppercase;
      padding: 0.15rem 0.45rem;
      border-radius: 999px;
      background: #ecfdf5;
      color: #047857;
      border: 1px solid #a7f3d0;
    }

    .mode-panel {
      display: flex;
      flex-direction: column;
      gap: 1.25rem;
      animation: fadeIn 0.2s ease;
    }

    @keyframes fadeIn {
      from { opacity: 0; transform: translateY(4px); }
      to { opacity: 1; transform: translateY(0); }
    }

    .empty-prompt {
      text-align: center;
      padding: 2.2rem 1.5rem;

      p {
        margin: 0 0 1rem;
        color: var(--color-text-secondary);
      }
    }

    .explore-nav {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 1rem;
      border-left: 4px solid var(--color-amber);
      padding: 1.25rem 1.5rem;

      h3 {
        margin: 0 0 0.25rem;
        font-size: 1.05rem;
        color: var(--color-primary);
      }
      p {
        margin: 0;
        font-size: 0.88rem;
        color: var(--color-text-secondary);
      }
    }

    .explore-nav__actions {
      display: flex;
      align-items: center;
      gap: 0.65rem;
      flex-wrap: wrap;
    }
  `],
})
export class InverseSimulatorPageComponent implements OnInit {
  readonly state = inject(SimulationStateService);
  readonly activeMode = signal<SimulatorMode>('DAILY');

  ngOnInit(): void {
    this.state.loadInitialTree();
    this.state.loadHealthEpisodes();
    if (this.state.simulationResult() && !this.state.inverseResult()) {
      this.state.runInverseSimulation();
    }
  }

  setMode(mode: SimulatorMode): void {
    this.activeMode.set(mode);
  }

  onKeydown(event: KeyboardEvent, currentMode: SimulatorMode): void {
    if (event.key === 'ArrowRight' || event.key === 'ArrowLeft') {
      event.preventDefault();
      const nextMode: SimulatorMode = currentMode === 'DAILY' ? 'HEALTH_EPISODES' : 'DAILY';
      this.setMode(nextMode);
      const targetId = nextMode === 'DAILY' ? 'tab-daily' : 'tab-health';
      document.getElementById(targetId)?.focus();
    }
  }
}
