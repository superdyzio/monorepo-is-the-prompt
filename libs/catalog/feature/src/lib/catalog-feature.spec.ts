import { TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';
import { ProductDetail } from './product-detail';
import { ProductList } from './product-list';

describe('ProductList', () => {
  it('shows every product with its price in złoty', async () => {
    TestBed.configureTestingModule({ providers: [provideRouter([])] });
    const fixture = TestBed.createComponent(ProductList);
    await fixture.whenStable();
    const items = (fixture.nativeElement as HTMLElement).querySelectorAll(
      '.product',
    );
    expect(items.length).toBe(5);
    expect(items[3].querySelector('.price')?.textContent).toBe('1 249,00 zł');
  });
});

describe('ProductDetail', () => {
  it('renders the product page with price and stock', async () => {
    const fixture = TestBed.createComponent(ProductDetail);
    fixture.componentRef.setInput('id', 'p-101');
    await fixture.whenStable();
    const el = fixture.nativeElement as HTMLElement;
    expect(el.querySelector('.card__title')?.textContent).toBe(
      'Brazil Cerrado 1 kg',
    );
    expect(el.querySelector('.price')?.textContent).toBe('129,00 zł');
    expect(el.querySelector('.stock')?.textContent?.trim()).toBe(
      'In stock: 12',
    );
  });

  it('shows a not-found message for unknown products', async () => {
    const fixture = TestBed.createComponent(ProductDetail);
    fixture.componentRef.setInput('id', 'nope');
    await fixture.whenStable();
    expect(
      (fixture.nativeElement as HTMLElement).querySelector('.not-found'),
    ).toBeTruthy();
  });
});
