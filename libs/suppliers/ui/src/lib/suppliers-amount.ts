import { Component, input } from '@angular/core';
import { formatPrice } from '@shop-ws/shared-util-format';

/** Amount cell used across supplier orders screens. */
@Component({
  selector: 'suppliers-amount',
  template: `<span class="amount">{{ text() }}</span>`,
})
export class SuppliersAmount {
  readonly value = input.required<number>();

  protected text(): string {
    return formatPrice(this.value());
  }
}
