import { getShippingEntries } from './shipping-data';

describe('getShippingEntries', () => {
  it('returns the fixture entries', () => {
    expect(getShippingEntries().length).toBe(3);
  });
});
