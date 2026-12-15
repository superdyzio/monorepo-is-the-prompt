import { Injectable } from '@angular/core';
import { Observable, of } from 'rxjs';
import { calculateDiscount } from './discount';
import { ORDERS, PRODUCTS } from './fixtures';
import { Order, OrderLine, Product } from './models';

/**
 * In-memory backend used by both the shop and the admin panel.
 * Amounts are stored as plain numbers (major currency units).
 */
@Injectable({ providedIn: 'root' })
export class ApiClient {
  private products: Product[] = structuredClone(PRODUCTS);
  private orders: Order[] = structuredClone(ORDERS);

  getProducts(): Observable<Product[]> {
    return of(structuredClone(this.products));
  }

  getProduct(id: string): Observable<Product | undefined> {
    return of(structuredClone(this.products.find((p) => p.id === id)));
  }

  getOrders(): Observable<Order[]> {
    return of(structuredClone(this.orders));
  }

  createOrder(customer: string, lines: OrderLine[]): Observable<Order> {
    const id = Math.max(0, ...this.orders.map((o) => o.id)) + 1;
    const subtotal =
      Math.round(
        lines.reduce((sum, l) => sum + l.unitPrice * l.quantity, 0) * 100,
      ) / 100;
    const total =
      Math.round((subtotal - calculateDiscount(subtotal)) * 100) / 100;
    const order: Order = {
      id,
      createdAt: new Date().toISOString(),
      customer,
      lines: structuredClone(lines),
      total,
      status: 'new',
    };
    this.orders = [...this.orders, order];
    return of(structuredClone(order));
  }
}
