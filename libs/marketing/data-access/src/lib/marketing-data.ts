export interface MarketingEntry {
  id: number;
  customer: string;
  /** Amount in PLN, gross. */
  amount: number;
  createdAt: string;
}

export const MARKETING_ENTRIES: MarketingEntry[] = [
  {
    id: 1,
    customer: 'Kowalska',
    amount: 249.0,
    createdAt: '2026-03-14T10:12:00',
  },
  {
    id: 2,
    customer: 'Nowak',
    amount: 1299.5,
    createdAt: '2026-03-15T09:00:00',
  },
  {
    id: 3,
    customer: 'Wiśniewski',
    amount: 89.99,
    createdAt: '2026-03-16T16:45:00',
  },
];

export function getMarketingEntries(): MarketingEntry[] {
  return MARKETING_ENTRIES;
}
