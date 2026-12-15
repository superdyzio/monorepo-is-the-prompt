/** Sum of support tickets amounts, rounded to grosze. */
export function sumSupport(amounts: number[]): number {
  return Math.round(amounts.reduce((a, b) => a + b, 0) * 100) / 100;
}
