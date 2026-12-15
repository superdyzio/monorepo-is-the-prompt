/** Sum of payments amounts, rounded to grosze. */
export function sumPayments(amounts: number[]): number {
  return Math.round(amounts.reduce((a, b) => a + b, 0) * 100) / 100;
}
