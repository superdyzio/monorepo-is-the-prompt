import { Component, inject, signal } from '@angular/core';
import { CartService, OrderService } from '@shop-ws/checkout-data-access';
import { formatOrderNumber } from '@shop-ws/checkout-util';
import { Card } from '@shop-ws/shared-ui';
import { formatPrice } from '@shop-ws/shared-util-format';

@Component({
  selector: 'checkout-cart-page',
  imports: [Card],
  template: `
    <ui-card title="Your cart">
      @if (confirmation(); as message) {
        <p class="confirmation">{{ message }}</p>
      }
      <ul class="lines">
        @for (item of cart.items(); track item.productId) {
          <li class="line">
            {{ item.quantity }} × {{ item.name }} —
            {{ price(item.unitPrice * item.quantity) }}
            <button type="button" (click)="cart.remove(item.productId)">
              Remove
            </button>
          </li>
        } @empty {
          <li class="empty">Your cart is empty.</li>
        }
      </ul>
      @if (cart.discountPercent() > 0) {
        <p class="discount">
          Discount {{ cart.discountPercent() }}%: −{{
            price(cart.total() - cart.payableTotal())
          }}
        </p>
      }
      <p class="total">Total: {{ price(cart.payableTotal()) }}</p>
      <button
        type="button"
        class="place-order"
        [disabled]="cart.count() === 0"
        (click)="placeOrder()"
      >
        Place order
      </button>
    </ui-card>
  `,
})
export class CartPage {
  protected readonly cart = inject(CartService);
  private readonly orders = inject(OrderService);
  protected readonly confirmation = signal<string | null>(null);

  protected price(amount: number): string {
    return formatPrice(amount);
  }

  placeOrder(): void {
    this.orders.placeOrder('Guest').subscribe((order) => {
      this.confirmation.set(
        `Order ${formatOrderNumber(order.id, order.createdAt)} confirmed`,
      );
    });
  }
}
