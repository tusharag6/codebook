---
sidebar_position: 5.2
---
# `this` and Prototypes

A revision page for the two parts of JavaScript that confuse most people. The details are in [OOP](oop.md).

## What is `this`?

`this` is decided by **how a function is called**, not where it is written. (Arrow functions are the exception.)

| How it is called | `this` is |
| :--- | :--- |
| `obj.method()` | `obj` (what is left of the dot) |
| `new Fn()` | The new object |
| `fn.call(x)` / `fn.apply(x)` / `fn.bind(x)` | `x` |
| `fn()` alone | `undefined` in strict mode |
| Arrow function | Same `this` as the surrounding code |

```javascript
"use strict";

function who() {
  return this?.name ?? "nobody";
}

const chai = { name: "chai", who };

console.log(chai.who()); // chai
console.log(who()); // nobody
console.log(who.call({ name: "coffee" })); // coffee
```

## `call`, `apply` and `bind`

All three set `this`. They differ in **when** the function runs and **how** arguments are passed.

```javascript
function order(size, sugar) {
  return `${size} ${this.name}, sugar ${sugar}`;
}

const drink = { name: "chai" };

console.log(order.call(drink, "large", 2)); // large chai, sugar 2
console.log(order.apply(drink, ["small", 0])); // small chai, sugar 0

const orderChai = order.bind(drink, "medium"); // runs later
console.log(orderChai(1)); // medium chai, sugar 1
```

Memory trick: **c**all takes **c**ommas, **a**pply takes an **a**rray.

## Losing `this`

Passing a method as a value drops the object.

```javascript
const shop = {
  name: "Chai Corner",
  greet() {
    return `Welcome to ${this?.name}`;
  },
};

const greet = shop.greet;
console.log(greet()); // Welcome to undefined

console.log(greet.bind(shop)()); // Welcome to Chai Corner

const wrapped = () => shop.greet();
console.log(wrapped()); // Welcome to Chai Corner
```

### Why arrows help in callbacks

```javascript
const counter = {
  cups: 0,
  addThree() {
    [1, 2, 3].forEach(() => {
      this.cups++; // arrow keeps the method's this
    });
    return this.cups;
  },
};

console.log(counter.addThree()); // 3
```

But don't use an arrow **as** a method: it has no `this` of its own.

## The Prototype Chain

Every object has a hidden link to another object. When a property isn't found, JavaScript follows the link.

```javascript
const beverage = {
  hot: true,
  describe() {
    return `${this.name} is ${this.hot ? "hot" : "cold"}`;
  },
};

const chai = Object.create(beverage);
chai.name = "Chai";

console.log(chai.describe()); // Chai is hot
console.log(Object.hasOwn(chai, "name")); // true
console.log(Object.hasOwn(chai, "hot")); // false (inherited)
console.log(Object.getPrototypeOf(chai) === beverage); // true
```

```
chai ──▶ beverage ──▶ Object.prototype ──▶ null
{name}   {hot, describe}  {toString, ...}
```

Writing `chai.hot = false` creates chai's **own** property; `beverage` is not changed.

## `prototype` vs `[[Prototype]]`

- `[[Prototype]]`: the hidden link an object has to another object (or `null`). Read it with `Object.getPrototypeOf(obj)`.
- `Fn.prototype`: a normal property on a function. It becomes the `[[Prototype]]` of objects made with `new Fn()`.

```javascript
function Tea(name) {
  this.name = name;
}
Tea.prototype.pour = function () {
  return `Pouring ${this.name}`;
};

const green = new Tea("green tea");

console.log(Object.getPrototypeOf(green) === Tea.prototype); // true
console.log(green.pour()); // Pouring green tea
console.log(green.prototype); // undefined
```

## Classes are the same thing

```javascript
class Tea {
  constructor(name) {
    this.name = name;
  }
  pour() {
    return `Pouring ${this.name}`;
  }
}

class IcedTea extends Tea {
  pour() {
    return `${super.pour()} over ice`;
  }
}

const drink = new IcedTea("lemon tea");

console.log(drink.pour()); // Pouring lemon tea over ice
console.log(typeof Tea); // function
console.log(Object.getPrototypeOf(IcedTea.prototype) === Tea.prototype); // true
console.log(drink instanceof Tea); // true
```

## Quick check

```javascript
"use strict"; // without it, a classic script gives the global object in nested()

const user = {
  name: "tushar",
  normal() {
    return this.name;
  },
  arrow: () => typeof this?.name,
  nested() {
    function inner() {
      return this;
    }
    return inner();
  },
};

console.log(user.normal()); // tushar
console.log(user.arrow()); // "undefined" (typeof gives a string)
console.log(user.nested()); // undefined
```
