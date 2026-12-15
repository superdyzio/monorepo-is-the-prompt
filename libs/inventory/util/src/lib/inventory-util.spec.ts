import { sumInventory } from './inventory-util';

describe('sumInventory', () => {
  it('adds amounts and rounds to grosze', () => {
    expect(sumInventory([0.1, 0.2])).toBe(0.3);
  });
});
