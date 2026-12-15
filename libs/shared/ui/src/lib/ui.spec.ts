import { Component } from '@angular/core';
import { TestBed } from '@angular/core/testing';
import { Card } from './card';
import { StatusBadge } from './status-badge';

@Component({
  imports: [Card],
  template: `<ui-card title="Summary"><p class="body">3 items</p></ui-card>`,
})
class CardHost {}

describe('shared ui', () => {
  it('Card renders its title and projected content', async () => {
    const fixture = TestBed.createComponent(CardHost);
    await fixture.whenStable();
    const el = fixture.nativeElement as HTMLElement;
    expect(el.querySelector('.card__title')?.textContent).toBe('Summary');
    expect(el.querySelector('.body')?.textContent).toBe('3 items');
  });

  it('StatusBadge shows a human label and a status modifier class', async () => {
    const fixture = TestBed.createComponent(StatusBadge);
    fixture.componentRef.setInput('status', 'shipped');
    await fixture.whenStable();
    const badge = (fixture.nativeElement as HTMLElement).querySelector('span');
    expect(badge?.textContent).toBe('Shipped');
    expect(badge?.classList).toContain('badge--shipped');
  });
});
