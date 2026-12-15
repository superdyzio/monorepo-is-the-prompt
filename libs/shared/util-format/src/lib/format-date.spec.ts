import { formatDate } from './format-date';

describe('formatDate', () => {
  it('formats a Date as DD.MM.YYYY', () => {
    expect(formatDate(new Date(2026, 2, 7, 12, 30))).toBe('07.03.2026');
  });

  it('accepts ISO strings without a time zone (local time)', () => {
    expect(formatDate('2026-12-24T18:00:00')).toBe('24.12.2026');
  });
});
