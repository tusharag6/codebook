---
sidebar_position: 2
---
# Next.js: Data, Actions & Deploying

## Loading data

Await it directly in a Server Component.

```tsx
// app/menu/page.tsx
import { Suspense } from "react";

async function TeaList() {
  const response = await fetch("https://api.example.com/teas");
  if (!response.ok) throw new Error("Could not load teas");
  const teas: { id: string; name: string }[] = await response.json();

  return (
    <ul>
      {teas.map((tea) => (
        <li key={tea.id}>{tea.name}</li>
      ))}
    </ul>
  );
}

export default function MenuPage() {
  return (
    <Suspense fallback={<p>Loading menu...</p>}>
      <TeaList />
    </Suspense>
  );
}
```

`fetch` is **not cached by default**. Without `cacheComponents`, a page that reads nothing from the request can still be pre-rendered, so the fetch runs once at `next build`.

## Caching

With `cacheComponents: true` and `partialPrefetching: true` in `next.config.ts`, you opt in with the `"use cache"` directive.

```ts
// lib/teas.ts
import { cacheLife, cacheTag } from "next/cache";
import { db } from "@/lib/db";

export async function getTeas() {
  "use cache";
  cacheLife("hours");
  cacheTag("teas");
  return db.tea.findMany();
}
```

Have `TeaList` above call `getTeas()` instead of `fetch`, so the list is refreshed when the tag is. After changing data, call `updateTag("teas")` in a Server Action (the user sees their change at once), or `revalidateTag("teas", "max")` to refresh in the background.

## Server Actions

A function marked `"use server"` runs on the server and can be used as a form `action`.

```tsx
// app/menu/actions.ts
"use server";

import { updateTag } from "next/cache";
import { auth } from "@/lib/auth";
import { db } from "@/lib/db";

export async function addTea(formData: FormData) {
  const session = await auth();
  if (!session?.user.isAdmin) throw new Error("Not allowed");

  const name = formData.get("name");
  if (typeof name !== "string" || !name.trim()) return;

  await db.tea.create({ data: { name: name.trim() } });
  updateTag("teas");
}
```

```tsx
<form action={addTea}>
  <input name="name" aria-label="Tea name" required />
  <button>Add</button>
</form>
```

> [!CAUTION]
> A Server Action is a public POST endpoint. **Check login, permission and input inside every one.**

(`auth` and `db` stand for your own login and database code.)

## Route Handlers

For an API used by other clients:

```ts
// app/api/teas/route.ts
export async function GET() {
  return Response.json([{ id: "1", name: "Masala" }]);
}
```

## Proxy

`proxy.ts` in the project root (or `src/proxy.ts` if you use `src/`) runs before a request reaches a route. It was called **middleware** before Next.js 16. Use it for redirects and quick checks, and still check permissions where the data is read.

## Deploying

| Option | Note |
| :--- | :--- |
| `next build` + `next start` | A Node.js server, all features |
| Docker | The same server in a container |
| `output: "export"` | Plain static files: no Server Actions or request-time rendering |

This site is a static export.
