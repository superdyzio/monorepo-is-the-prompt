import { sumSupport } from './support-util';

describe('sumSupport', () => {
  it('adds amounts and rounds to grosze', () => {
    expect(sumSupport([0.1, 0.2])).toBe(0.3);
  });
});
