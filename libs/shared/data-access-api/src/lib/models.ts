export interface Product {
  id: string;
  name: string;
  description: string;
  category: 'coffee' | 'tea' | 'equipment';
  /** Price in PLN, gross. */
  price: number;
  stock: number;
}

export type OrderStatus = 'new' | 'paid' | 'shipped' | 'cancelled';

export interface OrderLine {
  productId: string;
  name: string;
  quantity: number;
  unitPrice: number;
}

export interface Order {
  /** Sequential order id, unique per shop. */
  id: number;
  /** ISO timestamp of order creation. */
  createdAt: string;
  customer: string;
  lines: OrderLine[];
  total: number;
  status: OrderStatus;
}
