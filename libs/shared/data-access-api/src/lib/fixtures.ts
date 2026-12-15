import { Order, Product } from './models';

export const PRODUCTS: Product[] = [
  {
    id: 'p-100',
    name: 'Ethiopia Yirgacheffe 250 g',
    description: 'Washed, light roast with jasmine and bergamot notes.',
    category: 'coffee',
    price: 54.9,
    stock: 42,
  },
  {
    id: 'p-101',
    name: 'Brazil Cerrado 1 kg',
    description: 'Natural process, chocolate and hazelnut, ideal for espresso.',
    category: 'coffee',
    price: 129,
    stock: 12,
  },
  {
    id: 'p-200',
    name: 'Sencha Kagoshima 100 g',
    description: 'Japanese green tea, steamed, grassy and sweet.',
    category: 'tea',
    price: 39.5,
    stock: 3,
  },
  {
    id: 'p-300',
    name: 'Hand grinder Comandante C40',
    description: 'Conical burr hand grinder with stainless steel burrs.',
    category: 'equipment',
    price: 1249,
    stock: 4,
  },
  {
    id: 'p-301',
    name: 'V60 dripper 02',
    description: 'Ceramic pour-over dripper, size 02.',
    category: 'equipment',
    price: 119.99,
    stock: 25,
  },
];

export const ORDERS: Order[] = [
  {
    id: 123,
    createdAt: '2026-03-14T10:15:00',
    customer: 'Anna Kowalska',
    lines: [
      {
        productId: 'p-300',
        name: 'Hand grinder Comandante C40',
        quantity: 1,
        unitPrice: 1249,
      },
    ],
    total: 1249,
    status: 'paid',
  },
  {
    id: 124,
    createdAt: '2026-03-15T08:40:00',
    customer: 'Piotr Nowak',
    lines: [
      {
        productId: 'p-100',
        name: 'Ethiopia Yirgacheffe 250 g',
        quantity: 2,
        unitPrice: 54.9,
      },
      {
        productId: 'p-301',
        name: 'V60 dripper 02',
        quantity: 1,
        unitPrice: 119.99,
      },
    ],
    total: 229.79,
    status: 'shipped',
  },
  {
    id: 125,
    createdAt: '2026-03-16T19:05:00',
    customer: 'Zofia Wiśniewska',
    lines: [
      {
        productId: 'p-200',
        name: 'Sencha Kagoshima 100 g',
        quantity: 3,
        unitPrice: 39.5,
      },
    ],
    total: 118.5,
    status: 'new',
  },
];
