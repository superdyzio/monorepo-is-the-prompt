import { Route } from '@angular/router';

export const appRoutes: Route[] = [
  { path: '', pathMatch: 'full', redirectTo: 'orders' },
  {
    path: 'orders',
    loadComponent: () =>
      import('@shop-ws/admin-feature-orders').then((m) => m.OrdersList),
  },
  {
    path: 'products',
    loadComponent: () =>
      import('@shop-ws/admin-feature-products').then((m) => m.ProductsAdmin),
  },
];
