/**
 * Customer-facing order number used in checkout confirmations and e-mails,
 * e.g. ORD/2026/000123 (year of creation + zero-padded sequential id).
 */
export function formatOrderNumber(
  id: number,
  createdAt: Date | string,
): string {
  const year = new Date(createdAt).getFullYear();
  return `ORD/${year}/${String(id).padStart(6, '0')}`;
}
