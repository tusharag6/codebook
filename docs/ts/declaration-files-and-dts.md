---
sidebar_position: 11
---

# Declaration files and .d.ts

Declaration files allow TypeScript to understand the shape of existing JavaScript code without adding runtime overhead. They contain only type definitions and produce no executable JavaScript output.

---

## 1. What is a .d.ts file?

Standard `.ts` files contain both executable code and type annotations. When you compile them, the compiler strips the types and emits `.js` code.

A declaration file (`.d.ts`) contains exclusively types: interfaces, type aliases, and ambient signatures. It acts as an external type contract. When other TypeScript files import code described by a `.d.ts` file, the compiler reads the types from the `.d.ts` file while the JavaScript engine runs the underlying `.js` implementation.

```
+-------------------------------------------------------------------------+
| Source File (calculator.js)       Declaration File (calculator.d.ts)   |
|                                                                         |
| export function add(a, b) {       export function add(                  |
|   return a + b;                     a: number,                          |
| }                                   b: number                           |
|                                   ): number;                            |
+-------------------------------------------------------------------------+
```

Declaration files never contain:
- Function bodies or implementations
- Variable initializations or default parameter values
- Executable statements or logic

---

## 2. Generating declaration files

If you author a library or a shared package in TypeScript, consumers need your type signatures. You can instruct the compiler to generate `.d.ts` files automatically using `tsconfig.json`.

```json title="tsconfig.json"
{
  "compilerOptions": {
    "target": "ES2022",
    "module": "NodeNext",
    "moduleResolution": "NodeNext",
    "declaration": true,
    "declarationMap": true,
    "outDir": "./dist",
    "emitDeclarationOnly": false
  },
  "include": ["src"]
}
```

Key compiler options:
- **`declaration: true`**: Tells `tsc` to produce a `.d.ts` file for every `.ts` and `.js` file compiled.
- **`declarationMap: true`**: Generates `.d.ts.map` source maps. When consumers right-click and jump to definition in their IDE, the editor navigates directly to the original TypeScript source code instead of the generated `.d.ts` file.
- **`emitDeclarationOnly: true`**: Emits only `.d.ts` files and skips producing `.js` files. Use this setting when another tool such as Vite, esbuild, or SWC handles the JavaScript bundling.

---

## 3. Ambient declarations with declare

The `declare` keyword informs the TypeScript compiler that a variable, function, or class exists in the global runtime environment, even if no import statement exists in the current file.

Ambient declarations tell the compiler: "Trust that this identifier will exist at runtime."

### Declaring global variables

If a web page loads an external analytics script through an HTML `<script>` tag, the variable `analytics` exists on the window, but TypeScript throws an error if you access it directly:

```typescript
// Error: Cannot find name 'analytics'.
analytics.track("page_view");
```

Use `declare` to describe the shape:

```typescript
declare const analytics: {
  track(eventName: string, properties?: Record<string, unknown>): void;
  identify(userId: string): void;
};

// Valid: The compiler knows the methods and argument requirements
analytics.track("order_completed", { orderId: "ord_102" });
```

### Declaring ambient functions and classes

```typescript
declare function getAuthToken(): string;

declare class PaymentGateway {
  constructor(apiKey: string);
  processPayment(amount: number): Promise<boolean>;
}

const gateway = new PaymentGateway("pk_live_9921");
```

> [!WARNING]
> The `declare` keyword produces zero JavaScript code during compilation. If the declared variable or function is missing in the actual runtime environment, your application will crash with a runtime `ReferenceError`.

---

## 4. DefinitelyTyped and @types packages

Many popular npm packages are written in plain JavaScript without bundled type definitions. The TypeScript community maintains type definitions for these packages inside a repository named DefinitelyTyped.

These definitions are published under the `@types` scope on npm:

```bash
# Production dependencies (JavaScript code)
npm install lodash express

# Development dependencies (Type declarations only)
npm install -D @types/lodash @types/express @types/node
```

Packages that include built-in TypeScript declarations (such as `axios`, `zod`, and `prisma`) do not require separate `@types/*` installations. Check `package.json` of the library: if it contains a `types` or `typings` field, the library ships its own `.d.ts` files.

### How TypeScript resolves @types

When you `import` a package, the compiler finds its types in `node_modules/@types` automatically. **Global** types (like `process` from Node or `describe` from Jest), and the declarations for Node's built-in modules such as `node:fs`, are different: since **TypeScript 6** nothing is included globally unless you list it in `types`. (Older versions included every package in `node_modules/@types` by default.) You control this in `tsconfig.json`:

```json title="tsconfig.json"
{
  "compilerOptions": {
    // Global types are included only from the listed packages
    "types": ["node", "jest"],
    // Override the directories checked for type definitions
    "typeRoots": ["./node_modules/@types", "./custom-types"]
  }
}
```

---

## 5. Writing custom module declarations

When you import an older npm package that has neither built-in types nor an `@types` package, TypeScript rejects the import:

```typescript
// Error: Could not find a declaration file for module 'legacy-data-parser'.
import { parseData } from "legacy-data-parser";
```

You can fix this by creating a custom declaration file (for example, `src/types/declarations.d.ts`).

### Typing an untyped npm package

```typescript title="src/types/declarations.d.ts"
declare module "legacy-data-parser" {
  export interface ParseOptions {
    strict?: boolean;
    delimiter?: string;
  }

  export function parseData(rawInput: string, options?: ParseOptions): Record<string, unknown>[];
}
```

Once this declaration file is included in your project, the import becomes fully typed with autocomplete.

### Typing non-code assets

Bundlers like Vite and Webpack let you import image files, CSS files, or fonts directly into TypeScript source files. TypeScript does not recognize these non-JavaScript extensions by default.

Create asset declarations so the compiler allows these imports:

```typescript title="src/types/assets.d.ts"
// CSS and SCSS modules
declare module "*.module.css" {
  const classes: { readonly [key: string]: string };
  export default classes;
}

// Image assets
declare module "*.svg" {
  const content: string;
  export default content;
}

declare module "*.png" {
  const content: string;
  export default content;
}
```

With these definitions in place, imports compile without errors:

```typescript
import styles from "./Button.module.css";
import logoUrl from "./assets/logo.svg";

function renderLogo() {
  return `<img src="${logoUrl}" class="${styles.headerLogo}" />`;
}
```

---

## 6. Type augmentation and global extension

Declaration merging allows you to add new properties to existing types without rewriting the original source code.

### Extending the global Window interface

To add custom properties to the browser `window` object:

```typescript title="src/types/window.d.ts"
export {};

declare global {
  interface Window {
    __APP_CONFIG__: {
      apiUrl: string;
      environment: "development" | "staging" | "production";
    };
  }
}
```

The empty `export {}` at the top ensures TypeScript treats this file as an external module, which is required for `declare global` to work properly.

You can now read the global value safely:

```typescript
const apiEndpoint = window.__APP_CONFIG__.apiUrl;
```

### Augmenting external library modules

You can extend interfaces defined by third-party libraries. In Express applications, authentication middleware frequently attaches the authenticated user to the incoming request:

```typescript title="src/types/express.d.ts"
import { UserRole } from "../models/user";

declare module "express-serve-static-core" {
  interface Request {
    user?: {
      id: string;
      email: string;
      role: UserRole;
    };
  }
}
```

After adding this module augmentation, `req.user` is recognized across all route handlers and middleware functions without requiring manual type casting.

---

## 7. The skipLibCheck compiler option

In `tsconfig.json`, the `skipLibCheck` option tells TypeScript whether to check the contents of all `.d.ts` files:

```json title="tsconfig.json"
{
  "compilerOptions": {
    "skipLibCheck": true
  }
}
```

When set to `true`:
- The compiler checks types in your project files (`.ts`, `.tsx`).
- The compiler skips type validation inside `.d.ts` files in `node_modules`.

Enabling `skipLibCheck: true` is standard practice. Without it, two different dependencies in `node_modules` that declare conflicting versions of the same global type (such as duplicate definitions from different versions of `@types/node`) will cause the build to fail, even if your own code is completely valid.
