import { request } from '../../../shared/api/http';
import { endpoints } from '../../../shared/api/endpoints';
import type { Category, Subcategory } from '../types';

function buildQuery(params: { limit?: number; offset?: number }): string {
  const query = new URLSearchParams();
  if (params.limit !== undefined) query.set('limit', String(params.limit));
  if (params.offset !== undefined) query.set('offset', String(params.offset));
  const value = query.toString();
  return value ? `?${value}` : '';
}

export const categoriesApi = {
  list: (params: { limit?: number; offset?: number } = {}) =>
    request<Category[]>(`${endpoints.categories}${buildQuery(params)}`),

  create: (name: string) =>
    request<Category>(endpoints.categories, {
      method: 'POST',
      body: JSON.stringify({ name }),
    }),

  createSubcategory: (categoryId: number, name: string) =>
    request<Subcategory>(`${endpoints.categories}/${categoryId}/subcategories`, {
      method: 'POST',
      body: JSON.stringify({ name }),
    }),
};
