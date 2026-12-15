import { Component } from '@angular/core';
import { getInventoryEntries } from '@shop-ws/inventory-data-access';
import { InventoryAmount } from '@shop-ws/inventory-ui';
import { sumInventory } from '@shop-ws/inventory-util';
import { formatDate, formatPrice } from '@shop-ws/shared-util-format';

/** Back office: stock movements. */
@Component({
  selector: 'inventory-page',
  imports: [InventoryAmount],
  template: `
    <h1>Stock movements</h1>
    <table>
      @for (entry of entries; track entry.id) {
        <tr class="entry-row">
          <td class="customer">{{ entry.customer }}</td>
          <td class="date">{{ date(entry.createdAt) }}</td>
          <td><inventory-amount [value]="entry.amount" /></td>
        </tr>
      }
    </table>
    <p class="total">{{ total() }}</p>
  `,
})
export class InventoryPage {
  protected readonly entries = getInventoryEntries();

  protected total(): string {
    return formatPrice(sumInventory(this.entries.map((e) => e.amount)));
  }

  protected date(iso: string): string {
    return formatDate(iso);
  }
}
