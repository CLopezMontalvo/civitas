import { CommonModule } from '@angular/common';
import { Component, OnInit, inject, signal } from '@angular/core';
import { RouterLink } from '@angular/router';
import { TaxPolicyChange } from '../../core/models/fiscal.models';
import { ApiService } from '../../core/services/api.service';
import { GovernanceBadgeComponent } from '../../shared/components/governance-badge/governance-badge.component';
import { SourcePopoverComponent } from '../../shared/components/source-popover/source-popover.component';

@Component({
  selector: 'civitas-policy-changes-page',
  standalone: true,
  imports: [CommonModule, RouterLink, GovernanceBadgeComponent, SourcePopoverComponent],
  template: `
    <div class="civitas-container page-stack">
      <header class="hero">
        <h1>Evolución Normativa 2025/2026 con Justificación Empírica</h1>
        <p>
          Cambios fiscales reales del ordenamiento español documentados con su causa socioeconómica y
          enlace directo a fuentes primarias (BOE / AEAT).
        </p>
      </header>

      <div class="grid-2">
        @for (item of changes(); track item.code) {
          <article class="card policy-card">
            <div class="policy-card__head">
              <span class="tax-pill">{{ item.affected_tax }}</span>
              <civitas-source-popover
                [source]="item.source_reference"
                [governingBody]="item.governing_body"
                [fiscalYear]="item.fiscal_year" />
            </div>

            <h2>{{ item.title }}</h2>
            <p class="instrument">{{ item.legal_instrument }}</p>

            <div class="policy-section">
              <h3>Qué cambia</h3>
              <p>{{ item.change_description }}</p>
            </div>

            <div class="policy-section policy-section--empirical">
              <h3>Justificación empírica y jurídica</h3>
              <p>{{ item.empirical_justification }}</p>
            </div>

            <div class="policy-footer">
              <civitas-governance-badge
                [governingBody]="item.governing_body"
                [fiscalYear]="item.fiscal_year" />
            </div>
          </article>
        }
      </div>

      <div class="card policy-cta">
        <div>
          <h3>¿Cómo impactan estas normas en tu nómina o actividad?</h3>
          <p>Calcula de forma exacta tus tramos de IRPF, cotizaciones a la Seguridad Social y deducciones vigentes.</p>
        </div>
        <a routerLink="/simulador" class="btn btn--primary">
          Calcular en el Simulador Fiscal →
        </a>
      </div>
    </div>
  `,
  styles: [`
    .page-stack { display: flex; flex-direction: column; gap: 1.25rem; }
    .hero {
      h1 { margin: 0 0 0.35rem; font-size: 1.55rem; color: var(--color-primary); }
      p { margin: 0; color: var(--color-text-secondary); font-size: 0.95rem; }
    }
    .policy-cta {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 1rem;
      background: var(--color-surface);
      border-left: 4px solid var(--color-primary);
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
    .policy-card {
      display: flex;
      flex-direction: column;
      gap: 0.7rem;
      border-top: 4px solid var(--color-civic-emerald);
      h2 { margin: 0; font-size: 1.05rem; color: var(--color-primary); }
    }
    .policy-card__head { display: flex; justify-content: space-between; align-items: center; }
    .tax-pill {
      font-size: 0.74rem;
      font-weight: 700;
      padding: 0.15rem 0.6rem;
      border-radius: 999px;
      background: var(--color-civic-emerald-soft);
      color: var(--color-civic-emerald);
    }
    .instrument { margin: 0; font-size: 0.8rem; font-weight: 600; color: var(--color-text-muted); }
    .policy-section {
      h3 { margin: 0 0 0.25rem; font-size: 0.82rem; text-transform: uppercase; color: var(--color-text-secondary); }
      p { margin: 0; font-size: 0.88rem; color: var(--color-text); }
      &--empirical {
        background: var(--color-surface-subtle);
        border: 1px solid var(--color-border-subtle);
        padding: 0.75rem;
        border-radius: var(--radius-sm);
      }
    }
    .policy-footer { margin-top: auto; padding-top: 0.35rem; }
  `],
})
export class PolicyChangesPageComponent implements OnInit {
  private readonly api = inject(ApiService);
  readonly changes = signal<TaxPolicyChange[]>([]);

  ngOnInit(): void {
    this.api.getPolicyChanges().subscribe({
      next: (data) => this.changes.set(data),
    });
  }
}
