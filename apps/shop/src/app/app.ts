import { Component, computed, inject } from '@angular/core';
import { RouterLink, RouterOutlet } from '@angular/router';
import { CartService } from '@shop-ws/checkout-data-access';
// eslint-disable-next-line @nx/enforce-module-boundaries
import { formatPrice } from '../../../../libs/shared/util-format/src/lib/format-price';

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
