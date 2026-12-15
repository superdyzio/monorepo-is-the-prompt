/** Sum of invoices amounts, rounded to grosze. */
export function sumInvoicing(amounts: number[]): number {
  return Math.round(amounts.reduce((a, b) => a + b, 0) * 100) / 100;
}
