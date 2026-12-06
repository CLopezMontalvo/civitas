import { CommonModule } from '@angular/common';
import { Component, signal } from '@angular/core';
import { RouterLink, RouterOutlet } from '@angular/router';
import { AuthModalComponent } from './features/auth/auth-modal.component';
import { NavbarComponent } from './shared/components/navbar/navbar.component';

@Component({
  selector: 'civitas-root',
  standalone: true,
  imports: [CommonModule, RouterLink, RouterOutlet, NavbarComponent, AuthModalComponent],
  template: `
    <a class="skip-link" href="#main-content">Saltar al contenido principal</a>
    <civitas-navbar (openAuth)="openAuthModal($event)" />
    <main id="main-content" tabindex="-1">
      <router-outlet />
    </main>
    <footer class="civitas-footer">
      <div class="civitas-container footer-content">
        <nav class="footer-nav" aria-label="Navegación secundaria del pie de página">
          <a routerLink="/">Inicio</a>
          <span class="sep" aria-hidden="true">·</span>
          <a routerLink="/simulador">Simulador Fiscal</a>
          <span class="sep" aria-hidden="true">·</span>
          <a routerLink="/impacto">Impacto Tangible</a>
          <span class="sep" aria-hidden="true">·</span>
          <a routerLink="/simulador-inverso">¿Y sin lo público?</a>
          <span class="sep" aria-hidden="true">·</span>
          <a routerLink="/cambios-normativos">Cambios Normativos 2025/2026</a>
          <span class="sep" aria-hidden="true">·</span>
          <a href="#main-content" class="back-to-top">↑ Subir</a>
        </nav>
        <p class="footer-legal">
          CIVITAS · Transparencia Fiscal y Presupuestaria (España 2025/2026) · Datos trazables a BOE, AEAT, TGSS, IGAE, INE, BOIB, BOJA y Ordenanzas Municipales.
        </p>
      </div>
    </footer>

    @if (authModalOpen()) {
      <civitas-auth-modal
        [returnFocusEl]="lastAuthTrigger()"
        (closeModal)="authModalOpen.set(false)" />
    }
  `,
  styles: [`
    main { min-height: calc(100vh - 140px); padding-bottom: 2.5rem; outline: none; }
    .civitas-footer {
      border-top: 1px solid var(--color-chrome-border);
      background: var(--color-chrome-bg);
      font-size: 0.82rem;
      color: var(--color-chrome-text-muted);
      padding: 2.25rem 0 2.5rem;
    }
    @media (max-width: 768px) {
      main {
        padding-bottom: calc(5rem + env(safe-area-inset-bottom, 0px));
      }
      .civitas-footer {
        padding-bottom: calc(5.5rem + env(safe-area-inset-bottom, 0px));
      }
    }
    .footer-content {
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 0.85rem;
      text-align: center;
    }
    .footer-nav {
      display: flex;
      align-items: center;
      justify-content: center;
      flex-wrap: wrap;
      gap: 0.5rem 0.75rem;
      font-weight: 600;
      font-size: 0.88rem;

      a {
        color: var(--color-chrome-text-muted);
        text-decoration: none;
        padding: 0.25rem 0.5rem;
        border-radius: var(--radius-sm);
        transition: color 0.15s ease, background-color 0.15s ease;

        &:hover, &:focus-visible {
          color: #ffffff;
          background: var(--color-chrome-hover);
          text-decoration: none;
        }
      }
    }
    .sep {
      color: #475569;
    }
    .back-to-top {
      color: var(--color-chrome-accent) !important;
      font-weight: 700;
    }
    .footer-legal {
      margin: 0;
      font-size: 0.78rem;
      color: #94a3b8;
      max-width: 850px;
      line-height: 1.5;
    }
  `],
})
export class AppComponent {
  readonly authModalOpen = signal<boolean>(false);
  readonly lastAuthTrigger = signal<HTMLElement | null>(null);

  openAuthModal(triggerEl?: HTMLElement | null): void {
    this.lastAuthTrigger.set(triggerEl ?? (document.activeElement as HTMLElement | null));
    this.authModalOpen.set(true);
  }
}
