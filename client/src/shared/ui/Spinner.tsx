interface SpinnerProps {
  label?: string;
}

export function Spinner({ label = 'Loading…' }: SpinnerProps) {
  return (
    <div
      className="inline-flex items-center gap-2.5 text-sm text-muted-foreground"
      role="status"
    >
      <span
        className="size-5 animate-spin rounded-full border-2 border-border border-t-primary"
        aria-hidden="true"
      />
      <span>{label}</span>
    </div>
  );
}
