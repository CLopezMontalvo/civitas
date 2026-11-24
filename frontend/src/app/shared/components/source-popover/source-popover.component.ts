import { CommonModule } from '@angular/common';
import {
  Component,
  ElementRef,
  HostListener,
  inject,
  input,
  signal,
  viewChild,
} from '@angular/core';
import { SourceReference } from '../../../core/models/fiscal.models';

let nextPopoverUid = 0;

@Component({
  selector: 'civitas-source-popover',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './source-popover.component.html',
  styleUrl: './source-popover.component.scss',
})
export class SourcePopoverComponent {
  private readonly hostRef = inject(ElementRef<HTMLElement>);
  private readonly triggerBtn = viewChild<ElementRef<HTMLButtonElement>>('triggerBtn');

  readonly source = input.required<SourceReference>();
  readonly governingBody = input<string>('');
  readonly fiscalYear = input<string>('2025/2026');

  readonly uid = ++nextPopoverUid;
  readonly popoverId = `civitas-source-popover-${this.uid}`;
  readonly titleId = `civitas-source-title-${this.uid}`;

  readonly isOpen = signal<boolean>(false);
  readonly popoverStyle = signal<Record<string, string>>({});
  private hoverTimer: ReturnType<typeof setTimeout> | null = null;

  togglePopover(event: MouseEvent): void {
    event.stopPropagation();
    const nextState = !this.isOpen();
    if (nextState) {
      this.updatePosition();
    }
    this.isOpen.set(nextState);
  }

  onMouseEnter(): void {
    this.clearHoverTimer();
    this.hoverTimer = setTimeout(() => {
      this.updatePosition();
      this.isOpen.set(true);
    }, 150);
  }

  onMouseLeave(): void {
    this.clearHoverTimer();
    this.hoverTimer = setTimeout(() => this.isOpen.set(false), 220);
  }

  onFocusOut(event: FocusEvent): void {
    const nextFocus = event.relatedTarget as Node | null;
    if (this.isOpen() && nextFocus && !this.hostRef.nativeElement.contains(nextFocus)) {
      this.close();
    }
  }

  close(): void {
    this.clearHoverTimer();
    this.isOpen.set(false);
  }

  @HostListener('document:keydown.escape')
  onEscapeKey(): void {
    if (this.isOpen()) {
      this.close();
      this.triggerBtn()?.nativeElement.focus();
    }
  }

  @HostListener('document:click', ['$event'])
  onOutsideClick(event: MouseEvent): void {
    if (this.isOpen() && !this.hostRef.nativeElement.contains(event.target as Node)) {
      this.close();
    }
  }

  @HostListener('window:scroll')
  @HostListener('window:resize')
  onViewportChange(): void {
    if (this.isOpen()) {
      this.updatePosition();
    }
  }

  private updatePosition(): void {
    const btnEl = this.triggerBtn()?.nativeElement ?? this.hostRef.nativeElement;
    const rect = btnEl.getBoundingClientRect();
    const vw = window.innerWidth;
    const vh = window.innerHeight;
    const padding = 12;
    const width = Math.min(320, vw - padding * 2);

    const idealLeft = rect.left + rect.width / 2 - width / 2;
    const clampedLeft = Math.max(padding, Math.min(idealLeft, vw - width - padding));

    const spaceAbove = rect.top - padding;
    const spaceBelow = vh - rect.bottom - padding;
    const openBelow = rect.top < 240 && spaceBelow >= spaceAbove;

    if (openBelow) {
      this.popoverStyle.set({
        left: `${clampedLeft}px`,
        width: `${width}px`,
        top: `${Math.min(rect.bottom + 8, vh - 120)}px`,
        bottom: 'auto',
        maxHeight: `${Math.max(140, spaceBelow - 8)}px`,
      });
    } else {
      this.popoverStyle.set({
        left: `${clampedLeft}px`,
        width: `${width}px`,
        bottom: `${Math.max(padding, vh - rect.top + 8)}px`,
        top: 'auto',
        maxHeight: `${Math.max(140, spaceAbove - 8)}px`,
      });
    }
  }

  private clearHoverTimer(): void {
    if (this.hoverTimer !== null) {
      clearTimeout(this.hoverTimer);
      this.hoverTimer = null;
    }
  }
}
