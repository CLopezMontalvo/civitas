import { CommonModule } from '@angular/common';
import { Component, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ContractType } from '../../../../core/models/fiscal.models';
import { SimulationStateService } from '../../../../core/services/simulation-state.service';

@Component({
  selector: 'civitas-income-form',
  standalone: true,
  imports: [CommonModule, FormsModule],
  template: `
    <section class="card">
      <h2>2. Ingresos y Situación Personal</h2>

      @if (state.simulationInput().taxpayer_profile === 'STUDENT_UNEMPLOYED') {
        <div class="info-banner">
          <strong>Perfil sin rentas sujetas a IRPF (RDL 2/2026):</strong> Aunque tu cuota de IRPF y cotización
          social sea 0 €, sigues contribuyendo diariamente mediante IVA e Impuestos Especiales en tu consumo
          y en tu municipio. Ajusta los sliders inferiores para comprobar tu aportación real.
        </div>
      } @else {
        <div class="grid-2">
          <div>
            <label class="field-label" for="gross-income">
              @if (state.simulationInput().taxpayer_profile === 'SELF_EMPLOYED') {
                Facturación anual bruta (€)
              } @else if (state.simulationInput().taxpayer_profile === 'PENSIONER') {
                Pensión pública anual bruta (€)
              } @else {
                Salario bruto anual (€)
              }
            </label>
            <input
              id="gross-income"
              type="number"
              min="0"
              step="500"
              class="field-control"
              [ngModel]="state.simulationInput().gross_annual_income_eur"
              (ngModelChange)="updateNumeric('gross_annual_income_eur', $event)" />
          </div>

          @if (state.simulationInput().taxpayer_profile === 'SELF_EMPLOYED') {
            <div>
              <label class="field-label" for="expenses">Gastos deducibles de actividad (€/año)</label>
              <input
                id="expenses"
                type="number"
                min="0"
                step="250"
                class="field-control"
                [ngModel]="state.simulationInput().deductible_activity_expenses_eur"
                (ngModelChange)="updateNumeric('deductible_activity_expenses_eur', $event)" />
            </div>
          }

          @if (state.simulationInput().taxpayer_profile === 'EMPLOYEE') {
            <div>
              <label class="field-label" for="contract-type">Tipo de contrato</label>
              <select
                id="contract-type"
                class="field-control"
                [ngModel]="state.simulationInput().contract_type"
                (ngModelChange)="updateContract($event)">
                <option value="INDEFINITE">Indefinido (Desempleo 1,55%)</option>
                <option value="TEMPORARY">Temporal (Desempleo 1,60%)</option>
              </select>
            </div>
          }
        </div>
      }

      <div class="grid-3" style="margin-top: 1rem;">
        <div>
          <label class="field-label" for="age-input">Edad</label>
          <input
            id="age-input"
            type="number"
            min="16"
            max="110"
            class="field-control"
            [ngModel]="state.simulationInput().age"
            (ngModelChange)="updateNumeric('age', $event)" />
        </div>
        <div>
          <label class="field-label" for="dependents-input">Descendientes a cargo</label>
          <input
            id="dependents-input"
            type="number"
            min="0"
            max="15"
            class="field-control"
            [ngModel]="state.simulationInput().dependents_count"
            (ngModelChange)="updateNumeric('dependents_count', $event)" />
        </div>
        <div>
          <label class="field-label" for="under3-input">Menores de 3 años</label>
          <input
            id="under3-input"
            type="number"
            min="0"
            max="10"
            class="field-control"
            [ngModel]="state.simulationInput().dependents_under_3"
            (ngModelChange)="updateNumeric('dependents_under_3', $event)" />
        </div>
      </div>
    </section>
  `,
  styles: [`
    h2 { margin: 0 0 1rem; font-size: 1.1rem; color: var(--color-primary); }
    .field-label { display: block; font-size: 0.84rem; font-weight: 600; margin-bottom: 0.35rem; color: var(--color-text-secondary); }
    .field-control {
      width: 100%;
      padding: 0.55rem 0.75rem;
      border-radius: var(--radius-sm);
      border: 1px solid var(--color-border-control);
      font-size: 0.95rem;
      background: #ffffff;
      color: var(--color-text);
    }
    .info-banner {
      background: var(--color-civic-emerald-soft);
      color: #134e4a;
      padding: 0.85rem 1rem;
      border-radius: var(--radius-sm);
      font-size: 0.88rem;
    }
  `],
})
export class IncomeFormComponent {
  readonly state = inject(SimulationStateService);

  updateNumeric(field: 'gross_annual_income_eur' | 'deductible_activity_expenses_eur' | 'age' | 'dependents_count' | 'dependents_under_3', val: number): void {
    this.state.updateInput({ [field]: Number(val) || 0 });
  }

  updateContract(contractType: ContractType): void {
    this.state.updateInput({ contract_type: contractType });
  }
}
