import { RenderMode, ServerRoute } from '@angular/ssr';

export const serverRoutes: ServerRoute[] = [
  {
    path: 'learning-paths/:id',
    renderMode: RenderMode.Server,
  },
  {
    path: 'courses/:id',
    renderMode: RenderMode.Server,
  },
  {
    path: 'profiles/:id',
    renderMode: RenderMode.Server,
  },
  // Login-guarded pages: rendering them at build time runs the guard without a
  // user and saves a redirect to /login, so render them in the browser only.
  {
    path: 'history',
    renderMode: RenderMode.Client,
  },
  {
    path: 'monitoring',
    renderMode: RenderMode.Client,
  },
  {
    path: '**',
    renderMode: RenderMode.Prerender,
  },
];
