import { Component, input } from '@angular/core';
import { formatPrice } from '@shop-ws/shared-util-format';

/** Amount cell used across support tickets screens. */
@Component({
  selector: 'support-amount',
  template: `<span class="amount">{{ text() }}</span>`,
})
export class SupportAmount {
  readonly value = input.required<number>();

  protected text(): string {
    return formatPrice(this.value());
  }
}
