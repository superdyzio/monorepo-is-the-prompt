/** Orders with a gross total above this amount (PLN) get the discount. */
export const ORDER_DISCOUNT_THRESHOLD = 500;
export const ORDER_DISCOUNT_PERCENT = 10;

/** Discount percent for an order: 10% when the total is over 500 PLN. */
export function orderDiscountPercent(total: number): number {
  return total > ORDER_DISCOUNT_THRESHOLD ? ORDER_DISCOUNT_PERCENT : 0;
}

/**
 * Applies a percentage discount to a gross total and rounds to whole grosze
 * (2 decimal places, half up).
 */
export function applyDiscount(total: number, percent: number): number {
  if (percent < 0 || percent > 100) {
    throw new RangeError(`Discount must be between 0 and 100, got ${percent}`);
  }
  return Math.round(total * (100 - percent)) / 100;
}
