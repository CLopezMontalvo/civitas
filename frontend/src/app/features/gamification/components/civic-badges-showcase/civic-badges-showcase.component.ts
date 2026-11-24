import { CommonModule } from '@angular/common';
import { Component, input } from '@angular/core';
import { CivicBadge } from '../../../../core/models/fiscal.models';
import { EuroCurrencyPipe } from '../../../../shared/pipes/euro-currency.pipe';

@Component({
  selector: 'civitas-civic-badges-showcase',
  standalone: true,
  imports: [CommonModule, EuroCurrencyPipe],
  template: `
    <section class="card">
      <h2>Insignias Cívicas Desbloqueadas</h2>
      <p class="subtitle">Reconocimiento empírico según las áreas donde tu aportación fiscal genera mayor impacto.</p>

      <div class="grid-3">
        @for (badge of badges(); track badge.code) {
          <article class="badge-card" [class.unlocked]="badge.unlocked" [class.top]="badge.is_top_impact">
            <div class="badge-card__top">
              <span class="badge-status" [class.badge-status--locked]="!badge.unlocked">
                {{ badge.unlocked ? (badge.is_top_impact ? '★ Área Principal' : '✓ Desbloqueada') : 'En progreso' }}
              </span>
              <strong>{{ badge.allocated_eur | euroCurrency:0 }}</strong>
            </div>
            <h3>{{ badge.title }}</h3>
            <p>{{ badge.description }}</p>
            <div
              class="progress-bar"
              role="progressbar"
              aria-valuemin="0"
              aria-valuemax="100"
              [attr.aria-valuenow]="badge.progress_pct"
              [attr.aria-label]="'Progreso de ' + badge.title + ': ' + badge.progress_pct + '%'">
              <div class="progress-bar__fill" [style.width.%]="badge.progress_pct"></div>
            </div>
            <small>Objetivo: {{ badge.threshold_eur | euroCurrency:0 }} ({{ badge.progress_pct }}%)</small>
          </article>
        }
      </div>
    </section>
  `,
  styles: [`
    h2 { margin: 0; font-size: 1.15rem; color: var(--color-primary); }
    .subtitle { margin: 0.25rem 0 1rem; font-size: 0.85rem; color: var(--color-text-muted); }
    .badge-card {
      padding: 0.95rem;
      border-radius: var(--radius-sm);
      border: 1px dashed var(--color-border-control);
      background: var(--color-surface-subtle);
      display: flex;
      flex-direction: column;
      gap: 0.35rem;
      h3 { margin: 0; font-size: 0.96rem; color: var(--color-primary); }
      p { margin: 0; font-size: 0.78rem; color: var(--color-text-secondary); flex: 1; }
      small { font-size: 0.72rem; color: var(--color-text-muted); }
      &.unlocked {
        border-style: solid;
        border-color: var(--color-civic-emerald);
        background: #f0fdfa;
      }
      &.top {
        border-color: var(--color-amber);
        background: #fffbeb;
      }
    }
    .badge-card__top { display: flex; justify-content: space-between; align-items: center; font-size: 0.75rem; }
    .badge-status {
      font-weight: 700;
      color: var(--color-civic-emerald);
      &--locked { color: var(--color-text-muted); }
    }
    .top .badge-status { color: var(--color-amber); }
    .progress-bar { height: 6px; background: #cbd5e1; border-radius: 999px; overflow: hidden; }
    .progress-bar__fill { height: 100%; background: var(--color-civic-emerald); }
    .top .progress-bar__fill { background: var(--color-amber); }
  `],
})
export class CivicBadgesShowcaseComponent {
  readonly badges = input.required<CivicBadge[]>();
}
