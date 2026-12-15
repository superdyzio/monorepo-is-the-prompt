import { Route } from '@angular/router';

export const appRoutes: Route[] = [
  { path: '', pathMatch: 'full', redirectTo: 'products' },
  {
    path: 'products',
    loadChildren: () =>
      import('@shop-ws/catalog-feature').then((m) => m.catalogRoutes),
  },
  {
    path: 'cart',
    loadChildren: () =>
      import('@shop-ws/checkout-feature').then((m) => m.checkoutRoutes),
  },
];
