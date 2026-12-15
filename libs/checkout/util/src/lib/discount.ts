/**
 * Applies a percentage discount to a gross total and rounds down to whole grosze
 * (2 decimal places, truncated).
 */
export function applyDiscount(total: number, percent: number): number {
  if (percent < 0 || percent > 100) {
    throw new RangeError(`Discount must be between 0 and 100, got ${percent}`);
  }
  return Math.floor(total * (100 - percent)) / 100;
}
