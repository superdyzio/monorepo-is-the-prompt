import { Component, inject } from '@angular/core';
import { toSignal } from '@angular/core/rxjs-interop';
import { ApiClient } from '@shop-ws/shared-data-access-api';
import { StatusBadge } from '@shop-ws/shared-ui';
import { formatDate, formatPrice } from '@shop-ws/shared-util-format';

/** Admin panel: list of all orders. */
@Component({
  selector: 'admin-orders-list',
  imports: [StatusBadge],
  template: `
    <h1>Orders</h1>
    <table class="orders">
      <thead>
        <tr>
          <th>Order</th>
          <th>Date</th>
          <th>Customer</th>
          <th>Total</th>
          <th>Status</th>
        </tr>
      </thead>
      <tbody>
        @for (order of orders(); track order.id) {
          <tr class="order-row">
            <td class="order-number">#{{ order.id }}</td>
            <td class="order-date">{{ date(order.createdAt) }}</td>
            <td class="order-customer">{{ order.customer }}</td>
            <td class="order-total">{{ price(order.total) }}</td>
            <td><ui-status-badge [status]="order.status" /></td>
          </tr>
        }
      </tbody>
    </table>
  `,
})
export class OrdersList {
  protected readonly orders = toSignal(inject(ApiClient).getOrders(), {
    initialValue: [],
  });

  protected price(amount: number): string {
    return formatPrice(amount);
  }

  protected date(iso: string): string {
    return formatDate(iso);
  }
}
