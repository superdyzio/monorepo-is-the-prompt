import { firstValueFrom } from 'rxjs';
import { ApiClient } from './api-client';

describe('ApiClient', () => {
  it('returns the product catalogue and single products', async () => {
    const api = new ApiClient();
    const products = await firstValueFrom(api.getProducts());
    expect(products.length).toBe(5);
    const grinder = await firstValueFrom(api.getProduct('p-300'));
    expect(grinder?.price).toBe(1249);
    expect(await firstValueFrom(api.getProduct('missing'))).toBeUndefined();
  });

  it('creates orders with the next sequential id and a rounded total', async () => {
    const api = new ApiClient();
    const order = await firstValueFrom(
      api.createOrder('Jan Zieliński', [
        {
          productId: 'p-100',
          name: 'Ethiopia Yirgacheffe 250 g',
          quantity: 3,
          unitPrice: 54.9,
        },
      ]),
    );
    expect(order.id).toBe(126);
    expect(order.total).toBe(164.7);
    expect(order.status).toBe('new');
    const orders = await firstValueFrom(api.getOrders());
    expect(orders.map((o) => o.id)).toContain(126);
  });
});
