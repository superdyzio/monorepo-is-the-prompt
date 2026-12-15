import { Component, input } from '@angular/core';
import { formatPrice } from '@shop-ws/shared-util-format';

/** Amount cell used across campaigns screens. */
@Component({
  selector: 'marketing-amount',
  template: `<span class="amount">{{ text() }}</span>`,
})
export class MarketingAmount {
  readonly value = input.required<number>();

  protected text(): string {
    return formatPrice(this.value());
  }
}
