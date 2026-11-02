---
sidebar_position: 7
---

# Arrays, tuples & enums

TypeScript provides specialized collection structures to represent lists, fixed-length positional data, and enumerated sets.

---

## 1. Typed arrays

Arrays can be typed using square brackets (`T[]`) or the generic array interface (`Array<T>`).

```typescript
const chaiFlavors: string[] = ["Masala", "Adrak", "Elaichi"];
const chaiPrices: number[] = [15, 20, 25];

// Generic syntax
const ratings: Array<number> = [4.5, 4.8, 5.0];

type ChaiItem = {
  name: string;
  price: number;
};

const menu: ChaiItem[] = [
  { name: "Cutting Chai", price: 10 },
  { name: "Special Kulhad", price: 30 }
];
```

### Multidimensional arrays

Represent matrices or grids by chaining brackets:

```typescript
// A 2D grid of numbers
const seatingMatrix: number[][] = [
  [1, 2, 3],
  [4, 5, 6]
];
```

### Readonly arrays

A readonly array cannot be mutated. Methods like `.push()`, `.pop()`, `.splice()`, or index assignment are forbidden:

```typescript
const outletCities: readonly string[] = ["Delhi", "Jaipur", "Mumbai"];

// outletCities.push("Pune");
// Error: Property 'push' does not exist on type 'readonly string[]'.

// outletCities[0] = "Agra";
// Error: Index signature in type 'readonly string[]' only permits reading.
```

---

## 2. Tuples

A tuple is a fixed-length array where the type of each positional index is known.

```typescript
// A tuple of [string, number]
let chaiOrder: [string, number];

chaiOrder = ["Masala", 25]; // OK
// chaiOrder = [25, "Masala"]; // Error: Type 'number' is not assignable to type 'string'.
```

### Optional tuple elements

Suffix an element with `?` to make it optional:

```typescript
let customerProfile: [name: string, balance: number, isVip?: boolean];

customerProfile = ["Tushar", 150];        // Valid
customerProfile = ["Tushar", 150, true];  // Valid
```

### Named tuple elements

You can label tuple positions to document the meaning of each element:

```typescript
type GeoPoint = [latitude: number, longitude: number];
const shopLocation: GeoPoint = [28.6139, 77.2090];
```

### The tuple mutation gotcha

By default, TypeScript tuples inherit standard array prototype methods. This means the compiler allows calling `.push()` or `.pop()` on mutable tuples, which bypasses length guarantees:

```typescript
let pair: [string, number] = ["chai", 10];

// TypeScript compiler does not stop this mutation:
pair.push("surprise item");

console.log(pair); // ["chai", 10, "surprise item"] - length is now 3!
```

#### The fix: Readonly tuples

Always type tuples as `readonly` when their length and contents should remain fixed:

```typescript
const immutableLocation: readonly [number, number] = [28.66, 32.33];

// immutableLocation.push(10);
// Error: Property 'push' does not exist on type 'readonly [number, number]'.
```

---

## 3. Enums

Enums allow defining a set of named constants.

### Numeric enums

By default, numeric enums auto-increment from `0`:

```typescript
enum CupSize {
  SMALL,  // 0
  MEDIUM, // 1
  LARGE   // 2
}

const mySize = CupSize.LARGE; // 2
```

You can initialize values explicitly:

```typescript
enum StatusCode {
  PENDING = 100,
  SERVED,         // 101
  CANCELLED       // 102
}
```

#### Reverse mapping in numeric enums
Numeric enums generate a bidirectional lookup object at runtime:

```typescript
console.log(CupSize[0]);        // "SMALL"
console.log(CupSize["SMALL"]);  // 0
```

### String enums

String enums require every member to be initialized with a string literal. They do not generate reverse mappings:

```typescript
enum ChaiType {
  MASALA = "masala",
  GINGER = "ginger",
  CARDAMOM = "cardamom"
}

function brewChai(type: ChaiType): void {
  console.log(`Brewing ${type}`);
}

brewChai(ChaiType.GINGER); // Valid
// brewChai("ginger"); 
// Error: Argument of type '"ginger"' is not assignable to parameter of type 'ChaiType'.
```

### `const enum`

A regular enum compiles to a real JavaScript object. A `const enum` inlines literal values at call sites, leaving zero runtime object overhead:

```typescript
const enum FlavorCost {
  REGULAR = 10,
  PREMIUM = 25
}

const bill = FlavorCost.PREMIUM;
```

Compiles directly to:

```javascript
const bill = 25 /* FlavorCost.PREMIUM */;
```

> [!WARNING] Avoid `const enum` in shared libraries
> When `"isolatedModules": true` is enabled, single-file transpilers (like Babel, SWC, and esbuild) cannot resolve inlined values across file boundaries.

---

## 4. Enums vs string literal unions

In modern TypeScript, **string literal unions** are widely preferred over enums.

```typescript
// Pattern 1: String Literal Union (Recommended)
type ChaiKind = "masala" | "ginger" | "cardamom";

function order(kind: ChaiKind) {
  console.log(kind);
}

order("masala"); // Clean syntax, autocompletes, zero runtime footprint
```

### Comparison table

| Feature | String Literal Union (`'a' \| 'b'`) | Enum (`enum Foo { ... }`) |
| :--- | :--- | :--- |
| **Runtime footprint** | Zero (erased at compile time) | Generates real JavaScript object |
| **Direct string assignment** | Yes (`order("masala")`) | No (`order(ChaiType.MASALA)`) |
| **Isolated modules compatibility** | 100% compatible | Can break with `const enum` |
| **Autocomplete support** | Full IDE support | Full IDE support |
| **Bundle size impact** | Zero bytes | Adds helper objects |
