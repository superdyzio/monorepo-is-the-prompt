import { sumLoyalty } from './loyalty-util';

describe('sumLoyalty', () => {
  it('adds amounts and rounds to grosze', () => {
    expect(sumLoyalty([0.1, 0.2])).toBe(0.3);
  });
});
