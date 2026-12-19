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
        <a routerLink="/" class="navbar__brand" aria-label="CIVITAS Inicio">
          <span class="navbar__logo">CIVITAS</span>
          <span class="navbar__subtitle">Transparencia Fiscal 2025/2026</span>
        </a>

        <nav class="navbar__links" aria-label="Navegación principal de escritorio">
          <a routerLink="/" routerLinkActive="active" [routerLinkActiveOptions]="{ exact: true }">Inicio</a>
          <a routerLink="/simulador" routerLinkActive="active">Simulador Fiscal</a>
          <a routerLink="/impacto" routerLinkActive="active">Impacto Tangible</a>
          <a routerLink="/simulador-inverso" routerLinkActive="active">¿Y sin lo público?</a>
          <a routerLink="/cambios-normativos" routerLinkActive="active">Cambios 2025/2026</a>
        </nav>

        <div class="navbar__auth">
          @if (auth.isAuthenticated()) {
            <span class="navbar__user" title="{{ auth.userEmail() }}">{{ auth.userEmail() }}</span>
            <button type="button" class="btn btn--ghost navbar__btn" (click)="emitAuth($event)" aria-label="Abrir historial de simulaciones">
              <svg class="navbar__btn-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <circle cx="12" cy="12" r="10"></circle>
                <polyline points="12 6 12 12 16 14"></polyline>
              </svg>
              <span>Historial</span>
            </button>
            <button type="button" class="btn btn--ghost navbar__btn navbar__btn--logout" (click)="auth.logout()" aria-label="Cerrar sesión">Salir</button>
          } @else {
            <button type="button" class="btn btn--ghost navbar__btn" (click)="emitAuth($event)" aria-label="Abrir modal de guardar cuenta o acceder">
              <svg class="navbar__btn-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path>
                <circle cx="12" cy="7" r="4"></circle>
              </svg>
              <span class="navbar__btn-text--desktop">Modo Anónimo · Guardar Cuenta</span>
              <span class="navbar__btn-text--mobile">Guardar</span>
            </button>
          }
        </div>
      </div>
    </header>

    <!-- Barra de navegación inferior fija para móvil (Mobile First Ergonomics & WCAG 2.2) -->
    <nav class="bottom-nav" aria-label="Navegación principal móvil">
      <a routerLink="/" routerLinkActive="active" [routerLinkActiveOptions]="{ exact: true }" class="bottom-nav__item">
        <svg class="bottom-nav__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path d="M3 10.5L12 3l9 7.5"></path>
          <path d="M5 9.5V20a1 1 0 0 0 1 1h4v-6h4v6h4a1 1 0 0 0 1-1V9.5"></path>
        </svg>
        <span class="bottom-nav__label">Inicio</span>
      </a>

      <a routerLink="/simulador" routerLinkActive="active" class="bottom-nav__item">
        <svg class="bottom-nav__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <rect x="4" y="2" width="16" height="20" rx="2"></rect>
          <line x1="8" y1="6" x2="16" y2="6"></line>
          <line x1="16" y1="14" x2="16" y2="18"></line>
          <path d="M16 10h.01"></path>
          <path d="M12 10h.01"></path>
          <path d="M8 10h.01"></path>
          <path d="M12 14h.01"></path>
          <path d="M8 14h.01"></path>
          <path d="M12 18h.01"></path>
          <path d="M8 18h.01"></path>
        </svg>
        <span class="bottom-nav__label">Simulador</span>
      </a>

      <a routerLink="/impacto" routerLinkActive="active" class="bottom-nav__item">
        <svg class="bottom-nav__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"></path>
          <path d="m9 12 2 2 4-4"></path>
        </svg>
        <span class="bottom-nav__label">Impacto</span>
      </a>

      <a routerLink="/simulador-inverso" routerLinkActive="active" class="bottom-nav__item">
        <svg class="bottom-nav__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path d="M3 6h18"></path>
          <path d="M12 3v18"></path>
          <path d="m6 8-3 5h6l-3-5z"></path>
          <path d="m18 8-3 5h6l-3-5z"></path>
          <path d="M6 19h12"></path>
        </svg>
        <span class="bottom-nav__label">Sin lo público</span>
      </a>

      <a routerLink="/cambios-normativos" routerLinkActive="active" class="bottom-nav__item">
        <svg class="bottom-nav__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"></path>
          <path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"></path>
          <path d="M8 7h8"></path>
          <path d="M8 11h6"></path>
        </svg>
        <span class="bottom-nav__label">Reformas</span>
      </a>
    </nav>
  `,
  styles: [`
    .navbar {
      background: var(--color-chrome-bg);
      border-bottom: 1px solid var(--color-chrome-border);
      position: sticky;
      top: 0;
      z-index: 40;
      box-shadow: 0 4px 20px -2px rgba(11, 30, 51, 0.28);
    }
    .navbar__inner {
      display: flex;
      align-items: stretch;
      justify-content: space-between;
      gap: 0.75rem 1.25rem;
      min-height: 68px;
      padding-top: 0;
      padding-bottom: 0;
    }
    .navbar__brand {
      display: flex;
      flex-direction: column;
      justify-content: center;
      align-self: center;
      text-decoration: none;
      flex-shrink: 0;
    }
    .navbar__logo {
      font-size: 1.3rem;
      font-weight: 800;
      letter-spacing: 0.05em;
      color: #ffffff;
      line-height: 1.1;
    }
    .navbar__subtitle {
      font-size: 0.72rem;
      color: var(--color-chrome-accent);
      font-weight: 600;
      letter-spacing: 0.02em;
    }
    .navbar__links {
      display: flex;
      align-items: stretch;
      align-self: stretch;
      justify-content: center;
      flex-wrap: nowrap;
      gap: 0;
      a {
        display: flex;
        align-items: center;
        height: 100%;
        padding: 0 1.25rem;
        border-radius: 0;
        text-decoration: none;
        font-weight: 600;
        font-size: 0.9rem;
        white-space: nowrap;
        color: var(--color-chrome-text-muted);
        transition: background-color 0.15s ease, color 0.15s ease, border-color 0.15s ease;
        border-bottom: 3px solid transparent;

        &:hover {
          background: var(--color-chrome-hover);
          color: #ffffff;
        }
        &.active {
          background: rgba(255, 255, 255, 0.16);
          color: #ffffff;
          border-bottom-color: var(--color-chrome-accent);
        }
      }
    }
    @media (max-width: 1100px) {
      .navbar__links a {
        padding: 0 0.8rem;
        font-size: 0.85rem;
      }
    }
    .navbar__auth {
      display: flex;
      align-items: center;
      align-self: center;
      gap: 0.5rem;
      flex-shrink: 0;
    }
    .navbar__btn {
      display: inline-flex;
      align-items: center;
      gap: 0.4rem;
      padding: 0.45rem 0.85rem;
      font-size: 0.84rem;
      white-space: nowrap;
      width: auto;
      background: rgba(255, 255, 255, 0.08);
      border: 1px solid rgba(255, 255, 255, 0.25);
      color: #ffffff;
      border-radius: var(--radius-sm);

      &:hover {
        background: rgba(255, 255, 255, 0.18);
        border-color: rgba(255, 255, 255, 0.45);
        color: #ffffff;
      }
    }
    .navbar__btn-icon {
      width: 15px;
      height: 15px;
      stroke-width: 2;
    }
    .navbar__btn-text--desktop {
      display: inline;
    }
    .navbar__btn-text--mobile {
      display: none;
    }
    .navbar__user {
      font-size: 0.8rem;
      color: var(--color-chrome-text-muted);
      max-width: 180px;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }

    /* Barra de navegación inferior fija para móvil */
    .bottom-nav {
      display: none;
    }

    @media (max-width: 768px) {
      .navbar__inner {
        padding-top: 0.55rem;
        padding-bottom: 0.55rem;
      }
      .navbar__logo {
        font-size: 1.15rem;
      }
      .navbar__subtitle {
        font-size: 0.65rem;
      }
      .navbar__links {
        display: none; /* Se ocultan los enlaces superiores en móvil */
      }
      .navbar__user {
        display: none; /* Se oculta el email largo en cabecera móvil */
      }
      .navbar__btn-text--desktop {
        display: none;
      }
      .navbar__btn-text--mobile {
        display: inline;
      }
      .navbar__btn {
        padding: 0.35rem 0.65rem;
        font-size: 0.8rem;
      }

      .bottom-nav {
        display: flex;
        position: fixed;
        bottom: 0;
        left: 0;
        right: 0;
        z-index: 50;
        background: var(--color-chrome-bg);
        border-top: 1px solid var(--color-chrome-border);
        box-shadow: 0 -4px 18px rgba(11, 30, 51, 0.35);
        padding: 0.35rem 0.5rem calc(0.35rem + env(safe-area-inset-bottom, 0px));
        justify-content: space-around;
        align-items: stretch;
      }
      .bottom-nav__item {
        flex: 1;
        min-width: 0;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        gap: 0.2rem;
        min-height: 48px;
        padding: 0.3rem 0.2rem;
        border-radius: var(--radius-sm);
        text-decoration: none;
        color: var(--color-chrome-text-muted);
        transition: color 0.15s ease, background-color 0.15s ease, transform 0.1s ease;
        position: relative;

        &:active {
          transform: scale(0.94);
        }
        &:hover {
          color: #ffffff;
          background: var(--color-chrome-hover);
        }
        &.active {
          color: var(--color-chrome-accent);
          font-weight: 700;

          &::before {
            content: '';
            position: absolute;
            top: -0.35rem;
            left: 20%;
            right: 20%;
            height: 2.5px;
            background: var(--color-chrome-accent);
            border-radius: 999px;
          }
        }
      }
      .bottom-nav__icon {
        width: 21px;
        height: 21px;
        stroke-width: 2.2;
        flex-shrink: 0;
      }
      .bottom-nav__label {
        font-size: 0.68rem;
        line-height: 1.1;
        white-space: nowrap;
        text-overflow: ellipsis;
        overflow: hidden;
        max-width: 100%;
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
