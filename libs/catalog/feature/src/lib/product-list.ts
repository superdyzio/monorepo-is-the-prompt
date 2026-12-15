import { Component, inject } from '@angular/core';
import { toSignal } from '@angular/core/rxjs-interop';
import { RouterLink } from '@angular/router';
import { ProductService } from '@shop-ws/catalog-data-access';
import { Card } from '@shop-ws/shared-ui';
import { formatPrice } from '@shop-ws/shared-util-format';

@Component({
  selector: 'catalog-product-list',
  imports: [Card, RouterLink],
  template: `
    <ui-card title="Products">
      <ul>
        @for (product of products(); track product.id) {
          <li class="product">
            <a [routerLink]="['/products', product.id]">{{ product.name }}</a>
            <span class="price">{{ price(product.price) }}</span>
          </li>
        }
      </ul>
    </ui-card>
  `,
})
export class ProductList {
  protected readonly products = toSignal(inject(ProductService).list(), {
    initialValue: [],
  });

  protected price(amount: number): string {
    return formatPrice(amount);
  }
}
