import { Injectable, inject } from '@angular/core';
import { ApiClient, Product } from '@shop-ws/shared-data-access-api';
import { Observable, map } from 'rxjs';

@Injectable({ providedIn: 'root' })
export class ProductService {
  private readonly api = inject(ApiClient);

  list(category?: Product['category']): Observable<Product[]> {
    return this.api
      .getProducts()
      .pipe(
        map((products) =>
          category ? products.filter((p) => p.category === category) : products,
        ),
      );
  }

  byId(id: string): Observable<Product | undefined> {
    return this.api.getProduct(id);
  }

  search(term: string): Observable<Product[]> {
    const needle = term.trim().toLowerCase();
    return this.list().pipe(
      map((products) =>
        products.filter((p) => p.name.toLowerCase().includes(needle)),
      ),
    );
  }
}
