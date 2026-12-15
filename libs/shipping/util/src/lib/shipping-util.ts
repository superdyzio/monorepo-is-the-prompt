/** Sum of shipments amounts, rounded to grosze. */
export function sumShipping(amounts: number[]): number {
  return Math.round(amounts.reduce((a, b) => a + b, 0) * 100) / 100;
}
