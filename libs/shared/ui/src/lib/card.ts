import { Component, input } from '@angular/core';

@Component({
  selector: 'ui-card',
  template: `
    <section class="card">
      <h2 class="card__title">{{ title() }}</h2>
      <ng-content />
    </section>
  `,
  styles: `
    .card {
      border: 1px solid #ddd;
      border-radius: 8px;
      padding: 16px;
    }
  `,
})
export class Card {
  readonly title = input.required<string>();
}
