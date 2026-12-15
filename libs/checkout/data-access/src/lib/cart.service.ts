import { Injectable, computed, signal } from '@angular/core';
import { Product } from '@shop-ws/shared-data-access-api';

export interface CartItem {
  productId: string;
  name: string;
  unitPrice: number;
  quantity: number;
}

/** Orders over this amount (PLN) get the discount. */
export const DISCOUNT_THRESHOLD = 500;
export const DISCOUNT_RATE = 0.1;

@Injectable({ providedIn: 'root' })
export class CartService {
  private readonly _items = signal<CartItem[]>([]);

  readonly items = this._items.asReadonly();
  readonly count = computed(() =>
    this._items().reduce((n, i) => n + i.quantity, 0),
  );
  /** Sum of line prices in PLN before any discount, rounded to grosze. */
  readonly subtotal = computed(
    () =>
      Math.round(
        this._items().reduce((s, i) => s + i.unitPrice * i.quantity, 0) * 100,
      ) / 100,
  );
  /** 10% discount in PLN, applied when the subtotal is over 500 PLN. */
  readonly discount = computed(() =>
    this.subtotal() > DISCOUNT_THRESHOLD
      ? Math.round(this.subtotal() * DISCOUNT_RATE * 100) / 100
      : 0,
  );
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
