---
sidebar_position: 15
---

# Advanced Type-Level Programming

TypeScript's types can compute other types. This is how the utility types are built.

---

## 1. `keyof` and indexed access, quickly

```typescript
interface Tea {
  name: string;
  price: number;
}

type TeaKey = keyof Tea; // "name" | "price"
type Price = Tea["price"]; // number
```

---

## 2. Mapped types

A mapped type loops over keys, like `map` for types.

```typescript
interface Tea {
  name: string;
  price: number;
}

type Flags<T> = {
  [K in keyof T]: boolean;
};

const touched: Flags<Tea> = { name: true, price: false };

// Add or remove modifiers with + and -
type Mutable<T> = { -readonly [K in keyof T]: T[K] };
type Optional<T> = { [K in keyof T]?: T[K] }; // this is Partial<T>
```

### Renaming keys with `as`

```typescript
type Getters<T> = {
  [K in keyof T as `get${Capitalize<string & K>}`]: () => T[K];
};

const teaGetters: Getters<{ name: string; price: number }> = {
  getName: () => "Masala",
  getPrice: () => 20,
};
```

---

## 3. Conditional types

`A extends B ? X : Y` is an `if` for types.

```typescript
type IsString<T> = T extends string ? "yes" : "no";

const x: IsString<"chai"> = "yes";
const y: IsString<42> = "no";
```

### They distribute over unions

With a plain type parameter, the condition runs once **per member**.

```typescript
type ToArray<T> = T extends unknown ? T[] : never;

type A = ToArray<string | number>; // string[] | number[]

// Wrap in brackets to stop distribution
type ToOneArray<T> = [T] extends [unknown] ? T[] : never;
type B = ToOneArray<string | number>; // (string | number)[]
```

`never` removes a member, which is how `Exclude` works:

```typescript
type Without<T, U> = T extends U ? never : T;
const s: Without<"hot" | "cold", "cold"> = "hot";
```

---

## 4. `infer`: capture a part of a type

`infer` declares a type variable inside the condition and lets TypeScript fill it in.

```typescript
type ElementOf<T> = T extends readonly (infer E)[] ? E : never;
type Unwrap<T> = T extends Promise<infer V> ? Unwrap<V> : T; // recursive
type FirstArg<F> = F extends (first: infer A, ...rest: any[]) => unknown ? A : never;

const item: ElementOf<string[]> = "chai";
const value: Unwrap<Promise<Promise<number>>> = 42;
const arg: FirstArg<(id: string, n: number) => void> = "u1";
```

---

## 5. Template literal types

Build string types from other types. Unions multiply.

```typescript
type Size = "small" | "large";
type Drink = "chai" | "coffee";
type Item = `${Size}-${Drink}`; // 4 combinations

const ok: Item = "large-chai";
// @ts-expect-error: not one of the combinations
const bad: Item = "medium-chai";

// infer works inside them too
type Params<Path extends string> = Path extends `${string}:${infer P}/${infer Rest}`
  ? P | Params<Rest>
  : Path extends `${string}:${infer P}`
    ? P
    : never;

type RouteParams = Params<"/users/:userId/videos/:videoId">; // "userId" | "videoId"
const param: RouteParams = "videoId";
```

---

## 6. Putting it together

A typed event system, where the event name decides the payload:

```typescript
interface Events {
  order: { id: number };
  cancel: { id: number; reason: string };
}

type Handlers<T> = {
  [K in keyof T as `on${Capitalize<string & K>}`]: (payload: T[K]) => void;
};

const handlers: Handlers<Events> = {
  onOrder: (p) => console.log(p.id),
  onCancel: (p) => console.log(p.id, p.reason),
};
```

> [!TIP]
> Clever types are hard to read and slow to compile. Use them in shared helpers and libraries; in everyday code a plain `interface` is better.
