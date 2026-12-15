import { Component, computed, input } from '@angular/core';

export type BadgeStatus = 'new' | 'paid' | 'shipped' | 'cancelled';

const LABELS: Record<BadgeStatus, string> = {
  new: 'New',
  paid: 'Paid',
  shipped: 'Shipped',
  cancelled: 'Cancelled',
};

@Component({
  selector: 'ui-status-badge',
  template: `<span class="badge" [class]="'badge badge--' + status()">{{
    label()
  }}</span>`,
})
export class StatusBadge {
  readonly status = input.required<BadgeStatus>();
  protected readonly label = computed(() => LABELS[this.status()]);
}
