---
sidebar_position: 16
---

# Modules & `import type`

TypeScript uses the same `import` / `export` as JavaScript (see the JavaScript notes on modules), and can also export **types**.

---

## 1. Exporting and importing types

```typescript
// types.ts
export interface Order {
  id: number;
  drink: string;
}
export type Status = "placed" | "served";
```

```typescript
// app.ts
import type { Order, Status } from "./types.js";

const order: Order = { id: 1, drink: "chai" };
const status: Status = "placed";
```

`import type` is **erased completely**: no JavaScript is left, so it can't run the module or create an import cycle at run time.

### Mixing values and types

```typescript
import { brew, type BrewOptions } from "./brew.js";
```

---

## 2. Why it matters: `verbatimModuleSyntax`

Tools that convert one file at a time (Vite, esbuild, Node's type stripping) can't know whether an imported name is a type. This option makes you say it:

```json
{
  "compilerOptions": {
    "module": "nodenext",
    "verbatimModuleSyntax": true
  }
}
```

With it, importing a type without `type` is an error.

---

## 3. File extensions

| Setup | Import written as |
| :--- | :--- |
| `module: "nodenext"`, compiled with `tsc` | `"./brew.js"` (the **output** file) |
| A bundler (`moduleResolution: "bundler"`) | `"./brew"` is allowed |
| Node running `.ts` directly | `"./brew.ts"` with `allowImportingTsExtensions` (plus `noEmit` or `rewriteRelativeImportExtensions`) |

---

## 4. Path aliases

```json
{
  "compilerOptions": {
    "paths": { "@/*": ["./src/*"] }
  }
}
```

`paths` only helps the **type checker**. Your bundler or runtime must be told the same mapping.

---

## 5. Module or script?

By default, a `.ts` file with no `import` or `export` is a **script** (in a `nodenext` package with `"type": "module"` it counts as a module): its names are global and can clash with other files. Add `export {}` to make it a module.
