export type CurrencyCode = 'PLN' | 'EUR' | 'USD';

const CURRENCY_SYMBOLS: Record<CurrencyCode, string> = {
  PLN: 'PLN',
  EUR: 'EUR',
  USD: 'USD',
};

/**
 * Formats an amount given in major units (e.g. złoty, euro) using Polish
 * number conventions: space as the thousands separator, comma as the
 * decimal separator, currency symbol after the amount.
 *
 * formatPrice(1234.5)        -> "1 234,50 zł"
 * formatPrice(19.99, 'EUR')  -> "19,99 €"
 */
export function formatPrice(
  amount: number,
  currency: CurrencyCode = 'PLN',
): string {
  const [integerPart, fractionPart] = Math.abs(amount).toFixed(2).split('.');
  const grouped = integerPart.replace(/\B(?=(\d{3})+(?!\d))/g, ' ');
  const sign = amount < 0 ? '-' : '';
  return `${sign}${grouped},${fractionPart} ${CURRENCY_SYMBOLS[currency]}`;
}
