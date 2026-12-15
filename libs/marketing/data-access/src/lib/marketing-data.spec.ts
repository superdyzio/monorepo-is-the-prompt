import { getMarketingEntries } from './marketing-data';

describe('getMarketingEntries', () => {
  it('returns the fixture entries', () => {
    expect(getMarketingEntries().length).toBe(3);
  });
});
