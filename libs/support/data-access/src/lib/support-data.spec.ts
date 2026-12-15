import { getSupportEntries } from './support-data';

describe('getSupportEntries', () => {
  it('returns the fixture entries', () => {
    expect(getSupportEntries().length).toBe(3);
  });
});
