---
sidebar_position: 5.6
---
# Testing

A **test** is code that runs your code and checks the result. It tells you, in seconds, whether a change broke something.

## Kinds of tests

| Kind | Checks | Speed |
| :--- | :--- | :--- |
| **Unit** | One function | Very fast |
| **Integration** | Parts working together (API + database) | Slower |
| **End-to-end** | The whole app in a browser | Slowest |

Write many unit tests, some integration tests, and a few end-to-end tests.

## `node:test` (built into Node.js)

Nothing to install.

```js
// cart.js
export function total(items) {
  return items.reduce((sum, item) => sum + item.price * item.qty, 0);
}
```

```js
// cart.test.js
import test from "node:test";
import assert from "node:assert/strict";
import { total } from "./cart.js";

test("adds price times quantity", () => {
  assert.equal(total([{ price: 20, qty: 2 }]), 40);
});

test("an empty cart costs nothing", () => {
  assert.equal(total([]), 0);
});
```

```bash
node --test          # finds *.test.js files
node --test --watch  # re-run on save
```

## Arrange, Act, Assert

A readable test has three parts:

```javascript
import test from "node:test";
import assert from "node:assert/strict";

test("applies a discount", () => {
  // Arrange
  const price = 100;
  // Act
  const result = price - price * 0.1;
  // Assert
  assert.equal(result, 90);
});
```

## Common assertions

```javascript
import assert from "node:assert/strict";

assert.equal(1 + 1, 2); // same value (Object.is)
assert.deepEqual({ a: [1] }, { a: [1] }); // same content
assert.match("masala chai", /chai/);
assert.throws(() => JSON.parse("x"), SyntaxError);
await assert.rejects(Promise.reject(new Error("no milk")), /milk/);

console.log("all assertions passed"); // all assertions passed
```

## Grouping and async tests

```javascript
import { describe, it, beforeEach } from "node:test";
import assert from "node:assert/strict";

describe("order queue", () => {
  let queue;

  beforeEach(() => {
    queue = []; // every test starts clean
  });

  it("adds an order", () => {
    queue.push("chai");
    assert.equal(queue.length, 1);
  });

  it("works with async code", async () => {
    const served = await Promise.resolve("chai");
    assert.equal(served, "chai");
  });
});
```

Tests must not depend on each other or on the order they run in.

## Fakes and mocks

Don't call real payment or email services in tests. **Pass the dependency in**, so a test can hand over a fake.

```javascript
import test, { mock } from "node:test";
import assert from "node:assert/strict";

async function placeOrder(order, sendEmail) {
  await sendEmail(order.email, "Order received");
  return "ok";
}

test("sends one confirmation email", async () => {
  const sendEmail = mock.fn(async () => {});

  await placeOrder({ email: "a@example.com" }, sendEmail);

  assert.equal(sendEmail.mock.callCount(), 1);
  assert.equal(sendEmail.mock.calls[0].arguments[0], "a@example.com");
});
```

## Vitest

A popular test runner, especially with Vite projects. It has `describe` / `it` and a friendlier `expect`.

```bash
npm install -D vitest
npx vitest
```

```js
import { describe, it, expect, vi } from "vitest";
import { total } from "./cart.js";

describe("total", () => {
  it("adds price times quantity", () => {
    expect(total([{ price: 20, qty: 2 }])).toBe(40);
  });

  it("can fake functions", () => {
    const log = vi.fn();
    log("chai");
    expect(log).toHaveBeenCalledWith("chai");
  });
});
```

| Matcher | Use |
| :--- | :--- |
| `toBe` | Same value |
| `toEqual` | Same content (objects, arrays) |
| `toContain` | Array or string includes |
| `toThrow` | A function throws |
| `resolves` / `rejects` | Promises |

## What to test

- Normal cases.
- **Edges**: empty list, zero, very large, missing fields.
- **Failures**: does it reject bad input?
- Every bug you fix: write the failing test first, then fix it.

Test **what** the code does, not **how** it does it. Then you can rewrite the inside without rewriting the tests.
