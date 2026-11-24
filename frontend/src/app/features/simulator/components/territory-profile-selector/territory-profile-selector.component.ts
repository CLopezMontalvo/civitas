import { CommonModule } from '@angular/common';
import { Component, ElementRef, inject, viewChildren } from '@angular/core';
import { TaxpayerProfile } from '../../../../core/models/fiscal.models';
import { SimulationStateService } from '../../../../core/services/simulation-state.service';
import { GovernanceBadgeComponent } from '../../../../shared/components/governance-badge/governance-badge.component';
import { SourcePopoverComponent } from '../../../../shared/components/source-popover/source-popover.component';

@Component({
  selector: 'civitas-territory-profile-selector',
  standalone: true,
  imports: [CommonModule, SourcePopoverComponent, GovernanceBadgeComponent],
  template: `
    <section class="card">
      <div class="section-head">
        <h2>1. Territorio y Perfil de Contribuyente</h2>
        @if (state.selectedMunicipality(); as mun) {
          <div class="inline-meta">
            <civitas-governance-badge
              [governingBody]="mun.governing_body"
              [fiscalYear]="mun.fiscal_year" />
            <civitas-source-popover
              [source]="mun.source_reference"
              [governingBody]="mun.governing_body"
              [fiscalYear]="mun.fiscal_year" />
          </div>
        }
      </div>

      <div class="grid-2">
        <div>
          <label class="field-label" for="ccaa-select">Comunidad Autónoma</label>
          <select
            id="ccaa-select"
            class="field-control"
            [value]="state.selectedCommunityCode()"
            (change)="onCommunityChange($event)">
            @for (ccaa of state.autonomousCommunities(); track ccaa.code) {
              <option [value]="ccaa.code">{{ ccaa.name }}</option>
            }
          </select>
          @if (state.selectedCommunity(); as ccaa) {
            <p class="helper-text">
              {{ ccaa.governing_body }}
              <civitas-source-popover
                [source]="ccaa.source_reference"
                [governingBody]="ccaa.governing_body"
                [fiscalYear]="ccaa.fiscal_year" />
            </p>
          }
        </div>

        <div>
          <label class="field-label" for="mun-select">Municipio Piloto (Ordenanza Local)</label>
          <select
            id="mun-select"
            class="field-control"
            [value]="state.simulationInput().municipality_code"
            (change)="onMunicipalityChange($event)">
            @for (mun of state.availableMunicipalities(); track mun.code) {
              <option [value]="mun.code">{{ mun.name }}</option>
            }
          </select>
        </div>
      </div>

      <div class="profiles-grid" role="radiogroup" aria-label="Perfil de contribuyente">
        @for (p of profiles; track p.id; let i = $index) {
          <button
            #radioBtn
            type="button"
            role="radio"
            class="profile-btn"
            [attr.aria-checked]="state.simulationInput().taxpayer_profile === p.id"
            [tabindex]="state.simulationInput().taxpayer_profile === p.id ? 0 : -1"
            [class.active]="state.simulationInput().taxpayer_profile === p.id"
            (click)="state.selectProfile(p.id)"
            (keydown)="onRadioKeydown($event, i)">
            <strong>{{ p.title }}</strong>
            <span>{{ p.subtitle }}</span>
          </button>
        }
      </div>
    </section>
  `,
  styles: [`
    .section-head {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 0.75rem;
      margin-bottom: 1rem;
      h2 { margin: 0; font-size: 1.1rem; color: var(--color-primary); }
    }
    .inline-meta { display: flex; align-items: center; }
    .field-label { display: block; font-size: 0.85rem; font-weight: 600; margin-bottom: 0.35rem; color: var(--color-text-secondary); }
    .field-control {
      width: 100%;
      padding: 0.55rem 0.75rem;
      border-radius: var(--radius-sm);
      border: 1px solid var(--color-border-control);
      font-size: 0.95rem;
      background: #fff;
      color: var(--color-text);
    }
    .helper-text { margin: 0.35rem 0 0; font-size: 0.78rem; color: var(--color-text-muted); }
    .profiles-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(min(100%, 210px), 1fr));
      gap: 0.75rem;
      margin-top: 1rem;
    }
    .profile-btn {
      display: flex;
      flex-direction: column;
      align-items: flex-start;
      text-align: left;
      gap: 0.25rem;
      padding: 0.75rem;
      border-radius: var(--radius-sm);
      border: 1px solid var(--color-border-control);
      background: var(--color-surface-subtle);
      cursor: pointer;
      strong { font-size: 0.9rem; color: var(--color-primary); }
      span { font-size: 0.76rem; color: var(--color-text-muted); }
      &.active {
        background: #eff6ff;
        border-color: var(--color-primary);
        box-shadow: inset 0 0 0 1px var(--color-primary);
      }
    }
  `],
})
export class TerritoryProfileSelectorComponent {
  readonly state = inject(SimulationStateService);
  private readonly radioButtons = viewChildren<ElementRef<HTMLButtonElement>>('radioBtn');

  readonly profiles: { id: TaxpayerProfile; title: string; subtitle: string }[] = [
    { id: 'EMPLOYEE', title: 'Cuenta Ajena', subtitle: 'Nómina + Seg. Social + IRPF' },
    { id: 'SELF_EMPLOYED', title: 'Autónomo (RETA)', subtitle: '15 tramos RDL 13/2022 + EDS' },
    { id: 'PENSIONER', title: 'Pensionista', subtitle: 'Pensión pública + mínimos edad' },
    { id: 'STUDENT_UNEMPLOYED', title: 'Sin rentas sujetas', subtitle: 'Estudiante / Desempleo: IVA + IIEE' },
  ];

  onCommunityChange(event: Event): void {
    const code = (event.target as HTMLSelectElement).value;
    this.state.selectCommunity(code);
  }

  onMunicipalityChange(event: Event): void {
    const code = (event.target as HTMLSelectElement).value;
    this.state.selectMunicipality(code);
  }

  onRadioKeydown(event: KeyboardEvent, index: number): void {
    let nextIndex = -1;
    if (event.key === 'ArrowRight' || event.key === 'ArrowDown') {
      nextIndex = (index + 1) % this.profiles.length;
    } else if (event.key === 'ArrowLeft' || event.key === 'ArrowUp') {
      nextIndex = (index - 1 + this.profiles.length) % this.profiles.length;
    }
    if (nextIndex >= 0) {
      event.preventDefault();
      this.state.selectProfile(this.profiles[nextIndex].id);
      this.radioButtons()[nextIndex]?.nativeElement.focus();
    }
  }
}
