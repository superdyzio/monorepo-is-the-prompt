/** Sum of campaigns amounts, rounded to grosze. */
export function sumMarketing(amounts: number[]): number {
  return Math.round(amounts.reduce((a, b) => a + b, 0) * 100) / 100;
}
