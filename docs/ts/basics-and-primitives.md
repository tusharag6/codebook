---
sidebar_position: 2
---

# Basics & primitive types

TypeScript provides a static type system that layered over JavaScript's runtime types. It verifies values before execution while allowing varying degrees of explicitness.

---

## 1. Type inference vs type annotation

### Type inference

TypeScript automatically infers the data type of a variable based on the value assigned during initialization.

```typescript
let drink = "chai"; // Inferred as string
let cups = 5;       // Inferred as number
let isHot = true;   // Inferred as boolean

// The compiler prevents assigning different types later
cups = "six"; 
// Error: Type 'string' is not assignable to type 'number'.
```

TypeScript also infers function return types by analyzing return statements:

```typescript
function calculateTotal(price: number, quantity: number) {
  return price * quantity; // Inferred return type: number
}
```

### Type annotation

A type annotation uses a colon (`:`) followed by the type name to declare what a variable or parameter holds.

```typescript
let chaiFlavor: string = "Masala Chai";
let batchId: number = 1042;
let inStock: boolean = true;

chaiFlavor = "Ginger Tea"; // Valid
chaiFlavor = 42;           // Error: Type 'number' is not assignable to type 'string'.
```

### When to annotate and when to infer

- **Rely on inference**: For local variables initialized immediately with a literal value (`const count = 10;`). Explicit annotations here add noise without safety benefits.
- **Always annotate**:
  - Function parameters (TypeScript cannot guess what callers will pass).
  - Uninitialized variables (`let currentOrder: string;`).
  - Variables holding complex unions (`let status: "idle" | "loading" = "idle";`).
  - Public API return types (prevents unintentional signature changes).

---

## 2. Primitive types

TypeScript mirrors JavaScript's primitive types directly:

### i. String
Represents textual data wrapped in single quotes, double quotes, or backticks:

```typescript
let customer: string = "Tushar";
let message: string = `Hello, ${customer}!`;
```

### ii. Number
Represents all numeric values, including integers, floating-point numbers, and hex or binary literals:

```typescript
let price: number = 25;
let taxRate: number = 0.18;
let hexCode: number = 0xff;
```

### iii. Boolean
Represents true or false values:

```typescript
let isDelivered: boolean = false;
```

### iv. BigInt
Represents arbitrary-precision integers beyond JavaScript's safe integer limit of `2^53 - 1`. Suffix the number with `n`:

```typescript
const hugeInventoryCount: bigint = 9007199254740995n;
```

### v. Symbol
Creates unique and immutable identifiers, often used as object keys:

```typescript
const secretKey: symbol = Symbol("apiKey");
```

### vi. Null and Undefined
- `undefined` means a variable has been declared but not assigned a value.
- `null` represents the intentional absence of any object value.

```typescript
let customerNotes: string | null = null;
let pendingCoupon: string | undefined = undefined;
```

With `"strictNullChecks": true`, `null` and `undefined` are distinct types. You cannot assign `null` to a `string` variable without a union type:

```typescript
let recipient: string = "Alex";
recipient = null; // Error: Type 'null' is not assignable to type 'string'.
```

---

## 3. Union types

A union type (`A | B`) allows a value to match one of several types. Use the pipe operator (`|`) to join types:

```typescript
let subscriptionCount: number | string = "1M";
subscriptionCount = 1000000; // Also valid
```

When working with a union, TypeScript only permits accessing properties and methods shared by all types in the union until you narrow it:

```typescript
function printId(id: number | string) {
  // id.toUpperCase(); // Error: Property 'toUpperCase' does not exist on type 'number'.
  console.log(`ID is: ${id}`); // toString() is common to both, so this works.
}
```

---

## 4. Literal types

Literal types restrict a variable to an exact, specific value rather than any value of that primitive type.

### String literal unions

Instead of allowing any string, define exact valid choices:

```typescript
type OrderStatus = "pending" | "preparing" | "served" | "cancelled";

let currentStatus: OrderStatus = "pending";

currentStatus = "preparing"; // Valid
currentStatus = "shipped";   // Error: Type '"shipped"' is not assignable to type 'OrderStatus'.
```

### Numeric and boolean literals

```typescript
type DiceRoll = 1 | 2 | 3 | 4 | 5 | 6;
type BinaryFlag = 0 | 1;

let roll: DiceRoll = 4;
let flag: BinaryFlag = 1;
```

---

## 5. Top and bottom types

TypeScript has two top types (`any` and `unknown`) and one bottom type (`never`).

```
+-------------------------------------------------------+
|                       Top Types                       |
|               any          unknown                    |
+-------------------------------------------------------+
                           |
                           v
+-------------------------------------------------------+
|                    Standard Types                     |
|  string   number   boolean   object   Array<T>  ...   |
+-------------------------------------------------------+
                           |
                           v
+-------------------------------------------------------+
|                      Bottom Type                      |
|                         never                         |
+-------------------------------------------------------+
```

### `any`: The escape hatch

The `any` type disables the type checker completely for that variable. You can access arbitrary properties, call it as a function, or assign it to any other typed variable.

```typescript
let orders: string[] = ["12", "20", "28", "42"];
let currentOrder; // Implicitly typed as 'any' because it has no initializer

for (const order of orders) {
  if (order === "28") {
    currentOrder = order;
    break;
  }
}

// TypeScript follows the assignments to a `let` like this one,
// so after the loop it knows: string | undefined
currentOrder = 28; // Allowed, and now it is a number
// currentOrder.nonExistentMethod(); // Error: Property does not exist on type 'number'
```

An **explicit** `any` is where the checking really stops:

```typescript
let anything: any = 28;
anything.nonExistentMethod(); // Compiles fine, crashes at runtime
```

#### Why avoid `any`?
`any` causes type contagion. If a function returns `any`, every variable receiving its result loses type safety. Avoid `any` except during gradual migrations from legacy JavaScript.

### `unknown`: The type-safe counterpart

`unknown` accepts any value, just like `any`. Unlike `any`, TypeScript prohibits reading properties, calling methods, or assigning an `unknown` variable to another type without first narrowing it.

```typescript
let rawInput: unknown = "  masala chai  ";

// rawInput.trim(); 
// Error: 'rawInput' is of type 'unknown'.

// Narrowing allows safe usage
if (typeof rawInput === "string") {
  console.log(rawInput.trim()); // Valid: TypeScript knows rawInput is a string here
}
```

### Comparison: `any` vs `unknown`

| Behavior | `any` | `unknown` |
| :--- | :--- | :--- |
| Can assign any value to it? | Yes | Yes |
| Can assign it to a typed variable (`let s: string = x`)? | Yes (unsafe) | No (must narrow first) |
| Can call methods on it (`x.run()`)? | Yes (unsafe) | No (compiler error) |
| Requires type narrowing before use? | No | Yes |

### `void`: Lack of return value

`void` designates that a function does not return a usable value:

```typescript
function logChaiOrder(orderId: string): void {
  console.log(`Processing order #${orderId}`);
  // No return statement, or returns undefined
}
```

### `never`: The bottom type

`never` represents values that can never occur. It surfaces in two main places:

1. **Functions that never return**: A function that either throws an error or loops infinitely has a return type of `never`:
   ```typescript
   function fail(message: string): never {
     throw new Error(message);
   }
   ```

2. **Exhausted unions**: If type narrowing eliminates every possible candidate of a union, the variable type becomes `never`:
   ```typescript
   type Role = "admin" | "user";

   function redirectBasedOnRole(role: Role): void {
     if (role === "admin") {
       console.log("Redirect to admin dashboard");
       return;
     }

     if (role === "user") {
       console.log("Redirect to user feed");
       return;
     }

     // At this point, role cannot be "admin" or "user".
     // Its type is narrowed to 'never'.
     const unreachable: never = role;
   }
   ```
