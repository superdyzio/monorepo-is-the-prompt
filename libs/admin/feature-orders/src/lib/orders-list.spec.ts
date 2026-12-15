import { TestBed } from '@angular/core/testing';
import { OrdersList } from './orders-list';

describe('OrdersList', () => {
  async function render(): Promise<HTMLElement> {
    const fixture = TestBed.createComponent(OrdersList);
    await fixture.whenStable();
    return fixture.nativeElement as HTMLElement;
  }

  it('renders one row per order with number, date and customer', async () => {
    const el = await render();
    const rows = el.querySelectorAll('.order-row');
    expect(rows.length).toBe(3);
    expect(rows[0].querySelector('.order-number')?.textContent).toBe('#123');
    expect(rows[0].querySelector('.order-date')?.textContent).toBe(
      '14.03.2026',
    );
    expect(rows[0].querySelector('.order-customer')?.textContent).toBe(
      'Anna Kowalska',
    );
  });

  it('shows order totals as prices', async () => {
    const el = await render();
    const totals = Array.from(el.querySelectorAll('.order-total')).map(
      (td) => td.textContent,
    );
    expect(totals).toEqual(['1 249,00 PLN', '229,79 PLN', '118,50 PLN']);
  });
});
