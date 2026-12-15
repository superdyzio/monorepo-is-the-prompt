import { Injectable, computed, signal } from '@angular/core';
import { Product, calculateDiscount } from '@shop-ws/shared-data-access-api';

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
  /** Total before discount in PLN, rounded to grosze. */
  readonly subtotal = computed(
    () =>
      Math.round(
        this._items().reduce((s, i) => s + i.unitPrice * i.quantity, 0) * 100,
      ) / 100,
  );
  /** 10% discount for subtotals over 500 PLN. */
  readonly discount = computed(() => calculateDiscount(this.subtotal()));
  /** Gross total in PLN after discount, rounded to grosze. */
  readonly total = computed(
    () => Math.round((this.subtotal() - this.discount()) * 100) / 100,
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
