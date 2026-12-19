import { CommonModule } from '@angular/common';
import { Component, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ConsumptionInput, FuelType, SourceReference } from '../../../../core/models/fiscal.models';
import { SimulationStateService } from '../../../../core/services/simulation-state.service';
import { SourcePopoverComponent } from '../../../../shared/components/source-popover/source-popover.component';
import { EuroCurrencyPipe } from '../../../../shared/pipes/euro-currency.pipe';

@Component({
  selector: 'civitas-hybrid-consumption-sliders',
  standalone: true,
  imports: [CommonModule, FormsModule, EuroCurrencyPipe, SourcePopoverComponent],
  template: `
    <section class="card">
      <div class="section-head">
        <div>
          <h2>3. Impuestos Indirectos y Tributos Locales (UX Híbrida)</h2>
          <p class="subtitle">
            Valores precargados según la Encuesta de Presupuestos Familiares (INE) y las ordenanzas
            vigentes en tu municipio. Se recalculan automáticamente al ajustar.
            @if (state.activeDefaults(); as defs) {
              <civitas-source-popover
                [source]="defs.consumption_defaults.source_reference"
                [governingBody]="defs.consumption_defaults.governing_body"
                [fiscalYear]="defs.fiscal_year" />
            }
          </p>
        </div>
        <button
          type="button"
          class="btn btn--ghost"
          [attr.aria-expanded]="fineTuningOpen()"
          (click)="fineTuningOpen.set(!fineTuningOpen())">
          {{ fineTuningOpen() ? 'Ocultar ajuste fino' : 'Desplegar ajuste fino' }}
        </button>
      </div>

      <div class="grid-2">
        <div class="slider-group">
          <div class="slider-head">
            <label for="vat21">Consumo anual IVA General 21% (bienes y servicios)</label>
            <strong>{{ state.simulationInput().consumption.annual_spend_vat_general_eur | euroCurrency:0 }}</strong>
          </div>
          <input
            id="vat21"
            type="range"
            min="0"
            max="35000"
            step="250"
            [ngModel]="state.simulationInput().consumption.annual_spend_vat_general_eur"
            (ngModelChange)="updateConsumption('annual_spend_vat_general_eur', $event)" />
        </div>

        <div class="slider-group">
          <div class="slider-head">
            <label for="vat10">Consumo IVA Reducido 10% (hostelería, transporte)</label>
            <strong>{{ state.simulationInput().consumption.annual_spend_vat_reduced_eur | euroCurrency:0 }}</strong>
          </div>
          <input
            id="vat10"
            type="range"
            min="0"
            max="20000"
            step="200"
            [ngModel]="state.simulationInput().consumption.annual_spend_vat_reduced_eur"
            (ngModelChange)="updateConsumption('annual_spend_vat_reduced_eur', $event)" />
        </div>
      </div>

      @if (fineTuningOpen()) {
        <div class="grid-2" style="margin-top: 1rem; padding-top: 1rem; border-top: 1px solid var(--color-border-subtle);">
          <div class="slider-group">
            <div class="slider-head">
              <label for="vat4">
                Primera necesidad y cultura (IVA 4%)
                <civitas-source-popover
                  [source]="vatSuperReducedSource"
                  governingBody="Cortes Generales (Ley 37/1992, art. 91.Dos.1)"
                  fiscalYear="2025/2026" />
              </label>
              <strong>{{ state.simulationInput().consumption.annual_spend_vat_super_reduced_eur | euroCurrency:0 }}</strong>
            </div>
            <input
              id="vat4"
              type="range"
              min="0"
              max="10000"
              step="100"
              [ngModel]="state.simulationInput().consumption.annual_spend_vat_super_reduced_eur"
              (ngModelChange)="updateConsumption('annual_spend_vat_super_reduced_eur', $event)" />
          </div>

          <div class="slider-group">
            <div class="slider-head">
              <label for="fuel-liters">Carburante anual ({{ state.simulationInput().consumption.annual_fuel_liters }} L)</label>
              <select
                class="field-control field-control--compact"
                aria-label="Tipo de carburante"
                [ngModel]="state.simulationInput().consumption.fuel_type"
                (ngModelChange)="updateFuelType($event)">
                <option value="GASOLINE">Gasolina</option>
                <option value="DIESEL">Gasóleo A</option>
              </select>
            </div>
            <input
              id="fuel-liters"
              type="range"
              min="0"
              max="3000"
              step="50"
              [ngModel]="state.simulationInput().consumption.annual_fuel_liters"
              (ngModelChange)="updateConsumption('annual_fuel_liters', $event)" />
          </div>

          <div class="slider-group">
            <div class="slider-head">
              <label for="elec">Factura eléctrica anual (IIEE 5,1127% sobre base)</label>
              <strong>{{ state.simulationInput().consumption.annual_electricity_bill_eur | euroCurrency:0 }}</strong>
            </div>
            <input
              id="elec"
              type="range"
              min="0"
              max="3600"
              step="60"
              [ngModel]="state.simulationInput().consumption.annual_electricity_bill_eur"
              (ngModelChange)="updateConsumption('annual_electricity_bill_eur', $event)" />
          </div>

          <div class="slider-group">
            <div class="slider-head">
              <label for="alc">Alcohol y tabaco anual (gasto)</label>
              <strong>{{ state.simulationInput().consumption.annual_alcohol_tobacco_spend_eur | euroCurrency:0 }}</strong>
            </div>
            <input
              id="alc"
              type="range"
              min="0"
              max="3000"
              step="50"
              [ngModel]="state.simulationInput().consumption.annual_alcohol_tobacco_spend_eur"
              (ngModelChange)="updateConsumption('annual_alcohol_tobacco_spend_eur', $event)" />
          </div>

          <div>
            <label class="inline-check">
              <input
                type="checkbox"
                [ngModel]="state.simulationInput().has_property"
                (ngModelChange)="state.updateInput({ has_property: $event })" />
              Propietario de vivienda urbana (IBI Municipal)
            </label>
            @if (state.simulationInput().has_property) {
              <input
                type="number"
                min="0"
                step="5000"
                class="field-control"
                aria-label="Valor catastral en euros"
                [ngModel]="state.simulationInput().cadastral_value_eur"
                (ngModelChange)="state.updateInput({ cadastral_value_eur: $event })" />
            }
          </div>

          <div>
            <label class="field-label" for="ivtm-select">
              Vehículo · Potencia fiscal (CVF)
              <civitas-source-popover
                [source]="ivtmCvfSource"
                governingBody="Ayuntamiento (Ordenanza IVTM) · RDL 2/2004"
                fiscalYear="2025/2026" />
            </label>
            <select
              id="ivtm-select"
              class="field-control"
              [ngModel]="state.simulationInput().vehicle_cvf_bracket"
              (ngModelChange)="state.updateInput({ vehicle_cvf_bracket: $event })">
              @for (opt of state.activeDefaults()?.municipal_defaults?.ivtm_options ?? []; track opt.bracket_code) {
                <option [value]="opt.bracket_code">
                  {{ opt.display_label }} ({{ opt.fixed_annual_quota_eur | euroCurrency }})
                </option>
              }
            </select>
          </div>
        </div>
      }

      <div class="actions">
        <button
          type="button"
          class="btn btn--primary"
          [disabled]="state.isCalculating()"
          (click)="state.runSimulation()">
          {{ state.isCalculating() ? 'Calculando...' : 'Recalcular ahora e Impacto Tangible' }}
        </button>
      </div>
    </section>
  `,
  styles: [`
    .section-head {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      flex-wrap: wrap;
      gap: 0.75rem;
      margin-bottom: 1rem;
      h2 { margin: 0; font-size: 1.1rem; color: var(--color-primary); }
    }
    .subtitle { margin: 0.25rem 0 0; font-size: 0.82rem; color: var(--color-text-muted); }
    .slider-group {
      display: flex;
      flex-direction: column;
      gap: 0.35rem;
      input[type="range"] { width: 100%; accent-color: var(--color-primary); }
    }
    .slider-head {
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-size: 0.84rem;
      color: var(--color-text-secondary);
      gap: 0.5rem;
    }
    .field-label { display: block; font-size: 0.84rem; font-weight: 600; margin-bottom: 0.35rem; }
    .field-control {
      width: 100%;
      padding: 0.5rem 0.65rem;
      border-radius: var(--radius-sm);
      border: 1px solid var(--color-border-control);
      font-size: 0.9rem;
      background: #ffffff;
      color: var(--color-text);
      &--compact {
        width: auto;
        padding: 0.25rem 0.5rem;
        font-size: 0.82rem;
      }
    }
    .inline-check {
      display: flex;
      align-items: center;
      gap: 0.5rem;
      font-size: 0.85rem;
      font-weight: 600;
      margin-bottom: 0.5rem;
    }
    .actions {
      display: flex;
      justify-content: flex-end;
      margin-top: 1.25rem;
    }
  `],
})
export class HybridConsumptionSlidersComponent {
  readonly state = inject(SimulationStateService);
  readonly fineTuningOpen = signal<boolean>(false);

  /** Base legal del tipo superreducido del 4 % (alimentos básicos, libros, medicamentos, etc.). */
  readonly vatSuperReducedSource: SourceReference = {
    code: 'BOE-LIVA-ART91-TIPO-4',
    title: 'IVA superreducido 4 %: alimentos básicos, libros y otros bienes de primera necesidad',
    legal_citation:
      'Art. 91.Dos.1 Ley 37/1992 del IVA: pan, harina, leche, huevos, frutas, verduras, legumbres, ' +
      'tubérculos y cereales; libros, periódicos y revistas no publicitarios (también en formato digital); ' +
      'medicamentos de uso humano; prótesis y sillas de ruedas; viviendas de protección oficial.',
    official_url: 'https://www.boe.es/buscar/act.php?id=BOE-A-1992-28740',
    publisher: 'Boletín Oficial del Estado (BOE)',
    fiscal_year: '2025/2026',
  };

  /** Explicación sencilla de los CVF e IVTM para el usuario. */
  readonly ivtmCvfSource: SourceReference = {
    code: 'BOE-TRLRHL-ART95-IVTM',
    title: '¿Qué es la potencia fiscal (CVF) y el impuesto de circulación?',
    legal_citation:
      'Los CVF (caballos fiscales) no son la potencia real de tu coche en CV, sino un número que ' +
      'calcula el tamaño del motor para decidir cuánto pagas cada año por el impuesto de circulación ' +
      '(IVTM) en tu ayuntamiento. Puedes ver tus CVF exactos en el permiso de circulación o la ficha ' +
      'técnica (un coche compacto normal suele tener entre 8 y 12 CVF).',
    official_url: 'https://www.boe.es/buscar/act.php?id=BOE-A-2004-4214',
    publisher: 'Boletín Oficial del Estado (RDL 2/2004, art. 95)',
    fiscal_year: '2025/2026',
  };

  updateConsumption(field: keyof ConsumptionInput, value: number): void {
    const current = this.state.simulationInput().consumption;
    this.state.updateInput({
      consumption: {
        ...current,
        [field]: Number(value) || 0,
      },
    });
  }

  updateFuelType(fuelType: FuelType): void {
    const current = this.state.simulationInput().consumption;
    this.state.updateInput({
      consumption: {
        ...current,
        fuel_type: fuelType,
      },
    });
  }
}
