import { getInvoicingEntries } from './invoicing-data';

describe('getInvoicingEntries', () => {
  it('returns the fixture entries', () => {
    expect(getInvoicingEntries().length).toBe(3);
  });
});
