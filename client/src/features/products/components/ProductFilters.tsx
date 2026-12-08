import { Button } from '../../../shared/ui/Button';
import { controlClass } from '../../../shared/ui/Field';
import type { Category } from '../../categories/types';

interface ProductFiltersProps {
  search: string;
  category: string;
  subcategory: string;
  categories: Category[];
  disabled?: boolean;
  onChange: (patch: {
    search?: string;
    category?: string;
    subcategory?: string;
  }) => void;
  onManageCategories: () => void;
}

export function ProductFilters({
  search,
  category,
  subcategory,
  categories,
  disabled,
  onChange,
  onManageCategories,
}: ProductFiltersProps) {
  const selectedCategory = categories.find((item) => item.name === category);
  const subcategories = selectedCategory
    ? selectedCategory.subcategories
    : categories.flatMap((item) => item.subcategories);

  return (
    <div className="grid gap-3 rounded-xl border border-border bg-surface p-4 shadow-card lg:grid-cols-[minmax(0,1.4fr)_repeat(2,minmax(0,1fr))_auto] lg:items-center">
      <div>
        <label htmlFor="product-search" className="sr-only">
          Search products by name
        </label>
        <input
          id="product-search"
          type="search"
          placeholder="Search by name…"
          value={search}
          onChange={(event) => onChange({ search: event.target.value })}
          disabled={disabled}
          className={controlClass}
        />
      </div>

      <div>
        <label htmlFor="filter-category" className="sr-only">
          Filter by category
        </label>
        <select
          id="filter-category"
          value={category}
          onChange={(event) =>
            onChange({ category: event.target.value, subcategory: '' })
          }
          disabled={disabled}
          className={controlClass}
        >
          <option value="">All categories</option>
          {categories.map((item) => (
            <option key={item.id} value={item.name}>
              {item.name}
            </option>
          ))}
        </select>
      </div>

      <div>
        <label htmlFor="filter-subcategory" className="sr-only">
          Filter by subcategory
        </label>
        <select
          id="filter-subcategory"
          value={subcategory}
          onChange={(event) => onChange({ subcategory: event.target.value })}
          disabled={disabled || subcategories.length === 0}
          className={controlClass}
        >
          <option value="">All subcategories</option>
          {subcategories.map((item) => (
            <option key={item.id} value={item.name}>
              {item.name}
            </option>
          ))}
        </select>
      </div>

      <Button
        variant="secondary"
        onClick={onManageCategories}
        className="justify-center"
      >
        Manage categories
      </Button>
    </div>
  );
}
