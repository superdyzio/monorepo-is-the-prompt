/**
 * Formats a price in złoty using Polish number conventions: space as the
 * thousands separator, comma as the decimal separator, "zł" after the amount.
 *
 * formatPrice(1234.5) -> "1 234,50 zł"
 */
export function formatPrice(amount: number): string {
  const [integerPart, fractionPart] = Math.abs(amount).toFixed(2).split('.');
  const grouped = integerPart.replace(/\B(?=(\d{3})+(?!\d))/g, ' ');
  const sign = amount < 0 ? '-' : '';
  return `${sign}${grouped},${fractionPart} zł`;
}
