import { Component, inject, Inject, PLATFORM_ID, OnInit, OnDestroy } from '@angular/core';
import { CommonModule, isPlatformBrowser } from '@angular/common';
import { ConfirmDialogService } from './confirm-dialog.service';

@Component({
  selector: 'app-confirm-dialog',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './confirm-dialog.html',
  styleUrl: './confirm-dialog.scss',
  host: {
    class: 'contents',
  },
})
export class ConfirmDialogComponent implements OnInit, OnDestroy {
  private service = inject(ConfirmDialogService);
  readonly state = this.service.state;
  private isBrowser: boolean;

  constructor(@Inject(PLATFORM_ID) private platformId: object) {
    this.isBrowser = isPlatformBrowser(this.platformId);
  }

  private onKeydown = (e: KeyboardEvent) => {
    if (!this.state().open) return;
    if (e.key === 'Escape') this.cancel();
    if (e.key === 'Enter') this.confirm();
  };

  ngOnInit(): void {
    if (this.isBrowser) document.addEventListener('keydown', this.onKeydown);
  }

  ngOnDestroy(): void {
    if (this.isBrowser) document.removeEventListener('keydown', this.onKeydown);
  }

  confirm(): void {
    this.service.respond(true);
  }

  cancel(): void {
    this.service.respond(false);
  }

  defaultTitle(variant?: string): string {
    switch (variant) {
      case 'danger':
        return 'Are you sure?';
      case 'warning':
        return 'Heads up';
      default:
        return 'Confirm action';
    }
  }

  accentClass(variant?: string): string {
    switch (variant) {
      case 'danger':
        return 'bg-red-500';
      case 'warning':
        return 'bg-amber-400';
      default:
        return 'bg-blue-500';
    }
  }

  iconBgClass(variant?: string): string {
    switch (variant) {
      case 'danger':
        return 'bg-red-50 dark:bg-red-950';
      case 'warning':
        return 'bg-amber-50 dark:bg-amber-950';
      default:
        return 'bg-blue-50 dark:bg-blue-950';
    }
  }

  iconColorClass(variant?: string): string {
    switch (variant) {
      case 'danger':
        return 'text-red-500';
      case 'warning':
        return 'text-amber-500';
      default:
        return 'text-blue-500';
    }
  }

  confirmButtonClass(variant?: string): string {
    switch (variant) {
      case 'danger':
        return 'bg-red-600 hover:bg-red-700 focus-visible:outline-red-600';
      case 'warning':
        return 'bg-amber-500 hover:bg-amber-600 focus-visible:outline-amber-500';
      default:
        return 'bg-blue-600 hover:bg-blue-700 focus-visible:outline-blue-600';
    }
  }
}
