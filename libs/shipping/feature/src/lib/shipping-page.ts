import { Component } from '@angular/core';
import { getShippingEntries } from '@shop-ws/shipping-data-access';
import { ShippingAmount } from '@shop-ws/shipping-ui';
import { sumShipping } from '@shop-ws/shipping-util';
import { formatDate, formatPrice } from '@shop-ws/shared-util-format';

/** Back office: shipments. */
@Component({
  selector: 'shipping-page',
  imports: [ShippingAmount],
  template: `
    <h1>Shipments</h1>
    <table>
      @for (entry of entries; track entry.id) {
        <tr class="entry-row">
          <td class="customer">{{ entry.customer }}</td>
          <td class="date">{{ date(entry.createdAt) }}</td>
          <td><shipping-amount [value]="entry.amount" /></td>
        </tr>
      }
    </table>
    <p class="total">{{ total() }}</p>
  `,
})
export class ShippingPage {
  protected readonly entries = getShippingEntries();

  protected total(): string {
    return formatPrice(sumShipping(this.entries.map((e) => e.amount)));
  }

  protected date(iso: string): string {
    return formatDate(iso);
  }
}
