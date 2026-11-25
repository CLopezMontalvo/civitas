import { CommonModule } from '@angular/common';
import {
  AfterViewInit,
  Component,
  ElementRef,
  HostListener,
  OnDestroy,
  OnInit,
  inject,
  input,
  output,
  signal,
  viewChild,
} from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router } from '@angular/router';
import { SavedSimulationRecord } from '../../core/models/fiscal.models';
import { AuthService } from '../../core/services/auth.service';
import { SimulationStateService } from '../../core/services/simulation-state.service';
import { EuroCurrencyPipe } from '../../shared/pipes/euro-currency.pipe';

@Component({
  selector: 'civitas-auth-modal',
  standalone: true,
  imports: [CommonModule, FormsModule, EuroCurrencyPipe],
  template: `
    <div class="modal-backdrop" (click)="close()">
      <div
        #modalPanel
        class="modal-panel card"
        role="dialog"
        aria-modal="true"
        aria-labelledby="auth-modal-title"
        tabindex="-1"
        (click)="$event.stopPropagation()"
        (keydown)="onModalKeydown($event)">
        <div class="modal-head">
          <h2 id="auth-modal-title">
            {{ auth.isAuthenticated() ? 'Historial Guardado' : 'Cuenta Voluntaria (RGPD)' }}
          </h2>
          <button
            type="button"
            class="close-btn"
            aria-label="Cerrar ventana modal"
            (click)="close()">
            ×
          </button>
        </div>

        @if (!auth.isAuthenticated()) {
          <p class="rgpd-note">
            La simulación en CIVITAS es <strong>100% anónima por defecto</strong> (guardada en tu navegador).
            Crea una cuenta opcional solo si deseas sincronizar tu historial y comparar ejercicios fiscales.
          </p>

          <div class="mode-tabs" role="tablist" aria-label="Modo de acceso">
            <button
              id="auth-tab-login"
              type="button"
              role="tab"
              [attr.aria-selected]="mode() === 'LOGIN'"
              aria-controls="auth-tabpanel"
              [class.active]="mode() === 'LOGIN'"
              (click)="mode.set('LOGIN')">
              Entrar
            </button>
            <button
              id="auth-tab-register"
              type="button"
              role="tab"
              [attr.aria-selected]="mode() === 'REGISTER'"
              aria-controls="auth-tabpanel"
              [class.active]="mode() === 'REGISTER'"
              (click)="mode.set('REGISTER')">
              Registrarme
            </button>
          </div>

          <div
            id="auth-tabpanel"
            role="tabpanel"
            [attr.aria-labelledby]="mode() === 'LOGIN' ? 'auth-tab-login' : 'auth-tab-register'">
            <form (ngSubmit)="submit()" class="auth-form">
              <label>
                <span>Correo electrónico</span>
                <input
                  #emailInput
                  type="email"
                  required
                  autocomplete="email"
                  [(ngModel)]="email"
                  name="email" />
              </label>
              <label>
                <span>Contraseña (mín. 8 caracteres)</span>
                <input
                  type="password"
                  required
                  minlength="8"
                  autocomplete="current-password"
                  [(ngModel)]="password"
                  name="password" />
              </label>
              @if (errorMsg()) {
                <p class="error-msg" role="alert">{{ errorMsg() }}</p>
              }
              <button type="submit" class="btn btn--primary">
                {{ mode() === 'LOGIN' ? 'Iniciar sesión' : 'Crear cuenta voluntaria' }}
              </button>
            </form>
          </div>
        } @else {
          <p class="rgpd-note">Sesión activa: <strong>{{ auth.userEmail() }}</strong></p>

          @if (auth.savedSimulations().length === 0) {
            <p class="empty-msg">Todavía no has guardado simulaciones en tu historial.</p>
          } @else {
            <div class="history-list">
              @for (item of auth.savedSimulations(); track item.id) {
                <div class="history-item">
                  <div>
                    <strong>{{ item.taxpayer_profile }} · {{ item.fiscal_year }}</strong>
                    <small>{{ item.created_at | date:'short' }}</small>
                  </div>
                  <div class="history-item__right">
                    <strong>{{ item.result_payload.tier_distribution.total_taxes_eur | euroCurrency }}</strong>
                    <button
                      type="button"
                      class="btn btn--ghost btn--xs"
                      (click)="restoreSimulation(item)">
                      Cargar
                    </button>
                  </div>
                </div>
              }
            </div>
          }
        }
      </div>
    </div>
  `,
  styles: [`
    .modal-backdrop {
      position: fixed;
      inset: 0;
      background: rgba(15, 23, 42, 0.55);
      display: flex;
      align-items: center;
      justify-content: center;
      z-index: 100;
      padding: 1rem;
    }
    .modal-panel { width: min(500px, 100%); max-height: 85vh; overflow-y: auto; outline: none; }
    .modal-head {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 0.75rem;
      h2 { margin: 0; font-size: 1.15rem; color: var(--color-primary); }
    }
    .close-btn {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      min-width: 32px;
      min-height: 32px;
      border: none;
      background: transparent;
      font-size: 1.5rem;
      cursor: pointer;
      color: var(--color-text-muted);
      border-radius: var(--radius-sm);
      &:hover { background: var(--color-surface-subtle); color: var(--color-text); }
    }
    .rgpd-note { font-size: 0.85rem; color: var(--color-text-secondary); margin: 0 0 1rem; }
    .mode-tabs {
      display: flex;
      gap: 0.5rem;
      margin-bottom: 1rem;
      button {
        flex: 1;
        padding: 0.5rem;
        border: 1px solid var(--color-border-control);
        border-radius: var(--radius-sm);
        background: var(--color-surface-subtle);
        color: var(--color-text);
        font-weight: 600;
        cursor: pointer;
        &.active { background: var(--color-primary); color: #fff; border-color: var(--color-primary); }
      }
    }
    .auth-form {
      display: flex;
      flex-direction: column;
      gap: 0.75rem;
      label {
        display: flex;
        flex-direction: column;
        gap: 0.25rem;
        font-size: 0.84rem;
        font-weight: 600;
        input {
          padding: 0.55rem 0.75rem;
          border-radius: var(--radius-sm);
          border: 1px solid var(--color-border-control);
          font-size: 0.95rem;
        }
      }
    }
    .error-msg { margin: 0; color: var(--color-danger); font-size: 0.84rem; font-weight: 600; }
    .empty-msg { font-size: 0.88rem; color: var(--color-text-muted); }
    .history-list { display: flex; flex-direction: column; gap: 0.5rem; }
    .history-item {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 0.75rem;
      padding: 0.65rem;
      border-radius: var(--radius-sm);
      background: var(--color-surface-subtle);
      border: 1px solid var(--color-border-subtle);
      small { display: block; font-size: 0.74rem; color: var(--color-text-muted); }
    }
    .history-item__right {
      display: flex;
      align-items: center;
      gap: 0.65rem;
    }
    .btn--xs { padding: 0.3rem 0.6rem; font-size: 0.78rem; }
  `],
})
export class AuthModalComponent implements OnInit, AfterViewInit, OnDestroy {
  readonly auth = inject(AuthService);
  private readonly simState = inject(SimulationStateService);
  private readonly router = inject(Router);
  private readonly modalPanel = viewChild<ElementRef<HTMLElement>>('modalPanel');
  private readonly emailInput = viewChild<ElementRef<HTMLInputElement>>('emailInput');

  readonly returnFocusEl = input<HTMLElement | null>(null);
  readonly closeModal = output<void>();

  readonly mode = signal<'LOGIN' | 'REGISTER'>('LOGIN');
  readonly errorMsg = signal<string | null>(null);
  email = '';
  password = '';

  ngOnInit(): void {
    if (this.auth.isAuthenticated()) {
      this.auth.refreshHistory();
    }
  }

  ngAfterViewInit(): void {
    setTimeout(() => {
      const emailEl = this.emailInput()?.nativeElement;
      if (emailEl) {
        emailEl.focus();
      } else {
        this.modalPanel()?.nativeElement.focus();
      }
    }, 0);
  }

  ngOnDestroy(): void {
    this.returnFocusEl()?.focus();
  }

  @HostListener('document:keydown.escape')
  onEscapeKey(): void {
    this.close();
  }

  onModalKeydown(event: KeyboardEvent): void {
    if (event.key !== 'Tab') return;
    const panel = this.modalPanel()?.nativeElement;
    if (!panel) return;
    const focusables = Array.from(
      panel.querySelectorAll<HTMLElement>(
        'a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), [tabindex]:not([tabindex="-1"])'
      )
    );
    if (focusables.length === 0) return;
    const first = focusables[0];
    const last = focusables[focusables.length - 1];
    if (event.shiftKey && document.activeElement === first) {
      event.preventDefault();
      last.focus();
    } else if (!event.shiftKey && document.activeElement === last) {
      event.preventDefault();
      first.focus();
    }
  }

  close(): void {
    this.closeModal.emit();
  }

  restoreSimulation(item: SavedSimulationRecord): void {
    this.simState.loadSavedSimulation(item);
    this.close();
    this.router.navigate(['/simulador']);
  }

  submit(): void {
    this.errorMsg.set(null);
    const req$ =
      this.mode() === 'LOGIN'
        ? this.auth.login(this.email, this.password)
        : this.auth.register(
            this.email,
            this.password,
            this.simState.simulationInput().municipality_code
          );

    req$.subscribe({
      next: () => this.close(),
      error: (err) => {
        this.errorMsg.set(err?.error?.detail ?? 'No se pudo completar la autenticación.');
      },
    });
  }
}
