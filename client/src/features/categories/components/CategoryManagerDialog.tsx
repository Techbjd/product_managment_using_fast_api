import { useEffect, useState } from 'react';
import type { FormEvent } from 'react';
import { errorMessage } from '../../../shared/api/errors';
import { Button } from '../../../shared/ui/Button';
// import { controlClass } from '../../../shared/ui/Field';
import { Modal } from '../../../shared/ui/Modal';
import { Spinner } from '../../../shared/ui/Spinner';
import {
  useCategories,
  useCreateCategory,
  useCreateSubcategory,
} from '../hooks/useCategories';

interface CategoryManagerDialogProps {
  open: boolean;
  onClose: () => void;
}

const errorBanner =
  'rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700';

export function CategoryManagerDialog({
  open,
  onClose,
}: CategoryManagerDialogProps) {
  const categoriesQuery = useCategories();
  const categories = categoriesQuery.data ?? [];
  const createCategory = useCreateCategory();
  const createSubcategory = useCreateSubcategory();

  const [newCategory, setNewCategory] = useState('');
  const [newSubcategory, setNewSubcategory] = useState('');
  const [parentId, setParentId] = useState('');
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [notice, setNotice] = useState('');

  useEffect(() => {
    if (!open) return;
    setErrors({});
    setNotice('');
  }, [open]);

  useEffect(() => {
    if (!open) return;
    const stillValid = categories.some(
      (item) => String(item.id) === parentId,
    );
    if (!stillValid && categories.length > 0) {
      setParentId(String(categories[0].id));
    }
  }, [open, categories, parentId]);

  async function handleCreateCategory(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const name = newCategory.trim();
    if (!name) {
      setErrors((previous) => ({
        ...previous,
        category: 'Enter a category name',
      }));
      return;
    }
    try {
      const created = await createCategory.mutateAsync(name);
      setNewCategory('');
      setParentId(String(created.id));
      setErrors((previous) => ({ ...previous, category: '' }));
      setNotice(`Category “${created.name}” added.`);
    } catch (caught) {
      setErrors((previous) => ({
        ...previous,
        category: errorMessage(caught),
      }));
    }
  }

  async function handleCreateSubcategory(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const name = newSubcategory.trim();
    if (!parentId || !name) {
      setErrors((previous) => ({
        ...previous,
        subcategory: 'Pick a category and enter a name',
      }));
      return;
    }
    try {
      const created = await createSubcategory.mutateAsync({
        categoryId: Number(parentId),
        name,
      });
      setNewSubcategory('');
      setErrors((previous) => ({ ...previous, subcategory: '' }));
      setNotice(`Subcategory “${created.name}” added.`);
    } catch (caught) {
      setErrors((previous) => ({
        ...previous,
        subcategory: errorMessage(caught),
      }));
    }
  }

  return (
    <Modal
      open={open}
      title="Categories"
      onClose={onClose}
      wide
      footer={
        <Button variant="secondary" onClick={onClose}>
          Done
        </Button>
      }
    >
      <div className="space-y-6">
        {categoriesQuery.isPending ? (
          <Spinner label="Loading categories…" />
        ) : null}

        {categoriesQuery.isError ? (
          <p className={errorBanner} role="alert">
            {errorMessage(categoriesQuery.error)}
          </p>
        ) : null}

        <section className="space-y-3">
          <h3 className="text-sm foLastnt-semibold uppercase tracking-wide text-muted-foreground">
            Add category
          </h3>
          <form
            className="flex flex-col gap-2 sm:flex-row"
            onSubmit={handleCreateCategory}
            noValidate
          >
            <label htmlFor="new-category" className="sr-only">
              New category name
            </label>
            <input
              id="new-category"
              data-autofocus
              value={newCategory}
              onChange={(event) => setNewCategory(event.target.value)}
              placeholder="e.g. Garden"
              maxLength={50}
              className={` sm:flex-1`}
              // className={`${controlClass} sm:flex-1`}
            />
            <Button
              type="submit"
              loading={createCategory.isPending}
              disabled={!newCategory.trim()}
            >
              Add category
            </Button>
          </form>
          {errors.category ? (
            <p className={errorBanner} role="alert">
              {errors.category}
            </p>
          ) : null}
        </section>

        <section className="space-y-3">
          <h3 className="text-sm font-semibold uppercase tracking-wide text-muted-foreground">
            Add subcategory
          </h3>
          <form
            className="flex flex-col gap-2 sm:flex-row"
            onSubmit={handleCreateSubcategory}
            noValidate
          >
            <label htmlFor="subcategory-parent" className="sr-only">
              Parent category
            </label>
            <select
              id="subcategory-parent"
              value={parentId}
              onChange={(event) => setParentId(event.target.value)}
              disabled={categories.length === 0}
              className={` sm:flex-1`}
              // className={`${controlClass} sm:flex-1`}
            >
              {categories.length === 0 ? (
                <option value="">No categories yet</option>
              ) : (
                categories.map((item) => (
                  <option key={item.id} value={item.id}>
                    {item.name}
                  </option>
                ))
              )}
            </select>

            <label htmlFor="new-subcategory" className="sr-only">
              New subcategory name
            </label>
            <input
              id="new-subcategory"
              value={newSubcategory}
              onChange={(event) => setNewSubcategory(event.target.value)}
              placeholder="e.g. Tools"
              maxLength={50}
              className={` sm:flex-1`}
              // className={`${controlClass} sm:flex-1`}
            />
            <Button
              type="submit"
              loading={createSubcategory.isPending}
              disabled={!parentId || !newSubcategory.trim()}
            >
              Add subcategory
            </Button>
          </form>
          {errors.subcategory ? (
            <p className={errorBanner} role="alert">
              {errors.subcategory}
            </p>
          ) : null}
        </section>

        <section className="space-y-3">
          <h3 className="text-sm font-semibold uppercase tracking-wide text-muted-foreground">
            Existing categories
          </h3>
          {categories.length === 0 ? (
            <p className="text-sm text-muted-foreground">No categories yet.</p>
          ) : (
            <ul className="divide-y divide-border overflow-hidden rounded-xl border border-border">
              {categories.map((category) => (
                <li key={category.id} className="space-y-2 bg-surface p-3">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <strong className="text-sm font-semibold text-foreground">
                      {category.name}
                    </strong>
                    <span className="text-xs text-muted-foreground">
                      {category.subcategories.length} subcategories
                    </span>
                  </div>
                  <div className="flex flex-wrap gap-1.5">
                    {category.subcategories.map((subcategory) => (
                      <span
                        className="rounded-full border border-border bg-surface-muted px-2 py-0.5 text-xs text-muted-foreground"
                        key={subcategory.id}
                      >
                        {subcategory.name}
                      </span>
                    ))}
                  </div>
                </li>
              ))}
            </ul>
          )}
        </section>

        {notice ? (
          <p
            className="rounded-lg border border-emerald-200 bg-emerald-50 px-3 py-2 text-sm text-emerald-700"
            role="status"
          >
            {notice}
          </p>
        ) : null}
      </div>
    </Modal>
  );
}
