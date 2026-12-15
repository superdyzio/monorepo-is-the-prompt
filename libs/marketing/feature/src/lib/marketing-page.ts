import { Component } from '@angular/core';
import { getMarketingEntries } from '@shop-ws/marketing-data-access';
import { MarketingAmount } from '@shop-ws/marketing-ui';
import { sumMarketing } from '@shop-ws/marketing-util';
import { formatDate, formatPrice } from '@shop-ws/shared-util-format';

/** Back office: campaigns. */
@Component({
  selector: 'marketing-page',
  imports: [MarketingAmount],
  template: `
    <h1>Campaigns</h1>
    <table>
      @for (entry of entries; track entry.id) {
        <tr class="entry-row">
          <td class="customer">{{ entry.customer }}</td>
          <td class="date">{{ date(entry.createdAt) }}</td>
          <td><marketing-amount [value]="entry.amount" /></td>
        </tr>
      }
    </table>
    <p class="total">{{ total() }}</p>
  `,
})
export class MarketingPage {
  protected readonly entries = getMarketingEntries();

  protected total(): string {
    return formatPrice(sumMarketing(this.entries.map((e) => e.amount)));
  }

  protected date(iso: string): string {
    return formatDate(iso);
  }
}
