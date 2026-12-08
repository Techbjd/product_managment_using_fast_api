import { ProductsPage } from '../pages/ProductsPage';

export function App() {
  return (
    <div className="flex min-h-dvh flex-col bg-background text-foreground">
      <header className="sticky top-0 z-10 border-b border-border bg-surface/90 backdrop-blur">
        <div className="mx-auto flex w-full max-w-6xl items-center justify-between gap-4 px-4 py-3 sm:px-6">
          <a
            className="flex items-center gap-2.5 font-semibold tracking-tight"
            href="/"
          >
            <span
              className="grid size-8 place-items-center rounded-lg bg-primary text-sm font-bold text-primary-foreground"
              aria-hidden="true"
            >
              P
            </span>
            <span>Product Manager</span>
          </a>
          <span className="rounded-full border border-border bg-surface-muted px-3 py-1 text-xs font-medium text-muted-foreground">
            Temporary UI
          </span>
        </div>
      </header>

      <main className="mx-auto w-full max-w-6xl flex-1 px-4 py-8 sm:px-6">
        <ProductsPage />
      </main>

      <footer className="border-t border-border py-4 text-center text-xs text-muted-foreground">
        FastAPI · PostgreSQL · React
      </footer>
    </div>
  );
}
