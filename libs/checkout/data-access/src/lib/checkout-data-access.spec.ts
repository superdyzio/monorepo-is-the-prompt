import { TestBed } from '@angular/core/testing';
import { firstValueFrom } from 'rxjs';
import { CartService } from './cart.service';
import { OrderService } from './order.service';

const BEANS = { id: 'p-100', name: 'Ethiopia Yirgacheffe 250 g', price: 54.9 };
const DRIPPER = { id: 'p-301', name: 'V60 dripper 02', price: 119.99 };

describe('CartService', () => {
  it('merges quantities of the same product and computes the total', () => {
    const cart = TestBed.inject(CartService);
    cart.add(BEANS);
    cart.add(BEANS, 2);
    cart.add(DRIPPER);
    expect(cart.items().length).toBe(2);
    expect(cart.count()).toBe(4);
    expect(cart.total()).toBe(284.69);
  });

  it('applies a 10% discount only when the subtotal is over 500 PLN', () => {
    const cart = TestBed.inject(CartService);
    cart.add({ id: 'x', name: 'X', price: 500 });
    expect(cart.discount()).toBe(0);
    expect(cart.total()).toBe(500);
    cart.add(BEANS);
    expect(cart.subtotal()).toBe(554.9);
    expect(cart.discount()).toBe(55.49);
    expect(cart.total()).toBe(499.41);
  });

  it('removes products from the cart', () => {
    const cart = TestBed.inject(CartService);
    cart.add(BEANS);
    cart.add(DRIPPER);
    cart.remove('p-100');
    expect(cart.items().map((i) => i.productId)).toEqual(['p-301']);
  });
});

describe('OrderService', () => {
  it('places an order from the cart contents and empties the cart', async () => {
    const cart = TestBed.inject(CartService);
    const orders = TestBed.inject(OrderService);
    cart.add(DRIPPER, 2);
    const order = await firstValueFrom(orders.placeOrder('Ewa Lis'));
    expect(order.total).toBe(239.98);
    expect(order.lines[0].quantity).toBe(2);
    expect(cart.count()).toBe(0);
  });

  it('stores the discounted total on orders over 500 PLN', async () => {
    const cart = TestBed.inject(CartService);
    const orders = TestBed.inject(OrderService);
    cart.add(DRIPPER, 5);
    const order = await firstValueFrom(orders.placeOrder('Ewa Lis'));
    expect(order.total).toBe(539.96);
  });
});
