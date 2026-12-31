---
sidebar_position: 14
---

# Utility Types

Utility types are built-in helpers that make a new type from an existing one, so you describe a shape **once**. `Partial`, `Pick`, `Omit` and `Record` are covered in [Objects & structural typing](objects-and-structural-typing.md).

```typescript
interface Chai {
  id: number;
  name: string;
  price: number;
  note?: string;
}
```

---

## 1. Changing properties: `Required` and `Readonly`

```typescript
const full: Required<Chai> = { id: 1, name: "Masala", price: 20, note: "hot" };

const frozen: Readonly<Chai> = { id: 2, name: "Ginger", price: 25 };
// @ts-expect-error: cannot assign to a read-only property
frozen.price = 30;
```

`Readonly` is checked by the compiler only, and only one level deep.

---

## 2. Working with unions: `Exclude`, `Extract`, `NonNullable`

```typescript
type Status = "placed" | "brewing" | "served" | "cancelled";

type Active = Exclude<Status, "served" | "cancelled">; // "placed" | "brewing"
type Finished = Extract<Status, "served" | "cancelled" | "lost">; // "served" | "cancelled"
type Name = NonNullable<string | null | undefined>; // string

const a: Active = "brewing";
// @ts-expect-error: "served" was excluded
const b: Active = "served";
```

---

## 3. Working with functions: `ReturnType` and `Parameters`

```typescript
function makeOrder(name: string, cups: number) {
  return { name, cups, createdAt: new Date() };
}

type Order = ReturnType<typeof makeOrder>; // { name: string; cups: number; createdAt: Date }
type OrderArgs = Parameters<typeof makeOrder>; // [name: string, cups: number]

const args: OrderArgs = ["Masala", 2];
const order: Order = makeOrder(...args);
```

Note the `typeof`: these take a **type**, and `makeOrder` is a value.

---

## 4. Unwrapping promises: `Awaited`

```typescript
async function loadUser() {
  return { id: "u1", name: "tushar" };
}

type User = Awaited<ReturnType<typeof loadUser>>; // { id: string; name: string }

const user: User = { id: "u2", name: "chai" };
```

---

## 5. Combining them

```typescript
type NewChai = Omit<Chai, "id">; // what a client sends when creating
type ChaiUpdate = Partial<NewChai>; // what it sends when editing

const update: ChaiUpdate = { price: 30 };
```

| Utility | Gives you |
| :--- | :--- |
| `Required<T>` | All properties required |
| `Readonly<T>` | All properties read-only |
| `Exclude<U, X>` | Union without the members in `X` |
| `Extract<U, X>` | Only the members that are in `X` |
| `NonNullable<T>` | Without `null` and `undefined` |
| `ReturnType<F>` | What a function returns |
| `Parameters<F>` | Its arguments as a tuple |
| `Awaited<P>` | The value inside a promise |
