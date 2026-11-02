---
sidebar_position: 3
---

# Type narrowing & guards

TypeScript uses **Control Flow Analysis (CFA)** to track variable types across branches, loops, and conditions. **Type narrowing** is the process where TypeScript refines a broad type (like `string | number` or `unknown`) into a more specific type within a conditional block.

---

## 1. Built-in type guards

A type guard is an expression that performs a runtime check and guarantees the type of a variable in a specific scope.

### i. The `typeof` guard

JavaScript provides the runtime `typeof` operator. TypeScript recognizes checks against primitive types: `"string"`, `"number"`, `"boolean"`, `"symbol"`, `"bigint"`, `"function"`, and `"undefined"`.

```typescript
function getChai(kind: string | number): string {
  if (typeof kind === "string") {
    // Inside this block, TypeScript knows 'kind' is definitely a string
    return `Making ${kind.toUpperCase()} chai...`;
  }

  // Outside the if-block, 'kind' is narrowed to number
  return `Chai order number: ${kind.toFixed(0)}`;
}
```

> [!WARNING] The `typeof null` trap
> In JavaScript, `typeof null === "object"`. If you have a type `string | null` and test `typeof x === "object"`, it evaluates to true for `null`. Always check for null explicitly using `x !== null` or truthiness checks.

### ii. Truthiness narrowing

Truthiness checks eliminate `null`, `undefined`, `0`, `""`, `NaN`, and `false`:

```typescript
function printIngredients(ingredients?: string[]): void {
  if (ingredients) {
    // Narrowed from 'string[] | undefined' to 'string[]'
    console.log(`Ingredients count: ${ingredients.length}`);
  } else {
    console.log("No ingredients provided.");
  }
}
```

### iii. Equality narrowing

TypeScript analyzes `===`, `!==`, `==`, and `!=` checks to narrow types:

```typescript
function compareValues(a: string | number, b: string | boolean): void {
  if (a === b) {
    // The only type both can share is 'string'
    console.log(`Both are strings: ${a.toUpperCase()}`);
  } else {
    console.log("Types or values differ.");
  }
}
```

### iv. The `instanceof` guard

Use `instanceof` to verify if an object is an instance of a specific class or constructor function:

```typescript
class KulhadChai {
  serve(): string {
    return "Serving clay pot kulhad chai";
  }
}

class CuttingChai {
  serve(): string {
    return "Serving tapri cutting chai";
  }
}

function deliverChai(chai: KulhadChai | CuttingChai): string {
  if (chai instanceof KulhadChai) {
    // Narrowed to KulhadChai
    return chai.serve();
  }

  // Narrowed to CuttingChai
  return chai.serve();
}
```

`instanceof` is also the standard mechanism for safely handling caught errors:

```typescript
try {
  // Database or network call
  throw new Error("Connection timeout");
} catch (error: unknown) {
  if (error instanceof Error) {
    console.log(`Failed: ${error.message}`);
  } else {
    console.log("Unknown error occurred:", String(error));
  }
}
```

### v. The `in` operator guard

The `in` operator checks if a specific property exists on an object or its prototype chain:

```typescript
type DineInOrder = { tableNumber: number; serve: () => void };
type DeliveryOrder = { deliveryAddress: string; dispatch: () => void };

function processOrder(order: DineInOrder | DeliveryOrder): void {
  if ("tableNumber" in order) {
    // Narrowed to DineInOrder
    console.log(`Serving table #${order.tableNumber}`);
    order.serve();
  } else {
    // Narrowed to DeliveryOrder
    console.log(`Dispatching to ${order.deliveryAddress}`);
    order.dispatch();
  }
}
```

---

## 2. User-defined type guards (type predicates)

When built-in guards are insufficient for validating complex objects, you can define custom type guard functions.

A type guard function returns a **type predicate** in the format `parameterName is TargetType`:

```typescript
type ChaiOrder = {
  type: string;
  sugar: number;
};

// Returns boolean at runtime, informs compiler of type on true
function isChaiOrder(obj: unknown): obj is ChaiOrder {
  return (
    typeof obj === "object" &&
    obj !== null &&
    "type" in obj &&
    typeof (obj as { type: unknown }).type === "string" &&
    "sugar" in obj &&
    typeof (obj as { sugar: unknown }).sugar === "number"
  );
}

function processUnknownPayload(payload: unknown): string {
  if (isChaiOrder(payload)) {
    // Inside this block, TypeScript treats payload as ChaiOrder
    return `Order confirmed: ${payload.type} with ${payload.sugar} sugar`;
  }

  return "Invalid payload structure";
}
```

### Assertion functions

Assertion functions throw an error if a condition is not met, narrowing the variable for the remainder of the containing scope without wrapping logic in an `if` block:

```typescript
function assertIsChaiOrder(obj: unknown): asserts obj is ChaiOrder {
  if (!isChaiOrder(obj)) {
    throw new Error("Payload is not a valid ChaiOrder");
  }
}

function handleInput(data: unknown) {
  assertIsChaiOrder(data);
  // From this line downward, 'data' is typed as ChaiOrder
  console.log(`Type: ${data.type}, Sugar: ${data.sugar}`);
}
```

---

## 3. Discriminated unions (tagged unions)

A discriminated union consists of multiple object types that share a single common literal property (the **discriminant** or tag).

```typescript
type MasalaChai = {
  kind: "masala";
  spiceLevel: number;
};

type ElaichiChai = {
  kind: "elaichi";
  aromaScore: number;
};

type GingerChai = {
  kind: "ginger";
  freshGingerGrams: number;
};

type Chai = MasalaChai | ElaichiChai | GingerChai;
```

When you inspect `order.kind`, TypeScript narrows the union to the exact matching variant:

```typescript
function brewChai(order: Chai): string {
  switch (order.kind) {
    case "masala":
      return `Brewing masala chai with spice level ${order.spiceLevel}`;
    case "elaichi":
      return `Brewing elaichi chai with aroma score ${order.aromaScore}`;
    case "ginger":
      return `Brewing ginger chai with ${order.freshGingerGrams}g ginger`;
  }
}
```

---

## 4. Exhaustive checking with `never`

Exhaustive checking ensures that when new variants are added to a discriminated union, every existing `switch` or `if/else` block handling that union handles the new variant.

Use the `never` type in the `default` branch:

```typescript
function orderChai(order: Chai): string {
  switch (order.kind) {
    case "masala":
      return "Masala special";
    case "elaichi":
      return "Elaichi special";
    case "ginger":
      return "Ginger special";
    default: {
      // If all cases are handled, order has type 'never'.
      // If someone adds 'SulaimaniChai' to Chai, this line fails to compile!
      const _exhaustiveCheck: never = order;
      throw new Error(`Unhandled chai variant: ${_exhaustiveCheck}`);
    }
  }
}
```

If a developer later adds `type SulaimaniChai = { kind: "sulaimani"; lemon: boolean }` to `Chai`, TypeScript flags a compile-time error:

```
Type 'SulaimaniChai' is not assignable to type 'never'.
```

This prevents missed edge cases during refactoring across large codebases.
