import { getLoyaltyEntries } from './loyalty-data';

describe('getLoyaltyEntries', () => {
  it('returns the fixture entries', () => {
    expect(getLoyaltyEntries().length).toBe(3);
  });
});
