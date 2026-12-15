import { TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';
import { CartService } from '@shop-ws/checkout-data-access';
import { App } from './app';

describe('App (shop)', () => {
  beforeEach(() => {
    TestBed.configureTestingModule({
      imports: [App],
      providers: [provideRouter([])],
    });
  });

  it('shows an empty cart summary in the header', async () => {
    const fixture = TestBed.createComponent(App);
    await fixture.whenStable();
    const summary = (fixture.nativeElement as HTMLElement).querySelector(
      '.cart-summary',
    );
    expect(summary?.textContent).toBe('Cart: 0 items · 0,00 zł');
  });

  it('updates the header when products are added to the cart', async () => {
    const fixture = TestBed.createComponent(App);
    TestBed.inject(CartService).add(
      { id: 'p-101', name: 'Brazil Cerrado 1 kg', price: 129 },
      2,
    );
    await fixture.whenStable();
    const summary = (fixture.nativeElement as HTMLElement).querySelector(
      '.cart-summary',
    );
    expect(summary?.textContent).toBe('Cart: 2 items · 258,00 zł');
  });
});
