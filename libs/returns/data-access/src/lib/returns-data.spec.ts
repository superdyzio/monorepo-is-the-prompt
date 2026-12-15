import { getReturnsEntries } from './returns-data';

describe('getReturnsEntries', () => {
  it('returns the fixture entries', () => {
    expect(getReturnsEntries().length).toBe(3);
  });
});
