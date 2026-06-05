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
| `index.tsx` | `/` | Renders the Project MAC26i workstation. |

The workstation renders dynamic agent answers from the backend. Answer content may be short prose, long analysis, bullet lists, Markdown tables, or mixed layouts, followed by separate Sources and Trustability sections.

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
