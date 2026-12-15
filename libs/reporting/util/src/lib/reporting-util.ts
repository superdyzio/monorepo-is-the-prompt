/** Sum of daily revenue amounts, rounded to grosze. */
export function sumReporting(amounts: number[]): number {
  return Math.round(amounts.reduce((a, b) => a + b, 0) * 100) / 100;
}
