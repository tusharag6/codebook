---
sidebar_position: 4.4
---
# Errors

Things go wrong: the network drops, the input is bad, there is a bug. **Error handling** is deciding what your program does then.

## `try`, `catch`, `finally`

```javascript
try {
  const data = JSON.parse("{ not json");
  console.log(data); // never runs
} catch (error) {
  console.log(error.name); // SyntaxError
} finally {
  console.log("always runs"); // success or failure
}
```

- `try`: the code that may fail.
- `catch`: runs only if something was **thrown**.
- `finally`: runs either way. Use it to clean up (stop a spinner, close a file).

If you don't need the error value, you can write just `catch {`.

## The `Error` object

```javascript
const error = new Error("Out of milk");

console.log(error.name); // Error
console.log(error.message); // Out of milk
console.log(typeof error.stack); // string (where it happened)
```

### Built-in error types

| Type | Usual cause |
| :--- | :--- |
| `TypeError` | Wrong kind of value, e.g. calling something that isn't a function |
| `ReferenceError` | A variable that doesn't exist |
| `SyntaxError` | Code or JSON that can't be parsed |
| `RangeError` | A value outside the allowed range |

## `throw`

```javascript
function brew(cups) {
  if (!Number.isInteger(cups) || cups < 1) {
    throw new RangeError("cups must be a positive whole number");
  }
  return `${cups} cup(s) brewing`;
}

try {
  brew(0);
} catch (error) {
  console.log(error.message); // cups must be a positive whole number
}
```

> Always throw an `Error` object, not a string. A string has no stack trace.

## Custom errors

Your own error classes let the caller tell problems apart.

```javascript
class OutOfStockError extends Error {
  constructor(item) {
    super(`${item} is out of stock`);
    this.name = "OutOfStockError";
    this.item = item;
  }
}

function order(item) {
  const stock = { chai: 3, coffee: 0 };
  // hasOwn: "toString" is not a drink, although every object has it
  if (!Object.hasOwn(stock, item) || stock[item] < 1) throw new OutOfStockError(item);
  return "ordered";
}

try {
  order("coffee");
} catch (error) {
  if (error instanceof OutOfStockError) {
    console.log(error.message, "|", error.item); // coffee is out of stock | coffee
  } else {
    throw error; // not ours: let someone else handle it
  }
}
```

**Catch only what you can handle.** An empty `catch` hides bugs.

## Keeping the original cause

When you replace a low-level error with a clearer one, keep the original in `cause`.

```javascript
function loadMenu(text) {
  try {
    return JSON.parse(text);
  } catch (error) {
    throw new Error("Could not load the menu", { cause: error });
  }
}

try {
  loadMenu("oops");
} catch (error) {
  console.log(error.message); // Could not load the menu
  console.log(error.cause.name); // SyntaxError
}
```

## Errors in async code

`try`/`catch` catches anything thrown directly inside it. For a promise, it only sees the failure if you **await** it inside the `try`.

```javascript
const fail = async () => {
  throw new Error("server down");
};

// Works
try {
  await fail();
} catch (error) {
  console.log("caught:", error.message); // caught: server down
}

// Also works: .catch() on the promise
await fail().catch((error) => console.log("caught:", error.message)); // caught: server down
```

Common mistakes:

```js
try {
  fail(); // no await: the catch below never sees the error
} catch (error) {}

try {
  setTimeout(() => {
    throw new Error("later"); // runs after try has finished
  }, 100);
} catch (error) {}
```

### `return await`

Inside a `try`, write `return await`, otherwise the promise is handed back to the caller and the local `catch` never sees its failure.

```javascript
const fail = async () => {
  throw new Error("boom");
};

async function withoutAwait() {
  try {
    return fail();
  } catch {
    return "handled";
  }
}

async function withAwait() {
  try {
    return await fail();
  } catch {
    return "handled";
  }
}

console.log(await withAwait()); // handled
console.log(await withoutAwait().catch(() => "escaped")); // escaped
```

## Last safety net

Errors nobody caught can be logged globally. This is for **reporting**, not for normal handling.

```js
// Browser
window.addEventListener("error", (event) => report(event.error));
window.addEventListener("unhandledrejection", (event) => report(event.reason));

// Node.js
process.on("unhandledRejection", (reason) => {
  console.error(reason);
  process.exit(1); // the program is in an unknown state
});
```

## Good habits

- Validate input early and throw a clear message.
- Handle an error **where you can do something about it**.
- Show users a friendly message; log the technical details.
- Never swallow an error silently.
