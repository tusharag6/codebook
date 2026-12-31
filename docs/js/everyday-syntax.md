---
sidebar_position: 1.5
---
# Everyday Syntax

The operators and shortcuts you will write (and read) every day.

## Equality: `==` vs `===`

- `===` (**strict equality**) is true only when the type **and** the value are the same.
- `==` (**loose equality**) first converts the types, using rules that are hard to remember.

```javascript
console.log(1 === 1); // true
console.log(1 === "1"); // false
console.log(1 == "1"); // true
console.log(0 == ""); // true
console.log("0" == ""); // false
console.log(null == undefined); // true
console.log(null === undefined); // false
```

**Rule:** use `===` and `!==`. The one common exception is `value == null`, which is true for both `null` and `undefined`.

### Special cases

```javascript
console.log(NaN === NaN); // false
console.log(Number.isNaN(NaN)); // true

// Objects and arrays are compared by reference, not by content
console.log([1, 2] === [1, 2]); // false

const a = { tea: "masala" };
const b = a;
console.log(a === b); // true (same object)
```

## Truthy and Falsy

In an `if`, every value is treated as `true` or `false`. There are only a few **falsy** values:

| Falsy values |
| :--- |
| `false` |
| `0`, `-0`, `0n` |
| `""` (empty string) |
| `null` |
| `undefined` |
| `NaN` |

Everything else is **truthy**, including `"0"`, `"false"`, `[]` and `{}`.

```javascript
console.log(Boolean("0")); // true
console.log(Boolean([])); // true
console.log(Boolean({})); // true

const items = [];
if (items.length === 0) {
  console.log("Cart is empty"); // check the length, not the array itself
}
```

## Logical Operators Return Values

`||` and `&&` do not return `true` or `false`. They return **one of the two values**.

```javascript
console.log("chai" || "coffee"); // "chai"   (first truthy)
console.log("" || "coffee"); // "coffee"
console.log("chai" && "biscuit"); // "biscuit" (both truthy: the last)
console.log(0 && "biscuit"); // 0        (first falsy)
```

This is **short-circuiting**: the right side only runs if it is needed.

## Nullish Coalescing `??`

`||` replaces **every** falsy value, which is often a bug. `??` replaces only `null` and `undefined`.

```javascript
const settings = { volume: 0, title: "" };

console.log(settings.volume || 50); // 50  (wrong: 0 was a real choice)
console.log(settings.volume ?? 50); // 0
console.log(settings.title ?? "Untitled"); // ""
console.log(settings.theme ?? "dark"); // "dark"
```

There are assignment forms too:

```javascript
const options = { retries: 0 };

options.retries ??= 3; // assign only if null or undefined
options.name ||= "anonymous"; // assign if falsy

console.log(options); // { retries: 0, name: "anonymous" }
```

## Optional Chaining `?.`

Reading a property of `undefined` throws an error. `?.` stops and gives `undefined` instead.

```javascript
const user = { name: "tushar", address: null };

console.log(user.address?.city); // undefined
console.log(user.profile?.avatar?.url); // undefined
console.log(user.greet?.()); // undefined (skips null/undefined; other non-functions still throw)
console.log(user.orders?.[0]); // undefined

// Often used together with ??
console.log(user.address?.city ?? "City not set"); // "City not set"
```

Don't put `?.` everywhere. If a value **must** exist, let the error happen so you find the bug.

## Destructuring

Take values out of objects and arrays into variables.

```javascript
const chai = { name: "Masala", price: 25, extras: { sugar: 2 } };

const { name, price: cost, size = "regular" } = chai;
console.log(name, cost, size); // Masala 25 regular

const {
  extras: { sugar },
} = chai;
console.log(sugar); // 2

const [first, , third = "none"] = ["ginger", "lemon"];
console.log(first, third); // ginger none
```

### In function parameters

```javascript
function orderChai({ type = "masala", cups = 1 } = {}) {
  return `${cups} x ${type}`;
}

console.log(orderChai({ cups: 2 })); // "2 x masala"
console.log(orderChai()); // "1 x masala"
```

### Swapping values

```javascript
let x = 1;
let y = 2;
[x, y] = [y, x];
console.log(x, y); // 2 1
```

## Spread and Rest `...`

Same three dots, two jobs.

- **Spread** expands a value into pieces.
- **Rest** collects pieces into one value.

```javascript
const base = { milk: true, sugar: 1 };
const custom = { ...base, sugar: 3 }; // later keys win
console.log(custom); // { milk: true, sugar: 3 }

const menu = ["chai", "coffee"];
console.log([...menu, "juice"]); // ["chai", "coffee", "juice"]

const { milk, ...others } = custom; // rest
console.log(others); // { sugar: 3 }

function total(...prices) {
  return prices.reduce((sum, p) => sum + p, 0);
}
console.log(total(10, 20, 30)); // 60
```

> Spread makes a **shallow** copy. Nested objects are still shared. Use `structuredClone(value)` for a deep copy.

## Ternary and `switch`

```javascript
const temperature = 45;
const drink = temperature > 30 ? "lassi" : "chai";
console.log(drink); // lassi

function price(size) {
  switch (size) {
    case "small":
      return 10;
    case "large":
      return 30;
    default:
      return 20;
  }
}
console.log(price("large")); // 30
```

`switch` compares with `===`. Without `return` or `break`, execution **falls through** to the next case.
