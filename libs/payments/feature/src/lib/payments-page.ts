import { Component } from '@angular/core';
import { getPaymentsEntries } from '@shop-ws/payments-data-access';
import { PaymentsAmount } from '@shop-ws/payments-ui';
import { sumPayments } from '@shop-ws/payments-util';
import { formatDate, formatPrice } from '@shop-ws/shared-util-format';

/** Back office: payments. */
@Component({
  selector: 'payments-page',
  imports: [PaymentsAmount],
  template: `
    <h1>Payments</h1>
    <table>
      @for (entry of entries; track entry.id) {
        <tr class="entry-row">
          <td class="customer">{{ entry.customer }}</td>
          <td class="date">{{ date(entry.createdAt) }}</td>
          <td><payments-amount [value]="entry.amount" /></td>
        </tr>
      }
    </table>
    <p class="total">{{ total() }}</p>
  `,
})
export class PaymentsPage {
  protected readonly entries = getPaymentsEntries();

  protected total(): string {
    return formatPrice(sumPayments(this.entries.map((e) => e.amount)));
  }

  protected date(iso: string): string {
    return formatDate(iso);
  }
}
