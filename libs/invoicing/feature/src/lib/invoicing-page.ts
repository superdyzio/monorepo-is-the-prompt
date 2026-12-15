import { Component } from '@angular/core';
import { getInvoicingEntries } from '@shop-ws/invoicing-data-access';
import { InvoicingAmount } from '@shop-ws/invoicing-ui';
import { sumInvoicing } from '@shop-ws/invoicing-util';
import { formatDate, formatPrice } from '@shop-ws/shared-util-format';

/** Back office: invoices. */
@Component({
  selector: 'invoicing-page',
  imports: [InvoicingAmount],
  template: `
    <h1>Invoices</h1>
    <table>
      @for (entry of entries; track entry.id) {
        <tr class="entry-row">
          <td class="customer">{{ entry.customer }}</td>
          <td class="date">{{ date(entry.createdAt) }}</td>
          <td><invoicing-amount [value]="entry.amount" /></td>
        </tr>
      }
    </table>
    <p class="total">{{ total() }}</p>
  `,
})
export class InvoicingPage {
  protected readonly entries = getInvoicingEntries();

  protected total(): string {
    return formatPrice(sumInvoicing(this.entries.map((e) => e.amount)));
  }

  protected date(iso: string): string {
    return formatDate(iso);
  }
}
