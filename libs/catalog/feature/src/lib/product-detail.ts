import { Component, computed, inject, input } from '@angular/core';
import { toObservable, toSignal } from '@angular/core/rxjs-interop';
import { ProductService } from '@shop-ws/catalog-data-access';
import { Card } from '@shop-ws/shared-ui';
import { formatPrice } from '@shop-ws/shared-util-format';
import { switchMap } from 'rxjs';

/** Product page of the shop (route /products/:id). */
@Component({
  selector: 'catalog-product-detail',
  imports: [Card],
  template: `
    @if (product(); as p) {
      <ui-card [title]="p.name">
        <p class="description">{{ p.description }}</p>
        <p class="price">{{ price() }}</p>
        <p class="stock">
          {{ p.stock > 0 ? 'In stock: ' + p.stock : 'Out of stock' }}
        </p>
      </ui-card>
    } @else {
      <p class="not-found">Product not found.</p>
    }
  `,
})
export class ProductDetail {
  /** Bound from the :id route parameter. */
  readonly id = input.required<string>();
  private readonly products = inject(ProductService);

  protected readonly product = toSignal(
    toObservable(this.id).pipe(switchMap((id) => this.products.byId(id))),
  );
  protected readonly price = computed(() => {
    const p = this.product();
    return p ? formatPrice(p.price) : '';
  });
}
