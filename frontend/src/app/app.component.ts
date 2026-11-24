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
    main { min-height: calc(100vh - 140px); padding-bottom: 2rem; outline: none; }
    .civitas-footer {
      border-top: 1px solid var(--color-border);
      background: var(--color-surface);
      font-size: 0.8rem;
      color: var(--color-text-muted);
      padding: 1.25rem 0;
    }
    .footer-content {
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 0.65rem;
      text-align: center;
    }
    .footer-nav {
      display: flex;
      align-items: center;
      justify-content: center;
      flex-wrap: wrap;
      gap: 0.45rem 0.6rem;
      font-weight: 600;
      font-size: 0.85rem;

      a {
        color: var(--color-text-secondary);
        text-decoration: none;
        padding: 0.2rem 0.35rem;
        border-radius: var(--radius-sm);
        transition: color 0.15s ease;

        &:hover, &:focus-visible {
          color: var(--color-primary);
          text-decoration: underline;
        }
      }
    }
    .sep {
      color: var(--color-border-control);
    }
    .back-to-top {
      color: var(--color-civic-emerald) !important;
      font-weight: 700;
    }
    .footer-legal {
      margin: 0;
      font-size: 0.76rem;
      color: var(--color-text-muted);
      max-width: 850px;
      line-height: 1.45;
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
