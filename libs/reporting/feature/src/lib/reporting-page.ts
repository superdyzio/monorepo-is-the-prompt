import { Component } from '@angular/core';
import { getReportingEntries } from '@shop-ws/reporting-data-access';
import { ReportingAmount } from '@shop-ws/reporting-ui';
import { sumReporting } from '@shop-ws/reporting-util';
import { formatDate, formatPrice } from '@shop-ws/shared-util-format';

/** Back office: daily revenue. */
@Component({
  selector: 'reporting-page',
  imports: [ReportingAmount],
  template: `
    <h1>Daily revenue</h1>
    <table>
      @for (entry of entries; track entry.id) {
        <tr class="entry-row">
          <td class="customer">{{ entry.customer }}</td>
          <td class="date">{{ date(entry.createdAt) }}</td>
          <td><reporting-amount [value]="entry.amount" /></td>
        </tr>
      }
    </table>
    <p class="total">{{ total() }}</p>
  `,
})
export class ReportingPage {
  protected readonly entries = getReportingEntries();

  protected total(): string {
    return formatPrice(sumReporting(this.entries.map((e) => e.amount)));
  }

  protected date(iso: string): string {
    return formatDate(iso);
  }
}
