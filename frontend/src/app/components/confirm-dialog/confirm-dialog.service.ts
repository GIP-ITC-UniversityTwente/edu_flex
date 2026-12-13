import { Injectable, Signal, signal } from '@angular/core';

export interface ConfirmDialogOptions {
  title?: string;
  message: string;
  confirmLabel?: string;
  cancelLabel?: string;
  variant?: 'danger' | 'warning' | 'info';
}

interface DialogState {
  open: boolean;
  options: ConfirmDialogOptions | null;
  resolve: ((value: boolean) => void) | null;
}

@Injectable({ providedIn: 'root' })
export class ConfirmDialogService {
  private _state = signal<DialogState>({
    open: false,
    options: null,
    resolve: null,
  });

  readonly state: Signal<DialogState> = this._state.asReadonly();

  confirm(options: ConfirmDialogOptions): Promise<boolean> {
    return new Promise((resolve) => {
      this._state.set({ open: true, options, resolve });
    });
  }

  respond(value: boolean): void {
    const current = this._state();
    if (current.resolve) {
      current.resolve(value);
    }
    this._state.set({ open: false, options: null, resolve: null });
  }
}
