import { sumReporting } from './reporting-util';

describe('sumReporting', () => {
  it('adds amounts and rounds to grosze', () => {
    expect(sumReporting([0.1, 0.2])).toBe(0.3);
  });
});
