import { TestBed } from '@angular/core/testing';
import { ProductsAdmin } from './products-admin';

describe('ProductsAdmin', () => {
  it('lists products with shop prices', async () => {
    const fixture = TestBed.createComponent(ProductsAdmin);
    await fixture.whenStable();
    const rows = (fixture.nativeElement as HTMLElement).querySelectorAll(
      '.product-row',
    );
    expect(rows.length).toBe(5);
    expect(rows[4].querySelector('.price')?.textContent).toBe('119,99 zł');
  });

  it('highlights products with low stock', async () => {
    const fixture = TestBed.createComponent(ProductsAdmin);
    await fixture.whenStable();
    const low = Array.from(
      (fixture.nativeElement as HTMLElement).querySelectorAll(
        '.low-stock .name',
      ),
    ).map((td) => td.textContent);
    expect(low).toEqual([
      'Sencha Kagoshima 100 g',
      'Hand grinder Comandante C40',
    ]);
  });
});
