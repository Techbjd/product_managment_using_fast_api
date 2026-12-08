import { Button } from './Button';

interface PaginationProps {
  page: number;
  pageSize: number;
  itemCount: number;
  hasNext: boolean;
  disabled?: boolean;
  onPrev: () => void;
  onNext: () => void;
}

export function Pagination({
  page,
  pageSize,
  itemCount,
  hasNext,
  disabled,
  onPrev,
  onNext,
}: PaginationProps) {
  const start = itemCount === 0 ? 0 : page * pageSize + 1;
  const end = page * pageSize + itemCount;

  return (
    <nav
      className="flex flex-col items-center justify-between gap-3 border-t border-border pt-4 sm:flex-row"
      aria-label="Product pagination"
    >
      <p className="text-sm text-muted-foreground">
        {itemCount === 0
          ? 'No products on this page'
          : `Showing ${start}–${end}`}
      </p>
      <div className="flex items-center gap-2">
        <Button
          variant="secondary"
          onClick={onPrev}
          disabled={disabled || page === 0}
        >
          Previous
        </Button>
        <span className="min-w-16 text-center text-sm font-medium text-foreground">
          Page {page + 1}
        </span>
        <Button
          variant="secondary"
          onClick={onNext}
          disabled={disabled || !hasNext}
        >
          Next
        </Button>
      </div>
    </nav>
  );
}
