---
sidebar_position: 6
---

# Functions & signatures

Functions are the primary building blocks of execution in JavaScript and TypeScript. TypeScript allows you to define contracts for function parameters, return values, call signatures, and overloaded invocations.

---

## 1. Parameter and return type annotations

Always annotate function parameter types. TypeScript infers the return type automatically, but explicitly annotating return types prevents accidental changes:

```typescript
function makeChai(type: string, cups: number): string {
  return `Brewing ${cups} cups of ${type} chai.`;
}

const summary = makeChai("Masala", 3);
```

For arrow functions:

```typescript
const getChaiPrice = (type: string): number => {
  if (type === "Special") return 40;
  return 20;
};
```

---

## 2. Optional and default parameters

### Optional parameters (`?`)

Mark a parameter as optional by adding `?` after its name. An optional parameter receives `undefined` if omitted:

```typescript
function orderChai(type: string, sugarSpoons?: number): string {
  const sugarText = sugarSpoons !== undefined ? `${sugarSpoons} spoons` : "standard";
  return `Order: ${type} chai with ${sugarText} sugar`;
}

orderChai("Ginger");    // Valid
orderChai("Ginger", 2); // Valid
```

### Default parameters

Default parameters specify a fallback value when the argument is `undefined` or omitted:

```typescript
function orderChaiWithDefault(type: string = "Masala", cups: number = 1): string {
  return `Brewing ${cups} cup(s) of ${type} chai`;
}

orderChaiWithDefault();                  // "Brewing 1 cup(s) of Masala chai"
orderChaiWithDefault("Elaichi");         // "Brewing 1 cup(s) of Elaichi chai"
orderChaiWithDefault("Ginger", 3);       // "Brewing 3 cup(s) of Ginger chai"
```

> [!NOTE] Parameter ordering convention
> Always place optional and default parameters after all required parameters. Putting optional parameters first forces callers to explicitly pass `undefined` to reach required arguments.

---

## 3. Rest parameters

Rest parameters collect an arbitrary number of arguments into an array. Annotate rest parameters with an array type:

```typescript
function calculateBill(basePrice: number, ...extraCosts: number[]): number {
  return basePrice + extraCosts.reduce((sum, cost) => sum + cost, 0);
}

const total = calculateBill(25, 5, 10, 2); // 42
```

### Tuple rest parameters

You can type rest parameters with fixed-length tuples to enforce exact argument sequences:

```typescript
function logChaiRecord(...record: [name: string, price: number, inStock: boolean]): void {
  const [name, price, inStock] = record;
  console.log(`${name} costs $${price} (In stock: ${inStock})`);
}

logChaiRecord("Kashmiri Kahwa", 60, true);
// logChaiRecord("Kashmiri Kahwa", 60); // Error: Expected 3 arguments, but got 2.
```

---

## 4. Function type signatures

You can define the type of a function separately from its implementation using a function type expression:

```typescript
// Define the signature contract
type PriceCalculator = (basePrice: number, quantity: number) => number;

// Implement functions matching the contract
const calculateWholesalePrice: PriceCalculator = (base, qty) => base * qty * 0.8;
const calculateRetailPrice: PriceCalculator = (base, qty) => base * qty;
```

---

## 5. Function overloading

Function overloading allows a single function to accept multiple sets of parameter types and return different types accordingly.

An overloaded function has two or more **overload signatures**, followed by one **implementation signature**.

```typescript
// Overload signature 1: Passing a string returns a single order summary
function brew(flavor: string): string;

// Overload signature 2: Passing a string and count returns an array of cups
function brew(flavor: string, count: number): string[];

// Implementation signature (must be compatible with all overloads above)
function brew(flavor: string, count?: number): string | string[] {
  if (typeof count === "number") {
    return Array.from({ length: count }, () => `${flavor} chai`);
  }
  return `Single cup of ${flavor} chai`;
}

// Inferred return type is string
const single = brew("Masala"); 

// Inferred return type is string[]
const multiple = brew("Ginger", 3); 
```

> [!IMPORTANT] The implementation signature is invisible to callers
> Callers can only call signatures matching one of the declared overload signatures. The implementation signature itself is not directly callable from the outside.

---

## 6. Typing `this` in functions

In JavaScript, `this` is dynamically bound based on call site. TypeScript allows declaring the expected type of `this` as a fake first parameter:

```typescript
interface TeaPot {
  waterMl: number;
  boil(this: TeaPot): void;
}

const pot: TeaPot = {
  waterMl: 500,
  boil() {
    console.log(`Boiling ${this.waterMl}ml water`);
  }
};

pot.boil(); // Valid

// If torn off from its context:
const detachedBoil = pot.boil;
// detachedBoil(); 
// Error: The 'this' context of type 'void' is not assignable to method's 'this' of type 'TeaPot'.
```

The `this` parameter is stripped during compilation and produces zero code in the emitted JavaScript.
