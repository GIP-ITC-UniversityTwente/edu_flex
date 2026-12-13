import { Injectable, Inject, PLATFORM_ID } from '@angular/core';
import { isPlatformBrowser } from '@angular/common';
import { CareerRoute } from '../models';

@Injectable({
  providedIn: 'root',
})
export class StorageService {
  private readonly ROUTES_DATA_PREFIX = 'routes_data';
  private readonly ACCESS_TOKEN = 'access_token_cookie';

  private isBrowser: boolean;

  constructor(@Inject(PLATFORM_ID) private platformId: object) {
    this.isBrowser = isPlatformBrowser(this.platformId);
  }

  private get storage(): Storage | null {
    return this.isBrowser ? localStorage : null;
  }

  setItem(key: string, value: any): void {
    if (this.storage) {
      this.storage.setItem(key, JSON.stringify(value));
    }
  }

  getItem<T>(key: string): T | null {
    if (this.storage) {
      const item = this.storage.getItem(key);

      return item ? (JSON.parse(item) as T) : null;
    }

    return null;
  }

  removeItem(key: string): void {
    if (this.storage) {
      this.storage.removeItem(key);
    }
  }

  clear(): void {
    if (this.storage) {
      this.storage.clear();
    }
  }

  setRoutesData(routes: CareerRoute[]): void {
    if (!this.isBrowser) return;
    const existing = this.getRoutesData();
    if ((existing?.length ?? 0) > 0) {
      routes?.forEach((a) => {
        const route = this.getRouteById(a.id);
        if (route === null) {
          // Not existing
          existing?.push(a);
        }
      });
      this.setItem(this.ROUTES_DATA_PREFIX, existing);
    } else {
      this.setItem(this.ROUTES_DATA_PREFIX, routes);
    }
  }

  /** Replace a stored route by id (for example its progress, D38); unknown ids are ignored. */
  updateRoute(route: CareerRoute): void {
    const routes = this.getRoutesData();
    if (!routes?.some((r) => r.id == route.id)) return;
    this.setItem(this.ROUTES_DATA_PREFIX, routes.map((r) => (r.id == route.id ? route : r)));
  }

  getRoutesData(): CareerRoute[] | null {
    if (this.isBrowser) return this.getItem<CareerRoute[]>(this.ROUTES_DATA_PREFIX);

    return null;
  }

  getRouteById(id: string): CareerRoute | null {
    if (!this.isBrowser) return null;

    const routes = this.getRoutesData();
    if (routes) {
      return routes.find((r) => r.id == id) ?? null;
    }
    return null;
  }

  removeRoutes(taskId: string): void {
    if (!this.isBrowser) return;
    this.removeItem(this.ROUTES_DATA_PREFIX);
  }

  setTokens(access: string, refresh?: string): void {
    this.storeCookie(this.ACCESS_TOKEN, access, 900);
  }

  getAccessToken(): string | null {
    return this.getCookie(this.ACCESS_TOKEN);
  }

  private storeCookie(name: string, value: string, maxAgeSeconds: number): void {
    if (!this.isBrowser) return;

    // const secure = environment.production ? '; Secure' : '';
    const secure = '';
    const sameSite = '; SameSite=Strict';
    const maxAge = `; Max-Age=${maxAgeSeconds}`;
    const path = '; Path=/';

    document.cookie = `${name}=${encodeURIComponent(value)}${path}${maxAge}${sameSite}${secure}`;
  }

  private getCookie(name: string): string | null {
    if (!this.isBrowser) return null;

    const match = document.cookie.split('; ').find((row) => row.startsWith(`${name}=`));

    return match ? decodeURIComponent(match.split('=')[1]) : null;
  }

  private deleteCookie(name: string): void {
    if (!this.isBrowser) return;

    // Setting Max-Age=0 tells the browser to delete the cookie immediately.
    document.cookie = `${name}=; Path=/; Max-Age=0; SameSite=Strict`;
  }

  clearAll(): void {
    if (this.storage) {
      this.storage.removeItem(this.ROUTES_DATA_PREFIX);
    }
    sessionStorage.clear();
  }
}
