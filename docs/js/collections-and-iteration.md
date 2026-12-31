---
sidebar_position: 5.4
---
# Collections and Iteration

## `Set`: unique values

```javascript
const flavours = new Set(["masala", "ginger", "masala"]);

console.log(flavours.size); // 2
flavours.add("lemon");
flavours.delete("ginger");
console.log(flavours.has("lemon")); // true
console.log([...flavours]); // ["masala", "lemon"]

// Remove duplicates from an array
console.log([...new Set([1, 2, 2, 3, 1])]); // [1, 2, 3]
```

`set.has()` stays fast however large the set is; `array.includes()` checks one item at a time.

Recent runtimes can also combine sets:

```javascript
const mine = new Set(["chai", "coffee"]);
const yours = new Set(["coffee", "juice"]);

console.log([...mine.union(yours)]); // ["chai", "coffee", "juice"]
console.log([...mine.intersection(yours)]); // ["coffee"]
console.log([...mine.difference(yours)]); // ["chai"]
```

## `Map`: keys of any type

```javascript
const stock = new Map([
  ["chai", 10],
  ["coffee", 0],
]);

const user = { id: 1 };
stock.set(user, "objects can be keys");

console.log(stock.get("chai")); // 10
console.log(stock.has("juice")); // false
console.log(stock.size); // 3

for (const [key, value] of stock) {
  if (typeof key === "string") console.log(key, value); // chai 10, coffee 0
}
```

| | Object | `Map` |
| :--- | :--- | :--- |
| Keys | Strings and symbols | Anything |
| Size | `Object.keys(o).length` | `map.size` |
| Inherited keys | Yes (`toString`...) | No |
| Best for | Records with known fields | A lookup table that changes often |

## `WeakMap` and `WeakSet`

The keys must be objects (or symbols not made with `Symbol.for`), and they are held **weakly**: if nothing else uses the object, it can be garbage collected. They can't be listed or counted.

```javascript
const visits = new WeakMap();

function visit(user) {
  visits.set(user, (visits.get(user) ?? 0) + 1);
  return visits.get(user);
}

const tushar = { name: "tushar" };
console.log(visit(tushar)); // 1
console.log(visit(tushar)); // 2
```

Use them to attach data to objects you don't own, without causing memory leaks.

## Array methods worth knowing

```javascript
const orders = [
  { drink: "chai", price: 20, paid: true },
  { drink: "coffee", price: 40, paid: false },
  { drink: "juice", price: 60, paid: true },
];

console.log(orders.find((o) => o.price > 30).drink); // coffee
console.log(orders.findIndex((o) => o.drink === "tea")); // -1
console.log(orders.findLast((o) => o.paid).drink); // juice
console.log(orders.some((o) => !o.paid)); // true
console.log(orders.every((o) => o.paid)); // false
console.log(orders.at(-1).drink); // juice
console.log([[1, 2], [3]].flatMap((x) => x)); // [1, 2, 3]
```

### Changing vs copying

`sort`, `reverse` and `splice` **change** the array. The newer methods return a copy.

```javascript
const prices = [40, 5, 100];

console.log(prices.toSorted((a, b) => a - b)); // [5, 40, 100]
console.log(prices.toReversed()); // [100, 5, 40]
console.log(prices.with(0, 41)); // [41, 5, 100]
console.log(prices); // [40, 5, 100] (unchanged)

// Without a compare function, sort compares as strings
console.log([10, 9, 1].toSorted()); // [1, 10, 9]
```

### Grouping

`Object.groupBy` needs Node.js 21+ or a recent browser.

```javascript
const drinks = [
  { name: "chai", type: "hot" },
  { name: "lassi", type: "cold" },
  { name: "coffee", type: "hot" },
];

const grouped = Object.groupBy(drinks, (d) => d.type);
console.log(grouped.hot.map((d) => d.name)); // ["chai", "coffee"]
```

## Deep copy: `structuredClone`

```javascript
const recipe = { name: "masala", spices: ["cardamom"], made: new Date() };
const copy = structuredClone(recipe);

copy.spices.push("ginger");

console.log(recipe.spices); // ["cardamom"]
console.log(copy.made instanceof Date); // true
```

It can't copy functions. The old trick `JSON.parse(JSON.stringify(x))` also turns dates into strings and drops `undefined`.

## Iterables and iterators

Anything usable in `for...of` is **iterable**: arrays, strings, `Set`, `Map`. It has a `Symbol.iterator` method that returns an **iterator**, an object with `next()`.

```javascript
const iterator = ["a", "b"][Symbol.iterator]();

console.log(iterator.next()); // { value: "a", done: false }
console.log(iterator.next()); // { value: "b", done: false }
console.log(iterator.next()); // { value: undefined, done: true }
```

## Generators

A `function*` can pause with `yield` and continue later. It is the easiest way to make your own iterable.

```javascript
function* countUp(limit) {
  for (let i = 1; i <= limit; i++) {
    yield i;
  }
}

console.log([...countUp(3)]); // [1, 2, 3]

// Values are produced only when asked, so endless sequences are fine
function* ids() {
  let id = 1;
  while (true) yield id++;
}

const next = ids();
console.log(next.next().value); // 1
console.log(next.next().value); // 2
```

### Your own iterable object

```javascript
const menu = {
  items: ["chai", "coffee"],
  *[Symbol.iterator]() {
    yield* this.items;
  },
};

for (const item of menu) console.log(item); // chai, coffee
```

### Async iteration

For values that arrive over time, such as pages from an API:

```javascript
async function* pages() {
  yield "page 1";
  yield "page 2";
}

for await (const page of pages()) {
  console.log(page); // page 1, page 2
}
```
