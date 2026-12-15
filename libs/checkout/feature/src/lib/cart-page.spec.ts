import { TestBed } from '@angular/core/testing';
import { CartService } from '@shop-ws/checkout-data-access';
import { CartPage } from './cart-page';

describe('CartPage', () => {
  it('lists cart lines and the total in złoty', async () => {
    const cart = TestBed.inject(CartService);
    cart.add(
      { id: 'p-100', name: 'Ethiopia Yirgacheffe 250 g', price: 54.9 },
      2,
    );
    cart.add({ id: 'p-300', name: 'Hand grinder Comandante C40', price: 1249 });
    const fixture = TestBed.createComponent(CartPage);
    await fixture.whenStable();
    const el = fixture.nativeElement as HTMLElement;
    expect(el.querySelectorAll('.line').length).toBe(2);
    expect(el.querySelector('.line')?.textContent).toContain('109,80 zł');
    expect(el.querySelector('.total')?.textContent).toContain('1 222,92 zł');
    expect(el.querySelector('.discount')?.textContent).toContain('135,88 zł');
  });

  it('confirms a placed order with the customer-facing order number', async () => {
    const cart = TestBed.inject(CartService);
    cart.add({ id: 'p-301', name: 'V60 dripper 02', price: 119.99 });
    const fixture = TestBed.createComponent(CartPage);
    await fixture.whenStable();
    fixture.componentInstance.placeOrder();
    await fixture.whenStable();
    const el = fixture.nativeElement as HTMLElement;
    expect(el.querySelector('.confirmation')?.textContent).toMatch(
      /Order ORD\/\d{4}\/000126 confirmed/,
    );
    expect(el.querySelector('.total')?.textContent).toContain('0,00 zł');
  });

  it('does not discount orders of 500 PLN or less', async () => {
    const cart = TestBed.inject(CartService);
    cart.add({ id: 'p-500', name: 'Beans 500', price: 500 });
    const fixture = TestBed.createComponent(CartPage);
    await fixture.whenStable();
    const el = fixture.nativeElement as HTMLElement;
    expect(el.querySelector('.discount')).toBeNull();
    expect(el.querySelector('.total')?.textContent).toContain('500,00 zł');
  });
});
