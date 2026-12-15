import { getReportingEntries } from './reporting-data';

describe('getReportingEntries', () => {
  it('returns the fixture entries', () => {
    expect(getReportingEntries().length).toBe(3);
  });
});
