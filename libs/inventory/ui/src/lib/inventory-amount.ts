import { Component, input } from '@angular/core';
import { formatPrice } from '@shop-ws/shared-util-format';

/** Amount cell used across stock movements screens. */
@Component({
  selector: 'inventory-amount',
  template: `<span class="amount">{{ text() }}</span>`,
})
export class InventoryAmount {
  readonly value = input.required<number>();

  protected text(): string {
    return formatPrice(this.value());
  }
}
