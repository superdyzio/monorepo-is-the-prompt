import { Component } from '@angular/core';
import { getReturnsEntries } from '@shop-ws/returns-data-access';
import { ReturnsAmount } from '@shop-ws/returns-ui';
import { sumReturns } from '@shop-ws/returns-util';
import { formatDate, formatPrice } from '@shop-ws/shared-util-format';

/** Back office: returns. */
@Component({
  selector: 'returns-page',
  imports: [ReturnsAmount],
  template: `
    <h1>Returns</h1>
    <table>
      @for (entry of entries; track entry.id) {
        <tr class="entry-row">
          <td class="customer">{{ entry.customer }}</td>
          <td class="date">{{ date(entry.createdAt) }}</td>
          <td><returns-amount [value]="entry.amount" /></td>
        </tr>
      }
    </table>
    <p class="total">{{ total() }}</p>
  `,
})
export class ReturnsPage {
  protected readonly entries = getReturnsEntries();

  protected total(): string {
    return formatPrice(sumReturns(this.entries.map((e) => e.amount)));
  }

  protected date(iso: string): string {
    return formatDate(iso);
  }
}
