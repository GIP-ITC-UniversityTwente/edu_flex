import { Injectable } from '@angular/core';
import { BehaviorSubject, Observable } from 'rxjs';

export interface Toast {
  id: string;
  type: 'success' | 'error' | 'warning' | 'info';
  message: string;
  duration?: number;
}

@Injectable({ providedIn: 'root' })
export class ToastService {
  // Holds the current list of toasts
  private toastsSubject = new BehaviorSubject<Toast[]>([]);
  public toasts$: Observable<Toast[]> = this.toastsSubject.asObservable();

  /** Show a new toast */
  show(type: Toast['type'], message: string, duration = 5000): void {
    const toast: Toast = {
      id: Date.now().toString(),
      type,
      message,
      duration,
    };

    // Add to current toasts array
    const current = this.toastsSubject.value;
    this.toastsSubject.next([...current, toast]);

    // Schedule removal after duration
    if (duration > 0) {
      setTimeout(() => this.remove(toast.id), duration);
    }
  }

  /** Remove a toast by ID */
  remove(id: string): void {
    const updated = this.toastsSubject.value.filter((t) => t.id !== id);
    this.toastsSubject.next(updated);
  }

  /** Convenience methods */
  success(message: string, duration?: number) {
    this.show('success', message, duration);
  }

  error(message: string, duration?: number) {
    this.show('error', message, duration);
  }

  warning(message: string, duration?: number) {
    this.show('warning', message, duration);
  }

  info(message: string, duration?: number) {
    this.show('info', message, duration);
  }

  /** Optional helper to get current toasts synchronously */
  getCurrentToasts(): Toast[] {
    return this.toastsSubject.value;
  }
}
