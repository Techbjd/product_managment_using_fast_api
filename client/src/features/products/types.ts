export interface CategoryRef {
  id: number;
  name: string;
}

export interface SubcategoryRef {
  id: number;
  name: string;
  category: CategoryRef;
}

export interface Product {
  id: number;
  name: string;
  subcategory_id: number;
  price: string;
  stock: number;
  created_at: string | null;
  updated_at: string | null;
  subcategory: SubcategoryRef;
}

export interface ProductInput {
  name: string;
  subcategory_id: number;
  price: number;
  stock: number;
}

export type ProductUpdateInput = Partial<ProductInput>;

export interface ProductQuery {
  search?: string;
  category?: string;
  subcategory?: string;
  limit?: number;
  offset?: number;
}
