import { getInventoryEntries } from './inventory-data';

describe('getInventoryEntries', () => {
  it('returns the fixture entries', () => {
    expect(getInventoryEntries().length).toBe(3);
  });
});
