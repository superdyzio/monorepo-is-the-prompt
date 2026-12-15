import { applyDiscount, orderDiscountPercent } from './discount';
import { formatOrderNumber } from './order-number';

describe('formatOrderNumber', () => {
  it('pads the id to 6 digits and prefixes the year', () => {
    expect(formatOrderNumber(123, '2026-03-14T10:15:00')).toBe(
      'ORD/2026/000123',
    );
  });

  it('uses the year the order was created in', () => {
    expect(formatOrderNumber(4521, new Date(2025, 10, 2))).toBe(
      'ORD/2025/004521',
    );
  });
});

describe('applyDiscount', () => {
  it('applies a percentage discount to the total', () => {
    expect(applyDiscount(200, 10)).toBe(180);
  });

  it('rounds to whole grosze', () => {
    expect(applyDiscount(19.99, 15)).toBe(16.99);
    expect(applyDiscount(0.05, 50)).toBe(0.03);
  });

  it('rejects discounts outside 0-100%', () => {
    expect(() => applyDiscount(100, 120)).toThrow(RangeError);
  });
});

describe('orderDiscountPercent', () => {
  it('gives 10% only for totals over 500 PLN', () => {
    expect(orderDiscountPercent(500)).toBe(0);
    expect(orderDiscountPercent(500.01)).toBe(10);
    expect(orderDiscountPercent(100)).toBe(0);
  });
});
