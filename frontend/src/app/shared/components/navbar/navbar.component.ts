import { Component, inject, output } from '@angular/core';
import { RouterLink, RouterLinkActive } from '@angular/router';
import { AuthService } from '../../../core/services/auth.service';

@Component({
  selector: 'civitas-navbar',
  standalone: true,
  imports: [RouterLink, RouterLinkActive],
  template: `
    <header class="navbar">
      <div class="navbar__inner civitas-container">
        <a routerLink="/simulador" class="navbar__brand">
          <span class="navbar__logo">CIVITAS</span>
          <span class="navbar__subtitle">Transparencia Fiscal 2025/2026</span>
        </a>

        <nav class="navbar__links" aria-label="Navegación principal">
          <a routerLink="/simulador" routerLinkActive="active">Simulador Fiscal</a>
          <a routerLink="/impacto" routerLinkActive="active">Impacto Tangible</a>
          <a routerLink="/simulador-inverso" routerLinkActive="active">¿Y sin lo público?</a>
          <a routerLink="/cambios-normativos" routerLinkActive="active">Cambios 2025/2026</a>
        </nav>

        <div class="navbar__auth">
          @if (auth.isAuthenticated()) {
            <span class="navbar__user">{{ auth.userEmail() }}</span>
            <button type="button" class="btn btn--ghost navbar__btn" (click)="emitAuth($event)">Historial</button>
            <button type="button" class="btn btn--ghost navbar__btn" (click)="auth.logout()">Salir</button>
          } @else {
            <button type="button" class="btn btn--ghost navbar__btn" (click)="emitAuth($event)">
              Modo Anónimo · Guardar Cuenta
            </button>
          }
        </div>
      </div>
    </header>
  `,
  styles: [`
    .navbar {
      background: var(--color-surface);
      border-bottom: 1px solid var(--color-border);
      position: sticky;
      top: 0;
      z-index: 40;
      box-shadow: 0 1px 4px rgba(15, 41, 66, 0.04);
    }
    .navbar__inner {
      display: flex;
      align-items: center;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 0.75rem 1.25rem;
      padding-top: 0.7rem;
      padding-bottom: 0.7rem;
    }
    .navbar__brand {
      display: flex;
      flex-direction: column;
      text-decoration: none;
      flex-shrink: 0;
    }
    .navbar__logo {
      font-size: 1.25rem;
      font-weight: 800;
      letter-spacing: 0.04em;
      color: var(--color-primary);
      line-height: 1.1;
    }
    .navbar__subtitle {
      font-size: 0.72rem;
      color: var(--color-civic-emerald);
      font-weight: 600;
    }
    .navbar__links {
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 0.35rem;
      a {
        padding: 0.45rem 0.75rem;
        border-radius: var(--radius-sm);
        text-decoration: none;
        font-weight: 600;
        font-size: 0.88rem;
        white-space: nowrap;
        color: var(--color-text-secondary);
        transition: background-color 0.15s ease, color 0.15s ease;
        &:hover { background: var(--color-surface-subtle); color: var(--color-primary); }
        &.active { background: var(--color-primary); color: #ffffff; }
      }
    }
    .navbar__auth {
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 0.5rem;
    }
    .navbar__btn {
      padding: 0.45rem 0.85rem;
      font-size: 0.84rem;
      white-space: nowrap;
      width: auto;
    }
    .navbar__user {
      font-size: 0.8rem;
      color: var(--color-text-muted);
      max-width: 180px;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
    @media (max-width: 960px) {
      .navbar__links {
        order: 3;
        width: 100%;
        padding-top: 0.5rem;
        border-top: 1px solid var(--color-surface-subtle);
        overflow-x: auto;
        flex-wrap: nowrap;
        -webkit-overflow-scrolling: touch;
      }
    }
    @media (max-width: 520px) {
      .navbar__auth {
        width: 100%;
        justify-content: flex-start;
      }
      .navbar__btn {
        flex: 1 1 auto;
      }
    }
  `],
})
export class NavbarComponent {
  readonly auth = inject(AuthService);
  readonly openAuth = output<HTMLElement | null>();

  emitAuth(event: MouseEvent): void {
    this.openAuth.emit(event.currentTarget as HTMLElement | null);
  }
}
