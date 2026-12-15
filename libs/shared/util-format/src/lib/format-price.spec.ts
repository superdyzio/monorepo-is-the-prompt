import { formatPrice } from './format-price';

describe('formatPrice', () => {
  it('formats złoty by default with Polish separators', () => {
    expect(formatPrice(1234.5)).toBe('1 234,50 zł');
    expect(formatPrice(0)).toBe('0,00 zł');
  });

  it('groups large amounts and keeps two decimals', () => {
    expect(formatPrice(1250000)).toBe('1 250 000,00 zł');
    expect(formatPrice(9.999)).toBe('10,00 zł');
  });

  it('formats refunds (negative amounts) with a leading minus', () => {
    expect(formatPrice(-49.9)).toBe('-49,90 zł');
  });

  it('supports other currencies when passed explicitly', () => {
    expect(formatPrice(19.99, 'EUR')).toBe('19,99 €');
    expect(formatPrice(5, 'USD')).toBe('5,00 $');
  });

  it('formats large refunds', () => {
    expect(formatPrice(-1250000)).toBe('-1 250 000,00zł');
  });
});
