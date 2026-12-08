import { request } from '../../../shared/api/http';
import { endpoints } from '../../../shared/api/endpoints';
import type {
  Product,
  ProductInput,
  ProductQuery,
  ProductUpdateInput,
} from '../types';

function buildQuery(params: ProductQuery): string {
  const query = new URLSearchParams();
  if (params.search) query.set('search', params.search);
  if (params.category) query.set('category', params.category);
  if (params.subcategory) query.set('subcategory', params.subcategory);
  if (params.limit !== undefined) query.set('limit', String(params.limit));
  if (params.offset !== undefined) query.set('offset', String(params.offset));
  const value = query.toString();
  return value ? `?${value}` : '';
}

export const productsApi = {
  list: (params: ProductQuery = {}) =>
    request<Product[]>(`${endpoints.products}${buildQuery(params)}`),

  get: (id: number) => request<Product>(`${endpoints.products}/${id}`),

  create: (input: ProductInput) =>
    request<Product>(endpoints.products, {
      method: 'POST',
      body: JSON.stringify(input),
    }),

  update: (id: number, input: ProductUpdateInput) =>
    request<Product>(`${endpoints.products}/${id}`, {
      method: 'PUT',
      body: JSON.stringify(input),
    }),

  remove: (id: number) =>
    request<void>(`${endpoints.products}/${id}`, { method: 'DELETE' }),
};
