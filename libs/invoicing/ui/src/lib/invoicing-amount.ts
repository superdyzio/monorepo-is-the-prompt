import { Component, input } from '@angular/core';
import { formatPrice } from '@shop-ws/shared-util-format';

/** Amount cell used across invoices screens. */
@Component({
  selector: 'invoicing-amount',
  template: `<span class="amount">{{ text() }}</span>`,
})
export class InvoicingAmount {
  readonly value = input.required<number>();

  protected text(): string {
    return formatPrice(this.value());
  }
}
