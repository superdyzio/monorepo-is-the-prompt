import { getSuppliersEntries } from './suppliers-data';

describe('getSuppliersEntries', () => {
  it('returns the fixture entries', () => {
    expect(getSuppliersEntries().length).toBe(3);
  });
});
