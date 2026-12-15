// eslint-disable-next-line @nx/enforce-module-boundaries
import { applyDiscount } from '@shop-ws/checkout-util';
import { Order } from '@shop-ws/shared-data-access-api';

/** Orders placed by staff get the staff discount; admin reports show the net amount. */
export const STAFF_DISCOUNT_PERCENT = 10;

export function staffTotal(order: Order): number {
  return applyDiscount(order.total, STAFF_DISCOUNT_PERCENT);
}
