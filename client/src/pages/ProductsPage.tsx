import { useEffect, useMemo, useState } from 'react';
import { errorMessage } from '../shared/api/errors';
import { formatCurrency } from '../shared/lib/format';
import { useDebouncedValue } from '../shared/hooks/useDebouncedValue';
import { Button } from '../shared/ui/Button';
import { EmptyState } from '../shared/ui/EmptyState';
import { Pagination } from '../shared/ui/Pagination';
import { Spinner } from '../shared/ui/Spinner';
import { CategoryManagerDialog, useCategories } from '../features/categories';
import {
  DeleteProductDialog,
  ProductFilters,
  ProductFormDialog,
  ProductTable,
  useProducts,
} from '../features/products';
import type { Product } from '../features/products';

const PAGE_SIZE = 20;

const statCards = [
  { key: 'products', label: 'Products on page' },
  { key: 'stock', label: 'Stock on page' },
  { key: 'value', label: 'Inventory value' },
  { key: 'categories', label: 'Categories' },
] as const;

export function ProductsPage() {
  const [search, setSearch] = useState('');
  const debouncedSearch = useDebouncedValue(search.trim(), 300);
  const [category, setCategory] = useState('');
  const [subcategory, setSubcategory] = useState('');
  const [page, setPage] = useState(0);

  const [formOpen, setFormOpen] = useState(false);
  const [editingProduct, setEditingProduct] = useState<Product | null>(null);
  const [deleteTarget, setDeleteTarget] = useState<Product | null>(null);
  const [categoriesOpen, setCategoriesOpen] = useState(false);

  const categoriesQuery = useCategories();
  const categories = categoriesQuery.data ?? [];

  const query = useMemo(
    () => ({
      search: debouncedSearch || undefined,
      category: category || undefined,
      subcategory: subcategory || undefined,
      limit: PAGE_SIZE,
      offset: page * PAGE_SIZE,
    }),
    [debouncedSearch, category, subcategory, page],
  );

  const productsQuery = useProducts(query);
  const products = productsQuery.data ?? [];

  useEffect(() => {
    setPage(0);
  }, [debouncedSearch, category, subcategory]);

  const stats = useMemo(() => {
    const stock = products.reduce((total, product) => total + product.stock, 0);
    const value = products.reduce(
      (total, product) => total + Number(product.price) * product.stock,
      0,
    );
    return { stock, value };
  }, [products]);

  function handleFilterChange(patch: {
    search?: string;
    category?: string;
    subcategory?: string;
  }) {
    if (patch.search !== undefined) setSearch(patch.search);
    if (patch.category !== undefined) setCategory(patch.category);
    if (patch.subcategory !== undefined) setSubcategory(patch.subcategory);
  }

  function openCreate() {
    setEditingProduct(null);
    setFormOpen(true);
  }

  function openEdit(product: Product) {
    setEditingProduct(product);
    setFormOpen(true);
  }

  const hasProducts = products.length > 0;
  const statValues: Record<(typeof statCards)[number]['key'], string | number> = {
    products: products.length,
    stock: stats.stock,
    value: formatCurrency(stats.value),
    categories: categories.length,
  };

  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p className="text-xs font-semibold uppercase tracking-[0.2em] text-primary">
            Catalog
          </p>
          <h1 className="mt-1 text-3xl font-semibold tracking-tight text-foreground sm:text-4xl">
            Products
          </h1>
          <p className="mt-2 max-w-xl text-sm text-muted-foreground">
            Browse, search and manage the product catalog.
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <Button onClick={openCreate}>New product</Button>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
        {statCards.map((card) => (
          <div
            key={card.key}
            className="rounded-xl border border-border bg-surface p-4 shadow-card"
          >
            <p className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
              {card.label}
            </p>
            <p className="mt-1 text-xl font-semibold tabular-nums text-foreground">
              {statValues[card.key]}
            </p>
          </div>
        ))}
      </div>

      {categoriesQuery.isError ? (
        <div
          className="flex flex-wrap items-center gap-3 rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-800"
          role="alert"
        >
          <span>
            Categories could not be loaded: {errorMessage(categoriesQuery.error)}
          </span>
        </div>
      ) : null}

      <ProductFilters
        search={search}
        category={category}
        subcategory={subcategory}
        categories={categories}
        onChange={handleFilterChange}
        onManageCategories={() => setCategoriesOpen(true)}
      />

      {productsQuery.isError ? (
        <div
          className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700"
          role="alert"
        >
          <span>{errorMessage(productsQuery.error)}</span>
          <Button
            variant="secondary"
            onClick={() => void productsQuery.refetch()}
          >
            Retry
          </Button>
        </div>
      ) : null}

      {productsQuery.isPending ? <Spinner label="Loading products…" /> : null}

      {!productsQuery.isPending &&
      !productsQuery.isError &&
      !hasProducts ? (
        <EmptyState
          title="No products found"
          description={
            debouncedSearch || category || subcategory
              ? 'Try a different search or clear the filters.'
              : 'Create your first product to get started.'
          }
          action={<Button onClick={openCreate}>Create a product</Button>}
        />
      ) : null}

      {hasProducts ? (
        <>
          <ProductTable
            products={products}
            onEdit={openEdit}
            onDelete={setDeleteTarget}
          />
          <Pagination
            page={page}
            pageSize={PAGE_SIZE}
            itemCount={products.length}
            hasNext={products.length === PAGE_SIZE}
            disabled={productsQuery.isFetching}
            onPrev={() => setPage((current) => Math.max(0, current - 1))}
            onNext={() => setPage((current) => current + 1)}
          />
        </>
      ) : null}

      <ProductFormDialog
        open={formOpen}
        product={editingProduct}
        categories={categories}
        onClose={() => {
          setFormOpen(false);
          setEditingProduct(null);
        }}
      />

      <DeleteProductDialog
        open={deleteTarget !== null}
        product={deleteTarget}
        onClose={() => setDeleteTarget(null)}
      />

      <CategoryManagerDialog
        open={categoriesOpen}
        onClose={() => setCategoriesOpen(false)}
      />
    </div>
  );
}
