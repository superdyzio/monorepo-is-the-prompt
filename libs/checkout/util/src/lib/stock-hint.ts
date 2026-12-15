import { LOW_STOCK_THRESHOLD } from '@shop-ws/admin-feature-products';

/** Checkout hint shown next to a cart line when only a few items are left. */
export function lastItemsHint(stock: number): string | null {
  return stock > 0 && stock < LOW_STOCK_THRESHOLD ? `Only ${stock} left` : null;
}
