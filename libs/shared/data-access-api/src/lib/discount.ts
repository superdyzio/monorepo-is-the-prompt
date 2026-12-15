/** Orders with a subtotal above this amount (PLN) get the discount. */
export const DISCOUNT_THRESHOLD = 500;
export const DISCOUNT_RATE = 0.1;

const round2 = (n: number) => Math.round(n * 100) / 100;

/** Discount in PLN for a given subtotal (0 unless strictly over the threshold). */
export function calculateDiscount(subtotal: number): number {
  return subtotal > DISCOUNT_THRESHOLD ? round2(subtotal * DISCOUNT_RATE) : 0;
}
