import { TestBed } from '@angular/core/testing';
import { InvoicingAmount } from './invoicing-amount';

describe('InvoicingAmount', () => {
  it('renders the amount in złoty', async () => {
    const fixture = TestBed.createComponent(InvoicingAmount);
    fixture.componentRef.setInput('value', 1299.5);
    await fixture.whenStable();
    expect((fixture.nativeElement as HTMLElement).textContent).toBe(
      '1 299,50 zł',
    );
  });
});
