---
sidebar_position: 5
---

# Objects & structural typing

TypeScript uses **structural typing** (often called shape-based typing or duck typing). Compatibility is determined by the members an object has, not by nominal declarations or class hierarchies.

---

## 1. Defining object types

Object types describe the properties and types an object must contain:

```typescript
type Chai = {
  name: string;
  price: number;
  isHot: boolean;
  notes?: string;           // Optional property
  readonly id: string;      // Readonly property (cannot be reassigned)
};

const order: Chai = {
  id: "order_101",
  name: "Adrak Chai",
  price: 25,
  isHot: true
};

// order.id = "order_102"; 
// Error: Cannot assign to 'id' because it is a read-only property.
```

---

## 2. Structural typing explained

In nominally typed languages (like Java or C#), an object is only an instance of a class if it was explicitly declared with that class name. In TypeScript, if two objects have compatible shapes, they are compatible types.

Consider this example:

```typescript
type Cup = {
  size: string;
};

let smallCup: Cup = { size: "200ml" };

let bigCup = {
  size: "500ml",
  material: "steel"
};

// This assignment works without compiler errors
smallCup = bigCup;
```

### Why does `smallCup = bigCup` work?

`Cup` declares a requirement: any valid value must have a `size` property of type `string`. 

The `bigCup` object has a `size` property of type `string`, plus an additional `material` property. Because `bigCup` satisfies every requirement of `Cup`, it is a valid structural subtype. Extra properties do not break the contract.

---

## 3. Excess property checks

While structural typing allows extra properties in general, TypeScript applies **excess property checking** on **fresh object literals** passed directly to functions or variable assignments.

```typescript
type Cup = {
  size: string;
};

// Error: Object literal may only specify known properties, and 'material' does not exist in type 'Cup'.
let smallCup: Cup = {
  size: "200ml",
  material: "steel"
};
```

### Why the difference?

When you write an inline object literal, TypeScript assumes you intended to match the type exactly. If you supply extra properties, it is usually a typo or misunderstanding of the schema.

Assigning the object literal to an intermediate variable first (`bigCup`) marks it as non-fresh, which disables excess property checking and engages standard structural subtyping:

```typescript
// Bypassing excess property check with an intermediate variable
const cupData = { size: "200ml", material: "steel" };
let validCup: Cup = cupData; // OK
```

---

## 4. Composing nested object models

Complex domain models should be split into smaller, reusable building blocks:

```typescript
type Item = {
  name: string;
  quantity: number;
  unitPrice: number;
};

type Address = {
  street: string;
  city: string;
  postalCode: number;
};

type Order = {
  id: string;
  items: Item[];
  shippingAddress: Address;
  placedAt: Date;
};

const customerOrder: Order = {
  id: "ORD_9401",
  items: [
    { name: "Special Cutting Chai", quantity: 2, unitPrice: 15 },
    { name: "Bun Maska", quantity: 1, unitPrice: 30 }
  ],
  shippingAddress: {
    street: "MG Road 12",
    city: "Pune",
    postalCode: 411001
  },
  placedAt: new Date()
};
```

---

## 5. Built-in object utility types

TypeScript provides built-in generic utility types to transform existing object types.

### `Partial<T>`
Makes all properties of an object optional. Common for update or patch operations:

```typescript
type ChaiProduct = {
  name: string;
  price: number;
  inStock: boolean;
};

function updateChai(id: string, updates: Partial<ChaiProduct>): void {
  console.log(`Updating product ${id} with:`, updates);
}

// Any subset of ChaiProduct properties is accepted
updateChai("p1", { price: 30 });
updateChai("p1", { inStock: false });
updateChai("p1", {}); // Empty object is also valid
```

### `Required<T>`
The inverse of `Partial<T>`. It removes optional modifiers (`?`) and requires all properties:

```typescript
type Config = {
  host?: string;
  port?: number;
  timeout?: number;
};

type StrictConfig = Required<Config>;

/*
Equivalent to:
type StrictConfig = {
  host: string;
  port: number;
  timeout: number;
}
*/
```

### `Readonly<T>`
Freezes all properties on `T`, preventing mutation:

```typescript
type Recipe = {
  teaLeavesGrams: number;
  waterMl: number;
};

const standardRecipe: Readonly<Recipe> = {
  teaLeavesGrams: 5,
  waterMl: 150
};

// standardRecipe.waterMl = 200;
// Error: Cannot assign to 'waterMl' because it is a read-only property.
```

### `Pick<T, K>`
Constructs a type by selecting a set of keys `K` from `T`:

```typescript
type ChaiFullProfile = {
  id: string;
  name: string;
  price: number;
  ingredients: string[];
  vendorSecretCode: string;
};

// Pick only public fields for display
type PublicChaiCard = Pick<ChaiFullProfile, "name" | "price">;

const card: PublicChaiCard = {
  name: "Ginger Green Tea",
  price: 40
};
```

### `Omit<T, K>`
Constructs a type by picking all properties from `T` and then removing keys `K`:

```typescript
// Remove sensitive or server-only fields before sending to client
type ClientChaiData = Omit<ChaiFullProfile, "vendorSecretCode">;

const publicData: ClientChaiData = {
  id: "ch_22",
  name: "Lemon Grass Tea",
  price: 35,
  ingredients: ["green tea", "lemongrass", "water"]
};
```

### `Record<K, T>`
Constructs an object type whose keys are `K` and values are `T`. Useful for hash maps and lookups:

```typescript
type Flavor = "masala" | "ginger" | "cardamom";
type InventoryCount = number;

const teaStock: Record<Flavor, InventoryCount> = {
  masala: 120,
  ginger: 45,
  cardamom: 80
};
```
