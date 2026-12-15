import { sumReturns } from './returns-util';

describe('sumReturns', () => {
  it('adds amounts and rounds to grosze', () => {
    expect(sumReturns([0.1, 0.2])).toBe(0.3);
  });
});
