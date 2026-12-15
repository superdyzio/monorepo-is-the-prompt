import { lastItemsHint } from './stock-hint';

describe('lastItemsHint', () => {
  it('warns when stock is below the low-stock threshold', () => {
    expect(lastItemsHint(3)).toBe('Only 3 left');
  });

  it('stays silent for plenty of stock or sold-out products', () => {
    expect(lastItemsHint(40)).toBeNull();
    expect(lastItemsHint(0)).toBeNull();
  });
});
