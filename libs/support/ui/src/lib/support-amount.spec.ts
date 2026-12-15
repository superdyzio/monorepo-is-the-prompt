import { TestBed } from '@angular/core/testing';
import { SupportAmount } from './support-amount';

describe('SupportAmount', () => {
  it('renders the amount in złoty', async () => {
    const fixture = TestBed.createComponent(SupportAmount);
    fixture.componentRef.setInput('value', 1299.5);
    await fixture.whenStable();
    expect((fixture.nativeElement as HTMLElement).textContent).toBe(
      '1 299,50 zł',
    );
  });
});
