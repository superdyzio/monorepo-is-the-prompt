import { Component, input } from '@angular/core';
import { formatPrice } from '@shop-ws/shared-util-format';

/** Amount cell used across daily revenue screens. */
@Component({
  selector: 'reporting-amount',
  template: `<span class="amount">{{ text() }}</span>`,
})
export class ReportingAmount {
  readonly value = input.required<number>();

  protected text(): string {
    return formatPrice(this.value());
  }
}
