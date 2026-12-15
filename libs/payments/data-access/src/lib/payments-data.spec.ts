import { getPaymentsEntries } from './payments-data';

describe('getPaymentsEntries', () => {
  it('returns the fixture entries', () => {
    expect(getPaymentsEntries().length).toBe(3);
  });
});
