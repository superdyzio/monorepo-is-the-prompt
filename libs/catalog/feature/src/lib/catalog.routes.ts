import { Route } from '@angular/router';
import { ProductDetail } from './product-detail';
import { ProductList } from './product-list';

export const catalogRoutes: Route[] = [
  { path: '', component: ProductList },
  { path: ':id', component: ProductDetail },
];
