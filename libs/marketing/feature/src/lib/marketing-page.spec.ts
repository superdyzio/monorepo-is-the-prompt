import { TestBed } from '@angular/core/testing';
import { MarketingPage } from './marketing-page';

describe('MarketingPage', () => {
  it('lists entries and the total in złoty', async () => {
    const fixture = TestBed.createComponent(MarketingPage);
    await fixture.whenStable();
    const el = fixture.nativeElement as HTMLElement;
    expect(el.querySelectorAll('.entry-row').length).toBe(3);
    expect(el.querySelector('.amount')?.textContent).toBe('249,00 zł');
    expect(el.querySelector('.total')?.textContent).toBe('1 638,49 zł');
  });
});
