# Product Management Client

Temporary-design React + TypeScript UI for the FastAPI product API.

## Run

```bash
# terminal 1 — backend
cd ..
source .venv/bin/activate
uvicorn server.main:app --reload --port 8000

# terminal 2 — frontend
cd client
npm install
npm run dev
```

Open <http://localhost:3000>.

The Vite dev server proxies `/api` to `http://localhost:8000`, so the browser
makes same-origin requests and CORS is not involved.

## Scripts

| Command | What it does |
| --- | --- |
| `npm run dev` | Start Vite on port 3000 |
| `npm run build` | Type-check and build to `dist/` |
| `npm run typecheck` | Type-check only |
| `npm run preview` | Serve the production build |

## API key note

Write endpoints accept an optional `X-API-Key`. The key is empty in local
development, so the UI does not send one. If you set `API_KEY` in the backend
`.env`, browser writes will return `401` until a proxy injects the header —
never embed the key in `VITE_*` variables because they ship in the public
bundle.
