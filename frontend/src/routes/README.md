# Frontend Routes

TanStack Start uses file-based routing. Every `.tsx` file in this directory is a route.

Do not create:

- `src/pages/`
- `src/routes/_app/index.tsx`
- `app/layout.tsx`

Those are Next.js / Remix conventions. The only root layout is:

```text
src/routes/__root.tsx
```

## Current Project Routes

| File | URL | Purpose |
|---|---|---|
| `__root.tsx` | all routes | App shell, providers, document layout, error boundary. |
| `index.tsx` | `/` | Renders the DRAF workstation. |

## Runtime API Client

The workstation uses:

```text
frontend/src/lib/draf-api.ts
```

Primary stream endpoint:

```text
POST /query/stream
```

Portfolio endpoints:

```text
POST /portfolio/preview
POST /portfolio/docx
```

The final streamed report can contain:

- `answer`
- `sources`
- `oemCoverage`
- `retrievalDiagnostics`

The UI renders the user-facing Answer and Sources flow. Diagnostics and coverage are part of the API contract for debugging/export and future UI panels.

The Portfolio Generator uses `/portfolio/preview` to render grouped catalogue data in the right panel and `/portfolio/docx` to download the Word catalogue. OEM name and document state stay fixed while the preview and DOCX column controls scroll.

## Route Rules

| Pattern | Meaning |
|---|---|
| `index.tsx` | `/` |
| `about.tsx` | `/about` |
| `users/index.tsx` | `/users` |
| `users/$id.tsx` | `/users/:id` |
| `posts/{-$category}.tsx` | optional segment |
| `files/$.tsx` | splat route |
| `_layout.tsx` | layout route |
| `__root.tsx` | root shell |

`routeTree.gen.ts` is auto-generated. Do not edit it by hand.
