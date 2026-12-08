import { useEffect, useState } from 'react';
import type { FormEvent } from 'react';
import { errorMessage } from '../../../shared/api/errors';
import { Button } from '../../../shared/ui/Button';
import { controlClass, Field } from '../../../shared/ui/Field';
import { Modal } from '../../../shared/ui/Modal';
import type { Category } from '../../categories/types';
import { useCreateProduct, useUpdateProduct } from '../hooks/useProducts';
import type { Product } from '../types';

interface ProductFormDialogProps {
  open: boolean;
  product: Product | null;
  categories: Category[];
  onClose: () => void;
}

interface FormState {
  name: string;
  categoryId: string;
  subcategoryId: string;
  price: string;
  stock: string;
}

const EMPTY_FORM: FormState = {
  name: '',
  categoryId: '',
  subcategoryId: '',
  price: '0',
  stock: '0',
};

export function ProductFormDialog({
  open,
  product,
  categories,
  onClose,
}: ProductFormDialogProps) {
  const [form, setForm] = useState<FormState>(EMPTY_FORM);
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [serverError, setServerError] = useState('');
  const createProduct = useCreateProduct();
  const updateProduct = useUpdateProduct();
  const pending = createProduct.isPending || updateProduct.isPending;

  useEffect(() => {
    if (!open) return;
    if (product) {
      setForm({
        name: product.name,
        categoryId: String(product.subcategory.category.id),
        subcategoryId: String(product.subcategory_id),
        price: product.price,
        stock: String(product.stock),
      });
    } else {
      setForm(EMPTY_FORM);
    }
    setErrors({});
    setServerError('');
  }, [open, product]);

  const selectedCategory = categories.find(
    (item) => String(item.id) === form.categoryId,
  );
  const subcategories = selectedCategory?.subcategories ?? [];

  function update<K extends keyof FormState>(key: K, value: FormState[K]) {
    setForm((previous) => ({ ...previous, [key]: value }));
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    const nextErrors: Record<string, string> = {};
    const name = form.name.trim();
    if (!name) nextErrors.name = 'Name is required';
    else if (name.length > 100) nextErrors.name = 'Use 100 characters or fewer';
    if (!form.subcategoryId) nextErrors.subcategory = 'Choose a subcategory';

    const price = Number(form.price);
    if (!Number.isFinite(price) || price < 0) {
      nextErrors.price = 'Price must be 0 or more';
    }

    const stock = Number(form.stock);
    if (!Number.isInteger(stock) || stock < 0) {
      nextErrors.stock = 'Stock must be a whole number, 0 or more';
    }

    if (Object.keys(nextErrors).length > 0) {
      setErrors(nextErrors);
      return;
    }

    setErrors({});
    setServerError('');

    const input = {
      name,
      subcategory_id: Number(form.subcategoryId),
      price,
      stock,
    };

    try {
      if (product) {
        await updateProduct.mutateAsync({ id: product.id, input });
      } else {
        await createProduct.mutateAsync(input);
      }
      onClose();
    } catch (error) {
      setServerError(errorMessage(error));
    }
  }

  return (
    <Modal
      open={open}
      title={product ? 'Edit product' : 'New product'}
      onClose={onClose}
      footer={
        <>
          <Button variant="secondary" onClick={onClose} disabled={pending}>
            Cancel
          </Button>
          <Button type="submit" form="product-form" loading={pending}>
            {product ? 'Save changes' : 'Create product'}
          </Button>
        </>
      }
    >
      <form
        id="product-form"
        className="space-y-4"
        onSubmit={handleSubmit}
        noValidate
      >
        {serverError ? (
          <p
            className="rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700"
            role="alert"
          >
            {serverError}
          </p>
        ) : null}

        <Field label="Name" htmlFor="product-name" error={errors.name}>
          <input
            id="product-name"
            data-autofocus
            value={form.name}
            onChange={(event) => update('name', event.target.value)}
            maxLength={100}
            placeholder="e.g. Wireless Headphones 500"
            required
            className={controlClass}
          />
        </Field>

        <div className="grid gap-4 sm:grid-cols-2">
          <Field
            label="Category"
            htmlFor="product-category"
            hint={
              categories.length === 0
                ? 'Create a category first via “Manage categories”.'
                : undefined
            }
          >
            <select
              id="product-category"
              value={form.categoryId}
              onChange={(event) => {
                update('categoryId', event.target.value);
                update('subcategoryId', '');
              }}
              className={controlClass}
            >
              <option value="">Select a category…</option>
              {categories.map((item) => (
                <option key={item.id} value={item.id}>
                  {item.name}
                </option>
              ))}
            </select>
          </Field>

          <Field
            label="Subcategory"
            htmlFor="product-subcategory"
            error={errors.subcategory}
            hint={
              selectedCategory && subcategories.length === 0
                ? 'This category has no subcategories yet.'
                : undefined
            }
          >
            <select
              id="product-subcategory"
              value={form.subcategoryId}
              onChange={(event) => update('subcategoryId', event.target.value)}
              disabled={!selectedCategory || subcategories.length === 0}
              required
              className={controlClass}
            >
              <option value="">Select a subcategory…</option>
              {subcategories.map((item) => (
                <option key={item.id} value={item.id}>
                  {item.name}
                </option>
              ))}
            </select>
          </Field>
        </div>

        <div className="grid gap-4 sm:grid-cols-2">
          <Field label="Price" htmlFor="product-price" error={errors.price}>
            <input
              id="product-price"
              type="number"
              min="0"
              step="0.01"
              inputMode="decimal"
              value={form.price}
              onChange={(event) => update('price', event.target.value)}
              required
              className={controlClass}
            />
          </Field>

          <Field label="Stock" htmlFor="product-stock" error={errors.stock}>
            <input
              id="product-stock"
              type="number"
              min="0"
              step="1"
              inputMode="numeric"
              value={form.stock}
              onChange={(event) => update('stock', event.target.value)}
              required
              className={controlClass}
            />
          </Field>
        </div>
      </form>
    </Modal>
  );
}
