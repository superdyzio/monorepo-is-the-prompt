import { sumPayments } from './payments-util';

describe('sumPayments', () => {
  it('adds amounts and rounds to grosze', () => {
    expect(sumPayments([0.1, 0.2])).toBe(0.3);
  });
});
