import { Component } from '@angular/core';
import { getSuppliersEntries } from '@shop-ws/suppliers-data-access';
import { SuppliersAmount } from '@shop-ws/suppliers-ui';
import { sumSuppliers } from '@shop-ws/suppliers-util';
import { formatDate, formatPrice } from '@shop-ws/shared-util-format';

/** Back office: supplier orders. */
@Component({
  selector: 'suppliers-page',
  imports: [SuppliersAmount],
  template: `
    <h1>Supplier orders</h1>
    <table>
      @for (entry of entries; track entry.id) {
        <tr class="entry-row">
          <td class="customer">{{ entry.customer }}</td>
          <td class="date">{{ date(entry.createdAt) }}</td>
          <td><suppliers-amount [value]="entry.amount" /></td>
        </tr>
      }
    </table>
    <p class="total">{{ total() }}</p>
  `,
})
export class SuppliersPage {
  protected readonly entries = getSuppliersEntries();

  protected total(): string {
    return formatPrice(sumSuppliers(this.entries.map((e) => e.amount)));
  }

  protected date(iso: string): string {
    return formatDate(iso);
  }
}
