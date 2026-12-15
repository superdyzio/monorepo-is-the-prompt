import { Injectable, inject } from '@angular/core';
import { ApiClient, Order } from '@shop-ws/shared-data-access-api';
import { Observable, tap } from 'rxjs';
import { CartService } from './cart.service';

@Injectable({ providedIn: 'root' })
export class OrderService {
  private readonly api = inject(ApiClient);
  private readonly cart = inject(CartService);

  placeOrder(customer: string): Observable<Order> {
    const lines = this.cart.items().map((i) => ({
      productId: i.productId,
      name: i.name,
      quantity: i.quantity,
      unitPrice: i.unitPrice,
    }));
    return this.api
      .createOrder(customer, lines, this.cart.discountPercent())
      .pipe(tap(() => this.cart.clear()));
  }
}
