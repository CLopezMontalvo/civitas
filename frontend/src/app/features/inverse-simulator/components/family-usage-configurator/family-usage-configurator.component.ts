import { CommonModule } from '@angular/common';
import { Component, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { FamilyUsage } from '../../../../core/models/fiscal.models';
import { SimulationStateService } from '../../../../core/services/simulation-state.service';

@Component({
  selector: 'civitas-family-usage-configurator',
  standalone: true,
  imports: [CommonModule, FormsModule],
  template: `
    <section class="card">
      <h2>Configura el uso anual de tu hogar</h2>
      <p class="subtitle">
        Ajusta los servicios utilizados o garantizados para tu unidad familiar y compara su coste en el mercado privado.
      </p>

      <div class="grid-3">
        <div>
          <label class="field-label" for="pc-visits">Consultas Atención Primaria / año</label>
          <input
            id="pc-visits"
            type="number"
            min="0"
            max="60"
            class="field-control"
            [ngModel]="state.familyUsage().primary_care_visits_per_year"
            (ngModelChange)="updateNumber('primary_care_visits_per_year', $event)" />
        </div>
        <div>
          <label class="field-label" for="er-visits">Urgencias hospitalarias / año</label>
          <input
            id="er-visits"
            type="number"
            min="0"
            max="30"
            class="field-control"
            [ngModel]="state.familyUsage().er_visits_per_year"
            (ngModelChange)="updateNumber('er_visits_per_year', $event)" />
        </div>
        <div>
          <label class="field-label" for="hosp-days">Días de hospitalización / año</label>
          <input
            id="hosp-days"
            type="number"
            min="0"
            max="120"
            class="field-control"
            [ngModel]="state.familyUsage().hospital_days_per_year"
            (ngModelChange)="updateNumber('hospital_days_per_year', $event)" />
        </div>
        <div>
          <label class="field-label" for="school-kids">Hijos en enseñanza pública</label>
          <input
            id="school-kids"
            type="number"
            min="0"
            max="10"
            class="field-control"
            [ngModel]="state.familyUsage().school_children_count"
            (ngModelChange)="updateNumber('school_children_count', $event)" />
        </div>
        <div>
          <label class="field-label" for="mun-members">Miembros del hogar (servicios locales)</label>
          <input
            id="mun-members"
            type="number"
            min="1"
            max="12"
            class="field-control"
            [ngModel]="state.familyUsage().household_members_municipal_services"
            (ngModelChange)="updateNumber('household_members_municipal_services', $event)" />
        </div>
        <div class="check-box">
          <label class="inline-check">
            <input
              type="checkbox"
              [ngModel]="state.familyUsage().uses_public_transport_and_roads"
              (ngModelChange)="state.updateFamilyUsage({ uses_public_transport_and_roads: $event })" />
            Uso de red viaria / transporte público
          </label>
        </div>
      </div>
    </section>
  `,
  styles: [`
    h2 { margin: 0; font-size: 1.1rem; color: var(--color-primary); }
    .subtitle { margin: 0.25rem 0 1rem; font-size: 0.85rem; color: var(--color-text-muted); }
    .field-label { display: block; font-size: 0.82rem; font-weight: 600; margin-bottom: 0.3rem; color: var(--color-text-secondary); }
    .field-control {
      width: 100%;
      padding: 0.5rem 0.65rem;
      border-radius: var(--radius-sm);
      border: 1px solid var(--color-border-control);
      font-size: 0.92rem;
      background: #ffffff;
      color: var(--color-text);
    }
    .check-box { display: flex; align-items: flex-end; padding-bottom: 0.45rem; }
    .inline-check { display: flex; align-items: center; gap: 0.5rem; font-size: 0.85rem; font-weight: 600; }
  `],
})
export class FamilyUsageConfiguratorComponent {
  readonly state = inject(SimulationStateService);

  updateNumber(
    field: keyof Omit<FamilyUsage, 'uses_public_transport_and_roads'>,
    value: number
  ): void {
    this.state.updateFamilyUsage({ [field]: Math.max(0, Number(value) || 0) });
  }
}
