import { sumShipping } from './shipping-util';

describe('sumShipping', () => {
  it('adds amounts and rounds to grosze', () => {
    expect(sumShipping([0.1, 0.2])).toBe(0.3);
  });
});
