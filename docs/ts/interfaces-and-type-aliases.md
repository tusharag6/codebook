---
sidebar_position: 8
---

# Interfaces & type aliases

TypeScript provides two primary ways to model the shape of objects and custom types: **type aliases** (`type`) and **interfaces** (`interface`). Understanding their differences is essential for designing clean APIs.

---

## 1. Type aliases (`type`)

A type alias creates a new name for any valid TypeScript type. It can represent primitives, unions, tuples, functions, or objects:

```typescript
// Primitives & Unions
type ID = string | number;
type Status = "idle" | "loading" | "success" | "error";

// Tuples
type Coordinate = [latitude: number, longitude: number];

// Function signatures
type ChaiBrewer = (flavor: string) => void;

// Objects
type TeaRecipe = {
  waterMl: number;
  milkMl: number;
  sugarSpoons: number;
};
```

---

## 2. Interfaces (`interface`)

An interface defines an object contract or callable structure. It cannot directly name primitive types or union aliases:

```typescript
interface ChaiOrder {
  type: string;
  sugar: number;
  strong: boolean;
  serve(): void;
}

// Callable contract
interface DiscountCalculator {
  (originalPrice: number): number;
}

const applyFlatDiscount: DiscountCalculator = (price) => price - 10;
```

---

## 3. Extending and inheritance

### Extending interfaces (`extends`)

An interface can extend one or more other interfaces:

```typescript
interface BaseChai {
  teaLeavesGrams: number;
}

interface Sweetened {
  sugarSpoons: number;
}

interface MasalaChaiOrder extends BaseChai, Sweetened {
  spices: string[];
}

const order: MasalaChaiOrder = {
  teaLeavesGrams: 5,
  sugarSpoons: 2,
  spices: ["cardamom", "cloves", "cinnamon"]
};
```

### Composing type aliases (`&` intersection)

Type aliases combine shapes using the intersection operator (`&`):

```typescript
type BaseChaiType = { teaLeaves: number };
type ExtraIngredients = { masalaGrams: number };

type MasalaChaiType = BaseChaiType & ExtraIngredients;

const cup: MasalaChaiType = {
  teaLeaves: 2,
  masalaGrams: 1
};
```

### Property conflict handling

- **Interfaces**: If an interface extends another interface and redeclares a property with an incompatible type, TypeScript throws a compile error immediately.
- **Intersections**: Combining conflicting properties results in `never`:
  ```typescript
  type Conflict = { id: string } & { id: number };
  // Conflict.id has type 'string & number', which resolves to 'never'
  ```

---

## 4. Declaration merging

Interfaces are **open**, meaning multiple interface declarations with the same name in the same scope merge their members into a single definition. Type aliases are **closed** and throw a duplicate identifier error.

```typescript
interface User {
  name: string;
}

interface User {
  age: number;
}

// Both declarations merge into: { name: string; age: number; }
const customer: User = {
  name: "Tushar",
  age: 23
};
```

### Real-world use case: Augmenting third-party libraries

Declaration merging allows augmenting external types, such as attaching custom properties to the global `Window` object or Express's `Request`:

```typescript
// Extending the Express Request interface
declare global {
  namespace Express {
    interface Request {
      user?: {
        id: string;
        role: "admin" | "customer";
      };
    }
  }
}

// Now req.user is recognized across all route handlers
```

---

## 5. Implementing in classes (`implements`)

Classes can implement interfaces or object type aliases to enforce method and property structures:

```typescript
interface TeaMachine {
  start(): void;
  stop(): void;
}

class AutomaticMaker implements TeaMachine {
  start(): void {
    console.log("Heating water and brewing tea...");
  }

  stop(): void {
    console.log("Brewing completed.");
  }
}
```

### Class implementation limitation

A class can only implement an object type or an intersection of object types with statically known members. It **cannot** implement a union type or primitive literal:

```typescript
type CupSize = "small" | "large";

// Error: A class can only implement an object type or intersection of object types with statically known members.
class ChaiCup implements CupSize {}
```

---

## 6. Index signatures

An index signature defines the type of values when the property keys are unknown in advance:

```typescript
interface ChaiRatings {
  [flavor: string]: number;
}

const customerRatings: ChaiRatings = {
  masala: 4.8,
  ginger: 4.9,
  lemon: 4.2
};
```

> [!NOTE] Index signature constraint
> If an interface contains both an index signature and specific named properties, every named property's type must be assignable to the index signature's return type.

---

## 7. When to use `type` vs `interface`

| Scenario | Recommendation | Reason |
| :--- | :--- | :--- |
| Union or intersection of primitives | `type` | Interfaces cannot model unions (`string \| number`). |
| Tuples and functions | `type` | Clearer and more concise syntax. |
| Object contracts in public libraries | `interface` | Allows consumers to augment types via declaration merging. |
| Class contracts (`implements`) | `interface` | Standard object-oriented pattern. |
| General application data shapes | Either | Pick one convention consistently across your team. |
