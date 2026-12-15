import { Component } from '@angular/core';
import { getSupportEntries } from '@shop-ws/support-data-access';
import { SupportAmount } from '@shop-ws/support-ui';
import { sumSupport } from '@shop-ws/support-util';
import { formatDate, formatPrice } from '@shop-ws/shared-util-format';

/** Back office: support tickets. */
@Component({
  selector: 'support-page',
  imports: [SupportAmount],
  template: `
    <h1>Support tickets</h1>
    <table>
      @for (entry of entries; track entry.id) {
        <tr class="entry-row">
          <td class="customer">{{ entry.customer }}</td>
          <td class="date">{{ date(entry.createdAt) }}</td>
          <td><support-amount [value]="entry.amount" /></td>
        </tr>
      }
    </table>
    <p class="total">{{ total() }}</p>
  `,
})
export class SupportPage {
  protected readonly entries = getSupportEntries();

  protected total(): string {
    return formatPrice(sumSupport(this.entries.map((e) => e.amount)));
  }

  protected date(iso: string): string {
    return formatDate(iso);
  }
}
