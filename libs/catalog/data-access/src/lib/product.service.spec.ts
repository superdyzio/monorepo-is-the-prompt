import { TestBed } from '@angular/core/testing';
import { firstValueFrom } from 'rxjs';
import { ProductService } from './product.service';

describe('ProductService', () => {
  it('filters the catalogue by category', async () => {
    const service = TestBed.inject(ProductService);
    const equipment = await firstValueFrom(service.list('equipment'));
    expect(equipment.map((p) => p.id)).toEqual(['p-300', 'p-301']);
  });

  it('searches product names case-insensitively', async () => {
    const service = TestBed.inject(ProductService);
    const result = await firstValueFrom(service.search('  BRAZIL '));
    expect(result.length).toBe(1);
    expect(result[0].name).toBe('Brazil Cerrado 1 kg');
  });
});
