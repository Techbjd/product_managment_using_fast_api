import { Button } from '../../../shared/ui/Button';
import { formatCurrency } from '../../../shared/lib/format';
import type { Product } from '../types';

interface ProductTableProps {
  products: Product[];
  onEdit: (product: Product) => void;
  onDelete: (product: Product) => void;
}

export function ProductTable({ products, onEdit, onDelete }: ProductTableProps) {
  return (
    <div
      className="table-wrap overflow-x-auto rounded-xl border border-border bg-surface shadow-card"
      role="region"
      aria-labelledby="products-caption"
      tabIndex={0}
    >
      <table className="responsive-table w-full border-collapse text-sm">
        <caption id="products-caption" className="sr-only">
          Products
        </caption>
        <thead className="bg-surface-muted text-left text-xs uppercase tracking-wide text-muted-foreground">
          <tr>
            <th scope="col" className="px-4 py-3 font-semibold">
              Product
            </th>
            <th scope="col" className="px-4 py-3 font-semibold">
              Category
            </th>
            <th scope="col" className="px-4 py-3 font-semibold">
              Subcategory
            </th>
            <th scope="col" className="px-4 py-3 text-right font-semibold">
              Price
            </th>
            <th scope="col" className="px-4 py-3 text-right font-semibold">
              Stock
            </th>
            <th scope="col" className="px-4 py-3">
              <span className="sr-only">Actions</span>
            </th>
          </tr>
        </thead>
        <tbody className="divide-y divide-border">
          {products.map((product) => (
            <tr
              key={product.id}
              className="transition-colors hover:bg-surface-muted/60"
            >
              <th
                scope="row"
                data-label="Product"
                className="px-4 py-3 text-left font-medium text-foreground"
              >
                {product.name}
              </th>
              <td
                data-label="Category"
                className="px-4 py-3 text-muted-foreground"
              >
                {product.subcategory.category.name}
              </td>
              <td
                data-label="Subcategory"
                className="px-4 py-3 text-muted-foreground"
              >
                {product.subcategory.name}
              </td>
              <td
                data-label="Price"
                className="px-4 py-3 text-right tabular-nums text-foreground"
              >
                {formatCurrency(product.price)}
              </td>
              <td
                data-label="Stock"
                className="px-4 py-3 text-right tabular-nums text-foreground"
              >
                {product.stock}
              </td>
              <td data-label="Actions" className="row-actions px-4 py-3">
                <div className="flex justify-end gap-1">
                  <Button
                    variant="ghost"
                    onClick={() => onEdit(product)}
                    aria-label={`Edit ${product.name}`}
                  >
                    Edit
                  </Button>
                  <Button
                    variant="ghost"
                    onClick={() => onDelete(product)}
                    aria-label={`Delete ${product.name}`}
                    className="text-danger hover:bg-red-50 hover:text-danger"
                  >
                    Delete
                  </Button>
                </div>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
