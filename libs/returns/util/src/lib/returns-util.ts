/** Sum of returns amounts, rounded to grosze. */
export function sumReturns(amounts: number[]): number {
  return Math.round(amounts.reduce((a, b) => a + b, 0) * 100) / 100;
}
