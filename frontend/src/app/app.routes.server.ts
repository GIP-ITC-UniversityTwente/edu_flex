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
  {
    path: '**',
    renderMode: RenderMode.Prerender,
  },
];
