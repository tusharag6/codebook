---
sidebar_position: 10
---

# Generics & advanced types

Generics introduce **type variables** into functions, interfaces, and classes. They allow you to write reusable, flexible code while preserving exact type safety across inputs and outputs.

---

## 1. Why generics?

Without generics, you either write duplicate functions for every type or rely on `any` (which destroys type safety):

```typescript
// Unsafe: return type is lost
function identityAny(arg: any): any {
  return arg;
}
const resultAny = identityAny("Masala Chai"); // Inferred type is 'any'

// Type-safe with Generics: captures input type and guarantees return type
function identity<T>(arg: T): T {
  return arg;
}
const resultTyped = identity("Masala Chai"); // Inferred type is 'string'
```

---

## 2. Generic functions

A generic function declares one or more type parameters inside angle brackets (`<T>`).

### Wrapping values into arrays

```typescript
function wrapInArray<T>(item: T): T[] {
  return [item];
}

const stringArray = wrapInArray("masala tea"); // string[]
const numberArray = wrapInArray(42);           // number[]
const objectArray = wrapInArray({ flavor: "ginger" }); // { flavor: string }[]
```

### Multiple type parameters

```typescript
function pair<A, B>(first: A, second: B): [A, B] {
  return [first, second];
}

const p1 = pair("Masala Chai", 20);            // [string, number]
const p2 = pair(true, { storeId: "store_01" }); // [boolean, { storeId: string }]
```

---

## 3. Generic interfaces and type aliases

Define reusable container interfaces and response envelopes:

```typescript
interface Box<T> {
  content: T;
}

const numberBox: Box<number> = { content: 10 };
const stringBox: Box<string> = { content: "Chai code" };
```

### Real-world API response contract

In production backends, standardizing API response structures requires generics:

```typescript
interface ApiResponse<T> {
  status: number;
  message: string;
  data: T;
  timestamp: number;
}

// Typing responses with specific domain models
type ChaiProfile = {
  id: string;
  flavor: string;
  inStock: boolean;
};

const profileResponse: ApiResponse<ChaiProfile> = {
  status: 200,
  message: "Fetched successfully",
  data: {
    id: "ch_99",
    flavor: "Cardamom Special",
    inStock: true
  },
  timestamp: Date.now()
};
```

---

## 4. Generic classes

Generic classes manage state for parameterized types:

```typescript
class MemoryCache<T> {
  private items = new Map<string, T>();

  set(key: string, value: T): void {
    this.items.set(key, value);
  }

  get(key: string): T | undefined {
    return this.items.get(key);
  }

  has(key: string): boolean {
    return this.items.has(key);
  }
}

// Instances are strictly locked to their type parameter
const sessionCache = new MemoryCache<{ userId: string; loginAt: Date }>();
sessionCache.set("sess_1", { userId: "u12", loginAt: new Date() });
```

---

## 5. Generic constraints (`extends`)

Sometimes a function requires a type parameter to fulfill specific criteria (such as having an `id` or a `.length` property). Use the `extends` keyword to constrain the type parameter:

```typescript
interface Identifiable {
  id: string;
}

// T must be an object containing an 'id: string' property
function printEntityId<T extends Identifiable>(entity: T): void {
  console.log(`Entity ID: ${entity.id}`);
}

printEntityId({ id: "user_1", name: "Tushar" }); // Valid
// printEntityId({ name: "Tushar" }); 
// Error: Property 'id' is missing in type '{ name: string; }'.
```

### Constraining with `keyof`

You can restrict a parameter to only accept valid keys of another generic parameter:

```typescript
function getProperty<T, K extends keyof T>(obj: T, key: K): T[K] {
  return obj[key];
}

const chai = {
  name: "Kulhad Chai",
  price: 25,
  isHot: true
};

const chaiName = getProperty(chai, "name");   // string
const chaiPrice = getProperty(chai, "price"); // number

// getProperty(chai, "ingredients"); 
// Error: Argument of type '"ingredients"' is not assignable to parameter of type '"name" | "price" | "isHot"'.
```

---

## 6. Default generic type parameters

You can provide fallback types for generic parameters if the caller does not specify one:

```typescript
interface Queue<T = string> {
  elements: T[];
  enqueue(item: T): void;
  dequeue(): T | undefined;
}

// Uses default type 'string'
const stringQueue: Queue = {
  elements: [],
  enqueue(item) { this.elements.push(item); },
  dequeue() { return this.elements.shift(); }
};

// Explicitly overrides default with 'number'
const numberQueue: Queue<number> = {
  elements: [],
  enqueue(item) { this.elements.push(item); },
  dequeue() { return this.elements.shift(); }
};
```

---

## 7. Production architecture: The generic repository pattern

In enterprise applications, data access layers use generic repositories to share CRUD functionality across database entities:

```typescript
interface BaseRecord {
  id: string;
  createdAt: Date;
}

interface Repository<T extends BaseRecord> {
  findById(id: string): Promise<T | null>;
  save(item: T): Promise<T>;
  delete(id: string): Promise<boolean>;
}

// Domain Entity
interface ChaiProductRecord extends BaseRecord {
  title: string;
  price: number;
}

// In-Memory Implementation
class InMemoryRepository<T extends BaseRecord> implements Repository<T> {
  private storage = new Map<string, T>();

  async findById(id: string): Promise<T | null> {
    return this.storage.get(id) ?? null;
  }

  async save(item: T): Promise<T> {
    this.storage.set(item.id, item);
    return item;
  }

  async delete(id: string): Promise<boolean> {
    return this.storage.delete(id);
  }
}

// Concrete Usage
async function demo() {
  const chaiRepo = new InMemoryRepository<ChaiProductRecord>();

  await chaiRepo.save({
    id: "chai_01",
    title: "Masala Special",
    price: 30,
    createdAt: new Date()
  });

  const product = await chaiRepo.findById("chai_01");
  console.log(product?.title); // Masala Special
}
```
