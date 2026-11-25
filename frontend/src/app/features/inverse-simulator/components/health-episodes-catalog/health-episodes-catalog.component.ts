import { CommonModule } from '@angular/common';
import { Component, OnInit, computed, inject, signal } from '@angular/core';
import { RouterLink } from '@angular/router';
import { HealthLifeEpisode } from '../../../../core/models/fiscal.models';
import { SimulationStateService } from '../../../../core/services/simulation-state.service';
import { SourcePopoverComponent } from '../../../../shared/components/source-popover/source-popover.component';
import { EuroCurrencyPipe } from '../../../../shared/pipes/euro-currency.pipe';

@Component({
  selector: 'civitas-health-episodes-catalog',
  standalone: true,
  imports: [CommonModule, RouterLink, EuroCurrencyPipe, SourcePopoverComponent],
  template: `
    <section class="episodes-container" aria-labelledby="health-episodes-heading">
      <!-- Health Tax Contribution Context Banner -->
      <div class="health-kpi-banner">
        <div class="health-kpi-banner__text">
          <h2 id="health-episodes-heading" class="health-kpi-banner__title">
            Hitos Vitales y Salud: El Verdadero Seguro Social
          </h2>
          <p class="health-kpi-banner__desc">
            Más allá de las visitas cotidianas, la Sanidad Pública actúa como un seguro ante episodios
            críticos que en el mercado privado resultarían inasumibles o quedarían excluidos por historial médico.
          </p>
        </div>

        <div class="health-kpi-badge" aria-live="polite">
          @if (healthTax(); as tax) {
            <span class="health-kpi-badge__label">Tu Aportación Anual a Sanidad Pública</span>
            <strong class="health-kpi-badge__value">{{ tax | euroCurrency }} / año</strong>
            <small class="health-kpi-badge__note">
              (Suma de COFOG 07: Sanidad Estatal + {{ state.selectedCommunity()?.name ?? 'Autonómica' }})
            </small>
          } @else {
            <span class="health-kpi-badge__label">Personaliza con tus impuestos</span>
            <a routerLink="/simulador" class="btn btn--secondary btn--sm">
              Calcular en el Simulador
            </a>
          }
        </div>
      </div>

      <!-- Loading State -->
      @if (state.isLoadingEpisodes()) {
        <div class="loading-state" role="status" aria-label="Cargando episodios de salud">
          <span class="spinner"></span>
          <p>Cargando episodios clínicos y estadísticas RAE-CMBD...</p>
        </div>
      }

      <!-- Episodes List -->
      <div class="episodes-grid">
        @for (episode of state.healthEpisodes(); track episode.id) {
          <article class="card episode-card" [class.episode-card--maternity]="episode.id === 'PARTO_PERINATAL'">
            <!-- Card Header -->
            <header class="episode-card__header">
              <div class="episode-badge-icon" aria-hidden="true">{{ episode.badge_icon }}</div>
              <div class="episode-card__title-box">
                <div class="episode-meta">
                  <span class="tag tag--category">{{ episode.category }}</span>
                  <span class="tag tag--code">{{ episode.clinical_code }}</span>
                </div>
                <h3 class="episode-title">
                  {{ episode.title }}
                  <civitas-source-popover
                    [source]="episode.source_reference"
                    [governingBody]="episode.governing_body"
                    [fiscalYear]="episode.fiscal_year" />
                </h3>
              </div>
            </header>

            <!-- Numbers Comparison Grid -->
            <div class="cost-comparison-grid">
              <div class="cost-box cost-box--public">
                <span class="cost-box__label">Coste Público (SNS)</span>
                <strong class="cost-box__val">{{ episode.public_cost_eur | euroCurrency }}</strong>
                <span class="cost-box__sub">100% financiado con tus impuestos</span>
              </div>

              <div class="cost-box cost-box--private">
                <span class="cost-box__label">Mercado Privado / Sin Seguro</span>
                <strong class="cost-box__val">{{ episode.private_market_cost_eur | euroCurrency }}</strong>
                <span class="cost-box__sub">Tarifa de hospitalización privada</span>
              </div>

              <div class="cost-box cost-box--saving">
                <span class="cost-box__label">Protección Social Directa</span>
                <strong class="cost-box__val">
                  {{ (episode.private_market_cost_eur - episode.public_cost_eur) | euroCurrency }}
                </strong>
                <span class="cost-box__sub">Ahorro frente a factura privada</span>
              </div>
            </div>

            <!-- Tax Equivalence Pill -->
            @if (healthTax() > 0) {
              <div class="tax-equivalence-pill">
                <span class="tax-equivalence-icon" aria-hidden="true">⏱️</span>
                <span>
                  Este episodio equivale al coste de
                  <strong>{{ calculateEquivalentYears(episode.public_cost_eur) }}</strong>
                  de tu aportación exclusiva a la Sanidad Pública.
                </span>
              </div>
            }

            <!-- Short Description -->
            <p class="episode-desc">{{ episode.short_description }}</p>

            <!-- Progressive Disclosure Button -->
            <div class="episode-actions">
              <button
                type="button"
                class="btn-expand"
                [attr.aria-expanded]="isExpanded(episode.id)"
                [attr.aria-controls]="'details-' + episode.id"
                (click)="toggleExpand(episode.id)">
                <span>{{ isExpanded(episode.id) ? 'Ocultar desglose y letra pequeña' : 'Ver desglose clínico y letra pequeña' }}</span>
                <svg
                  class="chevron"
                  [class.chevron--rotated]="isExpanded(episode.id)"
                  width="16"
                  height="16"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="2.5"
                  stroke-linecap="round"
                  stroke-linejoin="round"
                  aria-hidden="true">
                  <polyline points="6 9 12 15 18 9"></polyline>
                </svg>
              </button>
            </div>

            <!-- Expandable Content -->
            @if (isExpanded(episode.id)) {
              <div [id]="'details-' + episode.id" class="episode-details">
                <h4 class="details-heading">Prestaciones clínicas garantizadas en el SNS:</h4>
                <ul class="details-list">
                  @for (detail of episode.clinical_details; track $index) {
                    <li>{{ detail }}</li>
                  }
                </ul>

                <!-- Specific Postpartum Statistical Gap Callout -->
                @if (episode.postpartum_gap_note; as gap) {
                  <div class="postpartum-callout" role="note" aria-labelledby="postpartum-gap-title">
                    <div class="postpartum-callout__icon" aria-hidden="true">💡</div>
                    <div class="postpartum-callout__content">
                      <h4 id="postpartum-gap-title" class="postpartum-callout__title">
                        {{ gap.title }}
                      </h4>
                      <p class="postpartum-callout__text">
                        {{ gap.description }}
                      </p>
                    </div>
                  </div>
                }
              </div>
            }
          </article>
        }
      </div>
    </section>
  `,
  styles: [`
    .episodes-container {
      display: flex;
      flex-direction: column;
      gap: 1.25rem;
    }

    .health-kpi-banner {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 1.5rem;
      background: linear-gradient(135deg, #0b1e33 0%, #1e3a5f 100%);
      color: #ffffff;
      padding: 1.35rem 1.6rem;
      border-radius: var(--radius-md);
      box-shadow: 0 4px 14px rgba(11, 30, 51, 0.12);
      flex-wrap: wrap;
    }

    .health-kpi-banner__text {
      flex: 1 1 360px;
    }

    .health-kpi-banner__title {
      font-size: 1.28rem;
      font-weight: 700;
      color: #f8fafc;
      margin: 0 0 0.35rem;
    }

    .health-kpi-banner__desc {
      font-size: 0.88rem;
      color: #cbd5e1;
      margin: 0;
      line-height: 1.45;
    }

    .health-kpi-badge {
      display: flex;
      flex-direction: column;
      align-items: flex-start;
      gap: 0.2rem;
      background: rgba(255, 255, 255, 0.12);
      backdrop-filter: blur(8px);
      padding: 0.85rem 1.15rem;
      border-radius: var(--radius-sm);
      border: 1px solid rgba(255, 255, 255, 0.22);
    }

    .health-kpi-badge__label {
      font-size: 0.76rem;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.03em;
      color: #93c5fd;
    }

    .health-kpi-badge__value {
      font-size: 1.55rem;
      font-weight: 800;
      color: #ffffff;
      line-height: 1.15;
    }

    .health-kpi-badge__note {
      font-size: 0.72rem;
      color: #e2e8f0;
    }

    .btn--sm {
      padding: 0.4rem 0.85rem;
      font-size: 0.82rem;
    }

    .loading-state {
      display: flex;
      align-items: center;
      gap: 0.85rem;
      padding: 2rem;
      justify-content: center;
      color: var(--color-text-secondary);
    }

    .spinner {
      width: 1.35rem;
      height: 1.35rem;
      border: 2px solid #cbd5e1;
      border-top-color: var(--color-primary);
      border-radius: 50%;
      animation: spin 0.8s linear infinite;
    }

    @keyframes spin {
      to { transform: rotate(360deg); }
    }

    .episodes-grid {
      display: flex;
      flex-direction: column;
      gap: 1.2rem;
    }

    .episode-card {
      border: 1px solid var(--color-border);
      border-left: 5px solid var(--color-primary);
      padding: 1.35rem;
      transition: box-shadow 0.2s ease, border-color 0.2s ease;
    }

    .episode-card--maternity {
      border-left-color: #ec4899;
    }

    .episode-card:hover {
      box-shadow: 0 6px 18px rgba(0, 0, 0, 0.06);
    }

    .episode-card__header {
      display: flex;
      align-items: flex-start;
      gap: 1rem;
      margin-bottom: 1rem;
    }

    .episode-badge-icon {
      font-size: 2.1rem;
      line-height: 1;
      background: #f1f5f9;
      border-radius: 12px;
      padding: 0.45rem;
      display: flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
    }

    .episode-card__title-box {
      flex: 1;
    }

    .episode-meta {
      display: flex;
      align-items: center;
      gap: 0.5rem;
      flex-wrap: wrap;
      margin-bottom: 0.3rem;
    }

    .tag {
      font-size: 0.72rem;
      font-weight: 700;
      padding: 0.15rem 0.5rem;
      border-radius: 4px;
      text-transform: uppercase;
      letter-spacing: 0.02em;
    }

    .tag--category {
      background: #e0e7ff;
      color: #3730a3;
    }

    .tag--code {
      background: #f1f5f9;
      color: #475569;
      font-family: monospace;
      font-size: 0.74rem;
    }

    .episode-title {
      font-size: 1.15rem;
      font-weight: 700;
      color: var(--color-primary);
      margin: 0;
      display: inline-flex;
      align-items: center;
      gap: 0.45rem;
      flex-wrap: wrap;
    }

    .cost-comparison-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
      gap: 0.75rem;
      margin-bottom: 0.9rem;
    }

    .cost-box {
      padding: 0.85rem 1rem;
      border-radius: var(--radius-sm);
      display: flex;
      flex-direction: column;
      gap: 0.2rem;
    }

    .cost-box--public {
      background: #f0fdf4;
      border: 1px solid #bbf7d0;
      .cost-box__label { color: #166534; }
      .cost-box__val { color: #15803d; }
    }

    .cost-box--private {
      background: #fffbeb;
      border: 1px solid #fde68a;
      .cost-box__label { color: #92400e; }
      .cost-box__val { color: #b45309; }
    }

    .cost-box--saving {
      background: #eff6ff;
      border: 1px solid #bfdbfe;
      .cost-box__label { color: #1e40af; }
      .cost-box__val { color: #2563eb; }
    }

    .cost-box__label {
      font-size: 0.75rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.02em;
    }

    .cost-box__val {
      font-size: 1.35rem;
      font-weight: 800;
    }

    .cost-box__sub {
      font-size: 0.72rem;
      color: var(--color-text-muted);
    }

    .tax-equivalence-pill {
      display: flex;
      align-items: center;
      gap: 0.5rem;
      background: var(--color-surface-subtle);
      border: 1px dashed var(--color-border);
      padding: 0.55rem 0.95rem;
      border-radius: var(--radius-sm);
      font-size: 0.85rem;
      color: #1e293b;
      margin-bottom: 0.75rem;

      strong {
        color: var(--color-primary);
        font-weight: 700;
      }
    }

    .tax-equivalence-icon {
      font-size: 1rem;
    }

    .episode-desc {
      font-size: 0.88rem;
      color: var(--color-text-secondary);
      line-height: 1.5;
      margin: 0 0 0.85rem;
    }

    .episode-actions {
      display: flex;
      justify-content: flex-start;
    }

    .btn-expand {
      display: inline-flex;
      align-items: center;
      gap: 0.45rem;
      background: none;
      border: none;
      color: var(--color-primary);
      font-weight: 600;
      font-size: 0.84rem;
      cursor: pointer;
      padding: 0.4rem 0.2rem;
      min-height: 38px;

      &:hover, &:focus-visible {
        text-decoration: underline;
        color: #1e40af;
      }
    }

    .chevron {
      transition: transform 0.25s ease;
    }

    .chevron--rotated {
      transform: rotate(180deg);
    }

    .episode-details {
      margin-top: 1rem;
      padding-top: 1rem;
      border-top: 1px solid #e2e8f0;
      animation: fadeIn 0.2s ease;
    }

    @keyframes fadeIn {
      from { opacity: 0; transform: translateY(-4px); }
      to { opacity: 1; transform: translateY(0); }
    }

    .details-heading {
      font-size: 0.84rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.03em;
      color: var(--color-text-secondary);
      margin: 0 0 0.5rem;
    }

    .details-list {
      margin: 0 0 1rem;
      padding-left: 1.25rem;
      font-size: 0.86rem;
      color: #334155;
      line-height: 1.6;

      li {
        margin-bottom: 0.35rem;
      }
    }

    .postpartum-callout {
      display: flex;
      align-items: flex-start;
      gap: 0.85rem;
      background: #eff6ff;
      border: 1px solid #bfdbfe;
      border-left: 4px solid #2563eb;
      padding: 1rem 1.15rem;
      border-radius: var(--radius-sm);
      margin-top: 0.85rem;
    }

    .postpartum-callout__icon {
      font-size: 1.4rem;
      line-height: 1;
      flex-shrink: 0;
      margin-top: 0.1rem;
    }

    .postpartum-callout__content {
      flex: 1;
    }

    .postpartum-callout__title {
      font-size: 0.92rem;
      font-weight: 700;
      color: #1e3a8a;
      margin: 0 0 0.35rem;
    }

    .postpartum-callout__text {
      font-size: 0.84rem;
      color: #1e293b;
      line-height: 1.55;
      margin: 0;
    }
  `],
})
export class HealthEpisodesCatalogComponent implements OnInit {
  readonly state = inject(SimulationStateService);

  readonly expandedEpisodeIds = signal<Set<string>>(new Set<string>());

  readonly healthTax = computed<number>(() => {
    return this.state.annualHealthTaxContributionEur();
  });

  ngOnInit(): void {
    this.state.loadHealthEpisodes();
  }

  isExpanded(id: string): boolean {
    return this.expandedEpisodeIds().has(id);
  }

  toggleExpand(id: string): void {
    this.expandedEpisodeIds.update((prev) => {
      const next = new Set(prev);
      if (next.has(id)) {
        next.delete(id);
      } else {
        next.add(id);
      }
      return next;
    });
  }

  calculateEquivalentYears(publicCost: number): string {
    const tax = this.healthTax();
    if (!tax || tax <= 0) {
      return '';
    }
    const years = publicCost / tax;
    if (years < 1) {
      const months = Math.round(years * 12);
      return `${months} ${months === 1 ? 'mes' : 'meses'}`;
    }
    const formatted = years.toFixed(1).replace('.', ',');
    return `${formatted} años`;
  }
}
