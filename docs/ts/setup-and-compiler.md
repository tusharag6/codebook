---
sidebar_position: 1
---

# Setup & compiler configuration

Setting up a TypeScript project requires installing the compiler, generating a configuration file, and establishing a compilation workflow.

---

## 1. Project initialization

Start by creating a project directory and installing TypeScript along with Node.js type definitions as development dependencies:

```bash
mkdir ts-app
cd ts-app
npm init -y
npm install -D typescript @types/node
```

### Why install `@types/node`?

TypeScript ships with built-in type declarations for standard ECMAScript features (like `Array`, `Promise`, `Map`, `Math`). It does not bundle ambient types for Node.js host APIs like `fs`, `path`, `http`, or `process` (or even `console`, when `lib` has no `"DOM"`). The `@types/node` package provides these definitions under the `node_modules/@types` namespace.

> **Important:** installing the package is not enough any more. Since **TypeScript 6**, global type packages are only included when you list them: add `"types": ["node"]` to `compilerOptions`. Without it you get `Cannot find name 'console'` or `Cannot find name 'process'`.

---

## 2. Generating `tsconfig.json`

The `tsconfig.json` file resides in your project root. It designates the folder as a TypeScript project and dictates how `tsc` checks and transpiles your code.

Generate a starter configuration with comments:

```bash
npx tsc --init
```

A clean, production-ready `tsconfig.json` for Node.js with modern ECMAScript modules looks like this:

```json
{
  "compilerOptions": {
    /* Language and Environment */
    "target": "ES2022",
    "lib": ["ES2022"],
    "types": ["node"],

    /* Modules */
    "module": "NodeNext",
    "moduleResolution": "NodeNext",

    /* Emit */
    "rootDir": "./src",
    "outDir": "./dist",
    "sourceMap": true,
    "declaration": true,
    "declarationMap": true,

    /* Type Checking */
    "strict": true,
    "noImplicitAny": true,
    "strictNullChecks": true,
    "noUncheckedIndexedAccess": true,
    "noImplicitReturns": true,
    "noFallthroughCasesInSwitch": true,

    /* Interop Constraints */
    "esModuleInterop": true,
    "isolatedModules": true,
    "skipLibCheck": true,
    "forceConsistentCasingInFileNames": true
  },
  "include": ["src/**/*"],
  "exclude": ["node_modules", "dist"]
}
```

---

## 3. Essential compiler options explained

### Language and module settings

- **`target`**: Specifies the ECMAScript version for emitted JavaScript. Setting `"target": "ES2022"` outputs modern features like class fields, top-level await, and optional chaining directly. If targeting older runtimes, setting `"target": "ES6"` causes the emitter to transpile newer syntax down to ES6 equivalents.
- **`lib`**: Declares which ambient library definitions TypeScript includes during type checking. If building for the browser, add `"DOM"` and `"DOM.Iterable"`. For pure Node.js services, set `"lib": ["ES2022"]`.
- **`types`**: Which `@types/*` packages add globals to your project. For Node.js, `["node"]`.
- **`module`**: Sets the module system for emitted files. Using `"module": "NodeNext"` aligns TypeScript with modern Node.js ECMAScript Modules (`import`/`export`) and CommonJS interoperability.
- **`moduleResolution`**: Dictates how the compiler resolves imports. `"NodeNext"` mirrors Node's modern resolution algorithm, requiring explicit `.js` extensions on local relative imports (`import { chai } from "./tea.js";`). For frontend projects bundled with Vite or Webpack, use `"moduleResolution": "Bundler"`.

### Project layout settings

- **`rootDir`**: Specifies the root folder of your input TypeScript source files, usually `./src`.
- **`outDir`**: Designates where `tsc` writes emitted JavaScript and declaration files, typically `./dist` or `./build`.
- **`include`**: An array of glob patterns matching files to compile.
- **`exclude`**: An array of glob patterns to ignore. By default, `node_modules` is excluded.

### Strictness and safety flags

- **`strict: true`**: Enables a broad suite of strict type-checking behaviors. Always keep this enabled in modern projects.
- **`noImplicitAny: true`**: Flags an error whenever TypeScript cannot infer a variable or parameter type and falls back to `any`.
- **`strictNullChecks: true`**: When false, `null` and `undefined` are legal values for any type (`string`, `number`, `boolean`). When true, `null` and `undefined` have their own distinct types and cannot be assigned to variables unless explicitly permitted via unions (`string | null`).
- **`noUncheckedIndexedAccess: true`**: Accessing an index on an array or a key on a dictionary object returns `T | undefined` rather than assuming the element always exists:
  ```typescript
  const teaList: string[] = ["masala", "ginger"];
  const item = teaList[5]; // string | undefined (forces a check before using item)
  ```
- **`noImplicitReturns: true`**: Flags a function where some code paths return a value and others fall off the end.
- **`isolatedModules: true`**: Warns when you write TypeScript syntax that single-file transpilers like Babel, swc, or esbuild cannot safely transform without full cross-file type information (for example, re-exporting types with `export { MyType }` instead of `export type { MyType }`).
- **`skipLibCheck: true`**: Skips type checking of declaration files (`.d.ts`) inside `node_modules`. This speeds up compilation times without sacrificing safety in your own code.

---

## 4. Compilation and execution workflows

### Step 1: Create a source file

Create `src/index.ts`:

```typescript
interface Drink {
  name: string;
  price: number;
}

const serve = (drink: Drink): string => {
  return `Serving ${drink.name} for $${drink.price}.`;
};

const myOrder: Drink = { name: "Masala Chai", price: 2.5 };
console.log(serve(myOrder));
```

### Step 2: Compile with `tsc`

Run the compiler against your project:

```bash
npx tsc
```

This reads `tsconfig.json`, checks types across `src/`, and outputs `dist/index.js` and `dist/index.d.ts`.

### Step 3: Run the emitted JavaScript

Execute the generated JavaScript using Node:

```bash
node dist/index.js
```

### Watch mode for active development

To keep `tsc` running in the background and recompiling whenever you save a file:

```bash
npx tsc --watch
```

### Fast local execution with `tsx`

During local development, compiling every change to disk can slow your iteration cycle. Tools like `tsx` transpile TypeScript in memory on the fly:

```bash
npm install -D tsx
npx tsx src/index.ts
```

For live reloading during development:

```bash
npx tsx watch src/index.ts
```

---

## 5. Adding npm build scripts

Update `package.json` with scripts for development, type checking, and production builds:

```json
{
  "name": "ts-app",
  "type": "module",
  "scripts": {
    "build": "tsc",
    "typecheck": "tsc --noEmit",
    "dev": "tsx watch src/index.ts",
    "start": "node dist/index.js"
  }
}
```

- `npm run build`: Type-checks and emits JavaScript to `dist/`.
- `npm run typecheck`: Runs the checker without writing any files to disk. Use this in GitHub Actions or pre-commit hooks to verify code integrity.
- `npm run dev`: Runs code directly with zero build artifacts on disk.
- `npm start`: Runs the compiled production build using standard Node.js.
