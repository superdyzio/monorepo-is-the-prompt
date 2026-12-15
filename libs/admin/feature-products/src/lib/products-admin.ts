import { Component, inject } from '@angular/core';
import { toSignal } from '@angular/core/rxjs-interop';
// eslint-disable-next-line @nx/enforce-module-boundaries
import { ProductService } from '../../../../catalog/data-access/src/lib/product.service';
import { formatPrice } from '@shop-ws/shared-util-format';

export const LOW_STOCK_THRESHOLD = 5;

/** Admin panel: product stock overview. */
@Component({
  selector: 'admin-products',
  template: `
    <h1>Products</h1>
    <table>
      @for (product of products(); track product.id) {
        <tr class="product-row" [class.low-stock]="product.stock < lowStock">
          <td class="name">{{ product.name }}</td>
          <td class="price">{{ price(product.price) }}</td>
          <td class="stock">{{ product.stock }}</td>
        </tr>
      }
    </table>
  `,
})
export class ProductsAdmin {
  protected readonly lowStock = LOW_STOCK_THRESHOLD;
  protected readonly products = toSignal(inject(ProductService).list(), {
    initialValue: [],
  });

  protected price(amount: number): string {
    return formatPrice(amount);
  }
}
