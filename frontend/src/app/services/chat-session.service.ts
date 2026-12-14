import { inject, Inject, Injectable, PLATFORM_ID, signal } from '@angular/core';
import { isPlatformBrowser } from '@angular/common';
import { AuthService } from './auth.service';
import { PlotResponse } from '../models';

/** The conversation of the latest reply (D30); path corrections join it (D37, D46). */
export interface CurrentChatSession {
  id: string;
  title: string;
}

const STORAGE_KEY = 'eduflex_chat_session';

/**
 * Remembers the logged-in learner's current chat session for this browser
 * tab (sessionStorage, so a reload keeps it and a new tab starts fresh).
 * Cleared on logout. Holds state only; the HTTP calls live in ApiService.
 */
@Injectable({ providedIn: 'root' })
export class ChatSessionService {
  private readonly auth = inject(AuthService);
  private readonly isBrowser: boolean;

  readonly current = signal<CurrentChatSession | null>(null);

  constructor(@Inject(PLATFORM_ID) platformId: object) {
    this.isBrowser = isPlatformBrowser(platformId);
    if (!this.isBrowser) return;
    try {
      const saved = sessionStorage.getItem(STORAGE_KEY);
      if (saved) this.current.set(JSON.parse(saved) as CurrentChatSession);
    } catch {
      sessionStorage.removeItem(STORAGE_KEY);
    }
    // false means "known to be logged out" (null is "not checked yet").
    this.auth._session$.subscribe((state) => {
      if (state === false) this.clear();
    });
  }

  currentId(): string | null {
    return this.current()?.id ?? null;
  }

  /** Make this session the current one. */
  use(session: CurrentChatSession): void {
    this.current.set({ id: session.id, title: session.title });
    this.persist();
  }

  /** Keep the session a `/generate` reply was stored in (null for anonymous replies). */
  remember(response: PlotResponse): void {
    const id = response.session_id;
    if (!id) return;
    const known = this.current();
    this.use({ id, title: known?.id === id ? known.title : response.title });
  }

  /** The next `/generate` starts a new session. */
  clear(): void {
    this.current.set(null);
    this.persist();
  }

  private persist(): void {
    if (!this.isBrowser) return;
    const value = this.current();
    if (value) sessionStorage.setItem(STORAGE_KEY, JSON.stringify(value));
    else sessionStorage.removeItem(STORAGE_KEY);
  }
}
