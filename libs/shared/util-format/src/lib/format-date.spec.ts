import { formatDate } from './format-date';

describe('formatDate', () => {
  it('formats a Date as DD.MM.YYYY', () => {
    expect(formatDate(new Date(2026, 2, 7, 12, 30))).toBe('07.03.2026');
  });

  it('accepts ISO strings without a time zone (local time)', () => {
    expect(formatDate('2026-12-24T18:00:00')).toBe('24.12.2026');
  });

  it('shows late-evening orders with the Polish calendar date', () => {
    // order placed at 00:30 on 2 March in Poland (23:30 UTC on 1 March)
    expect(formatDate('2026-03-01T23:30:00Z')).toBe('02.03.2026');
  });
});
