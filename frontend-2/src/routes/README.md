# Frontend Routes

TanStack Start uses file-based routing.

| File | URL | Purpose |
|---|---|---|
| `__root.tsx` | all routes | App shell and providers. |
| `index.tsx` | `/` | DRAF workstation. |

## API Client

The workstation uses `frontend/src/lib/draf-api.ts`.

Primary endpoints:

```text
POST /query/stream
POST /portfolio/preview
POST /portfolio/docx
```

The UI renders the chatbot Answer and Sources separately. The Portfolio Generator renders grouped category preview data and downloads the DOCX catalogue.

## Phase-3 UI Status

- Existing UI supports the chatbot, `draf-system.log`, portfolio preview, and DOCX generation.
- Admin review, ingestion-job history, and observability endpoints are available backend surfaces.
- Dedicated frontend panels for review queue and observability are still roadmap work.

Do not edit generated `routeTree.gen.ts` by hand.
