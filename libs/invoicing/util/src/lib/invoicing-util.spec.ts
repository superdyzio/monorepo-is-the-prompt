import { sumInvoicing } from './invoicing-util';

describe('sumInvoicing', () => {
  it('adds amounts and rounds to grosze', () => {
    expect(sumInvoicing([0.1, 0.2])).toBe(0.3);
  });
});
