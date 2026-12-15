import { Component, input } from '@angular/core';
import { formatPrice } from '@shop-ws/shared-util-format';

/** Amount cell used across shipments screens. */
@Component({
  selector: 'shipping-amount',
  template: `<span class="amount">{{ text() }}</span>`,
})
export class ShippingAmount {
  readonly value = input.required<number>();

  protected text(): string {
    return formatPrice(this.value());
  }
}
