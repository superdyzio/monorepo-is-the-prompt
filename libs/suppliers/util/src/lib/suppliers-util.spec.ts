import { sumSuppliers } from './suppliers-util';

describe('sumSuppliers', () => {
  it('adds amounts and rounds to grosze', () => {
    expect(sumSuppliers([0.1, 0.2])).toBe(0.3);
  });
});
