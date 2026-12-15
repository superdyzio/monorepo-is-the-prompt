import { Injectable, computed, signal } from '@angular/core';
import { applyDiscount, orderDiscountPercent } from '@shop-ws/checkout-util';
import { Product } from '@shop-ws/shared-data-access-api';

export interface CartItem {
  productId: string;
  name: string;
  unitPrice: number;
  quantity: number;
}

@Injectable({ providedIn: 'root' })
export class CartService {
  private readonly _items = signal<CartItem[]>([]);

  readonly items = this._items.asReadonly();
  readonly count = computed(() =>
    this._items().reduce((n, i) => n + i.quantity, 0),
  );
  /** Gross total in PLN, rounded to grosze. */
  readonly total = computed(
    () =>
      Math.round(
        this._items().reduce((s, i) => s + i.unitPrice * i.quantity, 0) * 100,
      ) / 100,
  );

  /** Discount percent applied to the order (10% over 500 PLN). */
  readonly discountPercent = computed(() => orderDiscountPercent(this.total()));
  /** Total to pay in PLN after the discount. */
  readonly payableTotal = computed(() =>
    applyDiscount(this.total(), this.discountPercent()),
  );

  add(product: Pick<Product, 'id' | 'name' | 'price'>, quantity = 1): void {
    this._items.update((items) => {
      const existing = items.find((i) => i.productId === product.id);
      if (existing) {
        return items.map((i) =>
          i.productId === product.id
            ? { ...i, quantity: i.quantity + quantity }
            : i,
        );
      }
      return [
        ...items,
        {
          productId: product.id,
          name: product.name,
          unitPrice: product.price,
          quantity,
        },
      ];
    });
  }

  remove(productId: string): void {
    this._items.update((items) =>
      items.filter((i) => i.productId !== productId),
    );
  }

  clear(): void {
    this._items.set([]);
  }
}
