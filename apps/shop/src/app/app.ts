import { Component, computed, inject } from '@angular/core';
import { RouterLink, RouterOutlet } from '@angular/router';
import { CartService } from '@shop-ws/checkout-data-access';
import { formatPrice } from '@shop-ws/shared-util-format';

@Component({
  imports: [RouterOutlet, RouterLink],
  selector: 'app-root',
  templateUrl: './app.html',
  styleUrl: './app.css',
})
export class App {
  private readonly cart = inject(CartService);
  protected readonly cartSummary = computed(
    () => `${this.cart.count()} items · ${formatPrice(this.cart.total())}`,
  );
}
