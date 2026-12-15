/** Sum of loyalty points amounts, rounded to grosze. */
export function sumLoyalty(amounts: number[]): number {
  return Math.round(amounts.reduce((a, b) => a + b, 0) * 100) / 100;
}
