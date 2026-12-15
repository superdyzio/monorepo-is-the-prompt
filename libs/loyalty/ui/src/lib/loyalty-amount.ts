import { Component, input } from '@angular/core';
import { formatPrice } from '@shop-ws/shared-util-format';

/** Amount cell used across loyalty points screens. */
@Component({
  selector: 'loyalty-amount',
  template: `<span class="amount">{{ text() }}</span>`,
})
export class LoyaltyAmount {
  readonly value = input.required<number>();

  protected text(): string {
    return formatPrice(this.value());
  }
}
