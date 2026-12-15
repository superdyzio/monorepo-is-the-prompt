import { Component } from '@angular/core';
import { getLoyaltyEntries } from '@shop-ws/loyalty-data-access';
import { LoyaltyAmount } from '@shop-ws/loyalty-ui';
import { sumLoyalty } from '@shop-ws/loyalty-util';
import { formatDate, formatPrice } from '@shop-ws/shared-util-format';

/** Back office: loyalty points. */
@Component({
  selector: 'loyalty-page',
  imports: [LoyaltyAmount],
  template: `
    <h1>Loyalty points</h1>
    <table>
      @for (entry of entries; track entry.id) {
        <tr class="entry-row">
          <td class="customer">{{ entry.customer }}</td>
          <td class="date">{{ date(entry.createdAt) }}</td>
          <td><loyalty-amount [value]="entry.amount" /></td>
        </tr>
      }
    </table>
    <p class="total">{{ total() }}</p>
  `,
})
export class LoyaltyPage {
  protected readonly entries = getLoyaltyEntries();

  protected total(): string {
    return formatPrice(sumLoyalty(this.entries.map((e) => e.amount)));
  }

  protected date(iso: string): string {
    return formatDate(iso);
  }
}
