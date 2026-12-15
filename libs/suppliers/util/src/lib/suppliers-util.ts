/** Sum of supplier orders amounts, rounded to grosze. */
export function sumSuppliers(amounts: number[]): number {
  return Math.round(amounts.reduce((a, b) => a + b, 0) * 100) / 100;
}
