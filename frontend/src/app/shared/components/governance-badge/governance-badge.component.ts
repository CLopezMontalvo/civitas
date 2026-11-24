import { Component, input } from '@angular/core';

@Component({
  selector: 'civitas-governance-badge',
  standalone: true,
  template: `
    <span class="gov-badge">
      <span class="gov-badge__year">{{ fiscalYear() }}</span>
      <span class="gov-badge__body">{{ governingBody() }}</span>
    </span>
  `,
  styles: [`
    .gov-badge {
      display: inline-flex;
      align-items: center;
      gap: 0.4rem;
      font-size: 0.75rem;
      color: var(--color-text-secondary);
      background: var(--color-surface-subtle);
      border: 1px solid var(--color-border);
      border-radius: 999px;
      padding: 0.15rem 0.65rem 0.15rem 0.25rem;
    }
    .gov-badge__year {
      background: var(--color-primary);
      color: #fff;
      font-weight: 700;
      padding: 0.1rem 0.45rem;
      border-radius: 999px;
      font-size: 0.7rem;
    }
    .gov-badge__body {
      font-weight: 500;
    }
  `],
})
export class GovernanceBadgeComponent {
  readonly governingBody = input.required<string>();
  readonly fiscalYear = input<string>('2025/2026');
}
