import { sumMarketing } from './marketing-util';

describe('sumMarketing', () => {
  it('adds amounts and rounds to grosze', () => {
    expect(sumMarketing([0.1, 0.2])).toBe(0.3);
  });
});
