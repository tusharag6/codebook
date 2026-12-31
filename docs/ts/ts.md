# TypeScript

TypeScript is a statically typed superset of JavaScript developed by Microsoft. It adds optional static type annotations, interfaces, generics, and compiler-level verification to standard JavaScript, compiling down to plain JavaScript that runs in any browser, Node.js, Bun, or Deno runtime.

---

## Why TypeScript?

JavaScript is dynamically typed. Variable types resolve at runtime, and values can change shapes freely. While this allows rapid prototyping, it introduces common failure modes in larger systems.

### 1. Catching errors before runtime

Consider a simple greeting function in JavaScript:

```javascript
function greet(name) {
  console.log("Hello, " + name.toUpperCase());
}

greet("tushar"); // Hello, TUSHAR
greet(42);       // Uncaught TypeError: name.toUpperCase is not a function
```

In plain JavaScript, passing `42` crashes only when the code executes in production. In TypeScript:

```typescript
function greet(name: string): void {
  console.log("Hello, " + name.toUpperCase());
}

greet("tushar"); // OK
greet(42);       // Compiler Error: Argument of type 'number' is not assignable to parameter of type 'string'.
```

The TypeScript compiler (`tsc`) catches the type mismatch during build time before any code reaches servers or browsers.

### 2. Replacing loose documentation with enforced contracts

Teams often document expected object shapes using comments or JSDoc:

```javascript
/**
 * @param {Object} user
 * @param {string} user.id
 * @param {string} user.email
 */
function sendNotification(user) {
  // Nothing prevents calling sendNotification({ name: "Alex" }) without id and email.
}
```

JSDoc comments drift out of date when schemas change because nothing enforces them. TypeScript types are compiler-enforced contracts:

```typescript
interface User {
  id: string;
  email: string;
}

function sendNotification(user: User): void {
  console.log(`Sending to ${user.email} (${user.id})`);
}
```

### 3. Editor tooling and safe refactoring

Because TypeScript models the relationships between functions, variables, and objects:
- Editors provide autocomplete for object keys and function signatures.
- Renaming a property or method updates every call site across your workspace.
- Jump to definition works reliably across files and packages.

### 4. Reliable code generation with AI

Language models write more accurate code when given typed interfaces. Types serve as clear constraints, preventing hallucinations and reducing signature mismatches.

---

## How TypeScript compiles to JavaScript

TypeScript code does not execute directly in JavaScript engines like Google V8 or JavaScriptCore. The TypeScript compiler (`tsc`) transforms `.ts` files into standard `.js` files through an internal pipeline.

```
+---------------------------------------------------------------------------------+
|                                TypeScript Pipeline                              |
|                                                                                 |
|   Source Code (.ts)                                                             |
|          |                                                                      |
|          v                                                                      |
|     1. Scanner / Lexer   ===> Stream of tokens                                  |
|          |                                                                      |
|          v                                                                      |
|     2. Parser            ===> Abstract Syntax Tree (AST)                        |
|          |                                                                      |
|          v                                                                      |
|     3. Binder            ===> Symbol Table, Parent Pointers, Flow Nodes         |
|          |                                                                      |
|          v                                                                      |
|     4. Type Checker      ===> Semantic Analysis, Type Resolution & Diagnostics  |
|          |                                                                      |
|          v                                                                      |
|     5. Emitter           ===> JavaScript (.js), Type Declarations (.d.ts),      |
|                               Source Maps (.js.map)                             |
+---------------------------------------------------------------------------------+
```

### The five compilation phases

1. **Scanner (Lexer)**: Reads raw `.ts` text and converts characters into syntax tokens (keywords, identifiers, operators, literals).
2. **Parser**: Takes the token stream and builds an Abstract Syntax Tree (AST), representing the nested syntactic structure of your program.
3. **Binder**: Walks the AST to build symbols and symbol tables. It links identifiers to their declaration nodes, tracks variable scopes, and constructs control flow graphs (flow nodes).
4. **Checker**: The core of TypeScript. It uses symbol tables and the AST to verify type rules. The checker runs two passes over the code to allow using functions and types before their line of declaration. It verifies assignments, type compatibility, and narrowing.
5. **Emitter**: Strips away all type annotations, interfaces, and type aliases. It transforms newer ECMAScript syntax to match your configured `target` in `tsconfig.json` and writes `.js`, `.d.ts`, and `.js.map` files.

---

## Type erasure and modern runtimes

Once compilation finishes, types no longer exist. JavaScript engines have no concept of interfaces, generics, or type annotations.

```typescript
// Input TypeScript
interface ChaiOrder {
  type: string;
  sugar: number;
}

function serve(order: ChaiOrder): string {
  return `Serving ${order.type} with ${order.sugar} spoons of sugar`;
}
```

Compiles to:

```javascript
// Output JavaScript
function serve(order) {
  return "Serving " + order.type + " with " + order.sugar + " spoons of sugar";
}
```

### How modern runtimes handle TypeScript

Modern JavaScript runtimes like Bun, Deno, and Node.js (via `--experimental-strip-types`) execute TypeScript files directly. They do not run the full TypeScript type checker. Instead, their internal transpilers (written in Zig, Rust, or C++) strip out type syntax via regex or fast AST scanners and immediately execute the resulting JavaScript.

To catch type errors before deploying, run `tsc --noEmit` in your build or CI pipeline.

---

## Curriculum roadmap

Follow these notes sequentially to master TypeScript from core fundamentals to advanced type-level programming:

| Step | Topic | Description |
| :--- | :--- | :--- |
| 1 | [Setup & compiler configuration](setup-and-compiler.md) | Installing `tsc`, configuring `tsconfig.json`, understanding strict flags, and build scripts. |
| 2 | [Basics & primitive types](basics-and-primitives.md) | Inference vs annotations, primitives, union types, and understanding `any`, `unknown`, `never`, and `void`. |
| 3 | [Type narrowing & guards](type-narrowing-and-guards.md) | Control flow analysis, `typeof`, `instanceof`, `in`, custom type predicates, and exhaustive checks. |
| 4 | [Type assertions & operators](type-assertions-and-operators.md) | Type assertions (`as`), `const` assertions, `keyof`, `typeof`, indexed access, and the `satisfies` operator. |
| 5 | [Objects & structural typing](objects-and-structural-typing.md) | Structural typing, excess property checks, optional properties, and utility types (`Partial`, `Pick`, `Omit`, `Record`). |
| 6 | [Functions & signatures](functions.md) | Parameter typing, return annotations, optional/default parameters, rest parameters, and function overloads. |
| 7 | [Arrays, tuples & enums](arrays-tuples-and-enums.md) | Typed arrays, multidimensional arrays, mutable vs readonly tuples, numeric/string enums, and literal unions. |
| 8 | [Interfaces & type aliases](interfaces-and-type-aliases.md) | Comparing `interface` and `type`, declaration merging, class `implements`, and index signatures. |
| 9 | [Classes & object-oriented TypeScript](classes-and-oop.md) | Parameter properties, access modifiers (`public`, `protected`, `private`), `#private` fields, getters/setters, and abstract classes. |
| 10 | [Generics & advanced types](generics.md) | Generic functions, classes, interfaces, constraints with `extends`, `keyof`, and production API wrappers. |
| 11 | [Declaration files & .d.ts](declaration-files-and-dts.md) | Ambient declarations (`declare`), DefinitelyTyped (`@types`), untyped packages, assets, and type augmentation. |
| 12 | [Network requests & typed APIs](network-requests-and-apis.md) | Typing Axios and Fetch, handling HTTP errors with `axios.isAxiosError`, and generic API client wrappers. |
| 13 | [TypeScript in React](typescript-in-react.md) | Component props, `ReactNode` children, `useState`, synthetic events, forms, hooks (`useRef`, `useReducer`, `useContext`), and generic components. |
| 14 | [Utility types](utility-types.md) | `Required`, `Readonly`, `Exclude`, `Extract`, `ReturnType`, `Parameters`, and `Awaited`. |
| 15 | [Advanced type-level programming](advanced-types.md) | Mapped types, conditional types, `infer`, and template literal types. |
| 16 | [Modules & `import type`](modules-and-import-type.md) | Type-only imports, `verbatimModuleSyntax`, file extensions, and path aliases. |
