import { TestBed } from '@angular/core/testing';
import { PaymentsAmount } from './payments-amount';

describe('PaymentsAmount', () => {
  it('renders the amount in złoty', async () => {
    const fixture = TestBed.createComponent(PaymentsAmount);
    fixture.componentRef.setInput('value', 1299.5);
    await fixture.whenStable();
    expect((fixture.nativeElement as HTMLElement).textContent).toBe(
      '1 299,50 zł',
    );
  });
});
