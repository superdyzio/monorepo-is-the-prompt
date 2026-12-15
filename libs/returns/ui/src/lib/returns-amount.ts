import { Component, input } from '@angular/core';
import { formatPrice } from '@shop-ws/shared-util-format';

/** Amount cell used across returns screens. */
@Component({
  selector: 'returns-amount',
  template: `<span class="amount">{{ text() }}</span>`,
})
export class ReturnsAmount {
  readonly value = input.required<number>();

  protected text(): string {
    return formatPrice(this.value());
  }
}
