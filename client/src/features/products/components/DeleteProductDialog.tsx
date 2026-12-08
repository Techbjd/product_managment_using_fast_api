import { useEffect, useState } from 'react';
import { errorMessage } from '../../../shared/api/errors';
import { Button } from '../../../shared/ui/Button';
import { Modal } from '../../../shared/ui/Modal';
import { useDeleteProduct } from '../hooks/useProducts';
import type { Product } from '../types';

interface DeleteProductDialogProps {
  open: boolean;
  product: Product | null;
  onClose: () => void;
}

export function DeleteProductDialog({
  open,
  product,
  onClose,
}: DeleteProductDialogProps) {
  const removeProduct = useDeleteProduct();
  const [error, setError] = useState('');

  useEffect(() => {
    if (open) setError('');
  }, [open]);

  async function handleDelete() {
    if (!product) return;
    setError('');
    try {
      await removeProduct.mutateAsync(product.id);
      onClose();
    } catch (caught) {
      setError(errorMessage(caught));
    }
  }

  return (
    <Modal
      open={open}
      title="Delete product"
      onClose={onClose}
      footer={
        <>
          <Button
            variant="secondary"
            onClick={onClose}
            disabled={removeProduct.isPending}
            data-autofocus
          >
            Cancel
          </Button>
          <Button
            variant="danger"
            onClick={handleDelete}
            loading={removeProduct.isPending}
          >
            Delete product
          </Button>
        </>
      }
    >
      <p className="text-sm text-muted-foreground">
        Delete{' '}
        <strong className="font-semibold text-foreground">
          {product?.name ?? 'this product'}
        </strong>
        ? This action cannot be undone.
      </p>
      {error ? (
        <p
          className="mt-3 rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700"
          role="alert"
        >
          {error}
        </p>
      ) : null}
    </Modal>
  );
}
