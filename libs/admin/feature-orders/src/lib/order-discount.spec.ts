import { ORDERS } from '@shop-ws/shared-data-access-api';
import { staffTotal } from './order-discount';

describe('staffTotal', () => {
  it('applies the staff discount with checkout rounding', () => {
    expect(staffTotal({ ...ORDERS[0], total: 118.5 })).toBe(106.65);
  });
});
