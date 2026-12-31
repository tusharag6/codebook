---
sidebar_position: 4
---

# Type assertions & operators

TypeScript gives developers tools to guide the compiler when static inference cannot determine an exact type, as well as operators to inspect and query types.

---

## 1. Type assertions (`as Type`)

A type assertion tells the compiler: "Treat this value as this specific type." It overrides TypeScript's inferred type.

```typescript
type Book = {
  name: string;
  pages: number;
};

const rawJson = '{"name": "Mistborn", "pages": 541}';
const book = JSON.parse(rawJson) as Book;

console.log(book.name); // Mistborn
```

### Important rules of type assertions

1. **Zero runtime effect**: A type assertion is completely erased during compilation. It does not perform validation, coercion, or data parsing. If `rawJson` contains `{ "invalid": true }`, `book.name` is `undefined` at runtime without any warning.
2. **Subtype compatibility requirement**: TypeScript permits assertions only when converting to a more specific or less specific version of a type. It prevents impossible conversions:
   ```typescript
   const count = 42;
   const str = count as string;
   // Error: Conversion of type 'number' to type 'string' may be a mistake
   // because neither type sufficiently overlaps with the other.
   ```

### DOM element assertions

A common use case is interacting with the browser DOM. Methods like `document.getElementById` return `HTMLElement | null`. When you know the exact HTML tag:

```typescript
const usernameInput = document.getElementById("username") as HTMLInputElement;

// Now you can access input-specific properties
console.log(usernameInput.value);
```

### Double assertions (`as unknown as Target`)

If you must convert between two completely incompatible types, cast through `unknown`:

```typescript
const rawNumber = 42;
const forcedString = rawNumber as unknown as string;
```

> [!CAUTION] Avoid double assertions in application logic
> Double assertions bypass compiler verification. They are a common source of runtime `TypeError` crashes. Use type guards or validation libraries (like Zod) instead.

---

## 2. Non-null assertion operator (`!`)

Suffixing an expression with an exclamation mark (`!`) asserts that the value is neither `null` nor `undefined`.

```typescript
function findElement(id: string): HTMLElement | null {
  return document.getElementById(id);
}

// Without !, el is HTMLElement | null
const el = findElement("app")!; // Narrowed to HTMLElement

el.addEventListener("click", () => console.log("clicked"));
```

If the element does not exist at runtime, `el.addEventListener` throws `Cannot read properties of null`. Prefer optional chaining (`el?.addEventListener`) or conditional checks whenever possible.

---

## 3. `const` assertions (`as const`)

Appending `as const` instructs TypeScript to:
1. Prevent literal widening: primitives are typed as exact literals rather than broad types like `string` or `number`.
2. Mark all object properties as `readonly`.
3. Mark arrays as `readonly` tuples.

```typescript
// Without 'as const'
const defaultChai = {
  flavor: "masala",  // type: string
  cups: 2            // type: number
};
defaultChai.flavor = "ginger"; // Allowed

// With 'as const'
const immutableChai = {
  flavor: "masala",  // type: "masala"
  cups: 2            // type: 2
} as const;

// immutableChai.flavor = "ginger";
// Error: Cannot assign to 'flavor' because it is a read-only property.
```

---

## 4. Query operators: `typeof`, `keyof`, and indexed access

### The `typeof` type operator

In TypeScript type space, `typeof` extracts the type of a variable or value:

```typescript
const chaiConfig = {
  temperatureCelsius: 95,
  steepTimeSeconds: 180,
  sweetener: "honey"
};

// Derive a type directly from an existing runtime object
type ChaiConfig = typeof chaiConfig;

/*
Equivalent to:
type ChaiConfig = {
  temperatureCelsius: number;
  steepTimeSeconds: number;
  sweetener: string;
}
*/
```

### The `keyof` operator

`keyof` produces a string or numeric literal union of all public keys on an object type:

```typescript
type Chai = {
  name: string;
  price: number;
  isHot: boolean;
};

type ChaiProperty = keyof Chai; // "name" | "price" | "isHot"

function getChaiInfo(chai: Chai, property: ChaiProperty) {
  return chai[property];
}
```

### Indexed access types (`Type[Key]`)

You can look up the type of a specific property on another type using indexing syntax:

```typescript
type ChaiPrice = Chai["price"]; // type: number
type ChaiKeys = Chai["name" | "isHot"]; // type: string | boolean
```

---

## 5. The `satisfies` operator

Introduced in TypeScript 4.9, `satisfies` checks that an expression matches a type contract without widening the resulting type.

### The problem with type annotations

Annotating a variable with `: Type` widens literal values:

```typescript
type RGB = [red: number, green: number, blue: number];
type Color = string | RGB;

const palette: Record<string, Color> = {
  primary: "red",
  secondary: [0, 255, 0]
};

// Because palette values are typed as 'Color' (string | RGB),
// string methods are not immediately accessible:
// palette.primary.toUpperCase(); 
// Error: Property 'toUpperCase' does not exist on type 'Color'.
```

### The solution with `satisfies`

The `satisfies` operator validates that `palette` conforms to `Record<string, Color>`, but preserves the exact inferred shape of each property:

```typescript
type RGB = [red: number, green: number, blue: number];
type Color = string | RGB;

const palette = {
  primary: "red",
  secondary: [0, 255, 0]
} satisfies Record<string, Color>;

// Works: palette.primary is known to be a string (not string | RGB)
// Add `as const` before `satisfies` if you want the literal "red"
console.log(palette.primary.toUpperCase()); // "RED"

// Works: palette.secondary is known to be [number, number, number]
palette.secondary.map((c) => console.log(c));
```
