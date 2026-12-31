---
sidebar_position: 1
---
# Next.js: The App Router

**Next.js** is a framework on top of React. It adds routing, server rendering, data loading and a build setup. These notes are for **version 16**.

```bash
npx create-next-app@latest
```

## Routing by folders

```
app/
├── layout.tsx          # wraps every page
├── page.tsx            # /
├── loading.tsx         # shown while a page loads
├── error.tsx           # shown when rendering fails
├── not-found.tsx
└── menu/
    ├── page.tsx        # /menu
    └── [id]/page.tsx   # /menu/42
```

`error.tsx` must be a **Client Component**. It does not catch errors from the `layout.tsx` next to it; `global-error.tsx` covers the root layout.

```tsx
// app/layout.tsx
export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
```

```tsx
// app/menu/[id]/page.tsx
export default async function TeaPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params; // params is a promise
  return <h1>Tea {id}</h1>;
}
```

Move between pages with `<Link href="/menu">` from `next/link`.

## Server and Client Components

Components are **Server Components** by default.

| | Server Component | Client Component |
| :--- | :--- | :--- |
| Runs | On the server | Pre-rendered on the server, then in the browser |
| Database and secrets | Yes | **No** |
| State, effects, events | No | Yes |
| Marked with | nothing | `"use client"` at the top |

```tsx
// app/menu/like-button.tsx
"use client";

import { useState } from "react";

export function LikeButton() {
  const [liked, setLiked] = useState(false);
  return <button onClick={() => setLiked(!liked)}>{liked ? "Liked" : "Like"}</button>;
}
```

A Server Component can render a Client Component and pass it **serialisable** props. Put `"use client"` as low in the tree as you can.
