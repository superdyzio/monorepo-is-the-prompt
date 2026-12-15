/** Sum of stock movements amounts, rounded to grosze. */
export function sumInventory(amounts: number[]): number {
  return Math.round(amounts.reduce((a, b) => a + b, 0) * 100) / 100;
}
