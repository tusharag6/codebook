---
sidebar_position: 4.2
---
# Async Patterns

[Async Code](async.md) explains promises and `async`/`await`. This page is about using them well.

For the examples, here is a fake "server call" that resolves (or fails) after some time:

```javascript
const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function brew(name, ms, fail = false) {
  await wait(ms);
  if (fail) throw new Error(`${name} failed`);
  return `${name} ready`;
}
```

## Sequential vs Parallel

Each `await` waits before the next line starts.

```javascript
const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
const brew = async (name, ms) => (await wait(ms), `${name} ready`);

// Sequential: about 100 + 100 = 200 ms
console.time("sequential");
await brew("chai", 100);
await brew("coffee", 100);
console.timeEnd("sequential");

// Parallel: both start at once, about 100 ms
console.time("parallel");
const [chai, coffee] = await Promise.all([brew("chai", 100), brew("coffee", 100)]);
console.timeEnd("parallel");
console.log(chai, "|", coffee); // chai ready | coffee ready
```

Use sequential only when the second call **needs** the first result.

### `await` inside loops

```javascript
const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
const save = async (n) => (await wait(20), n * 10);

// one after another
for (const n of [1, 2, 3]) {
  console.log(await save(n)); // 10, 20, 30
}

// all together
const results = await Promise.all([1, 2, 3].map(save));
console.log(results); // [10, 20, 30]
```

> `array.forEach(async ...)` does **not** wait for anything. Use `for...of` or `Promise.all`.

## The Four Combinators

| Method | Resolves when | Rejects when |
| :--- | :--- | :--- |
| `Promise.all` | **All** succeed | **Any one** fails |
| `Promise.allSettled` | All finish (success or not) | Never |
| `Promise.race` | The **first** one finishes, if it succeeds | The first one finishes and it failed |
| `Promise.any` | The **first success** | **All** fail |

```javascript
const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
async function brew(name, ms, fail = false) {
  await wait(ms);
  if (fail) throw new Error(`${name} failed`);
  return `${name} ready`;
}

try {
  await Promise.all([brew("chai", 20), brew("coffee", 10, true)]);
} catch (error) {
  console.log(error.message); // coffee failed
}

const settled = await Promise.allSettled([brew("chai", 10), brew("coffee", 10, true)]);
console.log(settled.map((r) => r.status)); // ["fulfilled", "rejected"]

const fastest = await Promise.race([brew("slow", 50), brew("fast", 10)]);
console.log(fastest); // fast ready

const firstSuccess = await Promise.any([brew("a", 10, true), brew("b", 20)]);
console.log(firstSuccess); // b ready
```

- A dashboard with independent widgets: `allSettled`.
- A page that needs user **and** orders: `all`.
- Several mirrors of the same file: `any`.

> When `Promise.all` rejects, the other operations **keep running**. It only stops waiting for them.

## `fetch` in Detail

### GET

```javascript
const response = await fetch("https://jsonplaceholder.typicode.com/todos/1");

console.log(response.status); // 200
console.log(response.ok); // true (status 200-299)

const todo = await response.json();
console.log(todo.id); // 1
```

### POST

```javascript
const response = await fetch("https://jsonplaceholder.typicode.com/posts", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ title: "Chai", userId: 1 }),
});

console.log(response.status); // 201
console.log((await response.json()).title); // Chai
```

### Query strings

Don't glue strings together: `URLSearchParams` escapes special characters for you.

```javascript
const params = new URLSearchParams({ q: "masala & ginger", page: 2 });
console.log(`/search?${params}`); // /search?q=masala+%26+ginger&page=2
```

### A small helper

`fetch` does not reject on HTTP error statuses (it does on network errors, aborts and invalid requests). A `404` still gives you a `Response`, so check `response.ok`.

```javascript
async function getJson(url, options) {
  const response = await fetch(url, options);
  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`);
  }
  return response.json();
}

try {
  await getJson("https://jsonplaceholder.typicode.com/todos/999999");
} catch (error) {
  console.log(error.message); // Request failed: 404
}
```

## Cancelling: `AbortController`

```javascript
const controller = new AbortController();
const request = fetch("https://jsonplaceholder.typicode.com/todos", { signal: controller.signal });

controller.abort(); // user navigated away

try {
  await request;
} catch (error) {
  console.log(error.name); // AbortError
}
```

### Timeouts

`fetch` can wait a very long time. Give it a limit:

```javascript
try {
  await fetch("https://jsonplaceholder.typicode.com/todos", { signal: AbortSignal.timeout(1) });
} catch (error) {
  console.log(error.name); // TimeoutError
}
```

### "Latest request wins"

In a search box, an old slow response must not replace a newer one.

```js
let controller;

async function search(text) {
  controller?.abort(); // cancel the previous search
  controller = new AbortController();

  try {
    const response = await fetch(`/search?q=${encodeURIComponent(text)}`, {
      signal: controller.signal,
    });
    if (!response.ok) throw new Error(`Request failed: ${response.status}`);
    render(await response.json());
  } catch (error) {
    if (error.name !== "AbortError") showError(error);
  }
}
```

## Retrying

Retry temporary failures, waiting longer each time (**exponential backoff**).

```javascript
const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function retry(task, attempts = 3, delay = 10) {
  for (let attempt = 1; ; attempt++) {
    try {
      return await task();
    } catch (error) {
      if (attempt === attempts) throw error;
      await wait(delay * 2 ** (attempt - 1)); // 10, 20, 40...
    }
  }
}

let calls = 0;
const result = await retry(async () => {
  calls++;
  if (calls < 3) throw new Error("busy");
  return "served";
});

console.log(result, calls); // served 3
```

Only retry requests that are safe to repeat. Retrying a payment `POST` can charge twice.

## Limiting how many run at once

1000 parallel requests can overload a server.

```javascript
async function inBatches(items, size, task) {
  const results = [];
  for (let i = 0; i < items.length; i += size) {
    const batch = items.slice(i, i + size);
    results.push(...(await Promise.all(batch.map((item) => task(item)))));
  }
  return results;
}

console.log(await inBatches([1, 2, 3, 4, 5], 2, async (n) => n * 2)); // [2, 4, 6, 8, 10]
```

## Turning callbacks into promises

```javascript
const delay = (ms, value) =>
  new Promise((resolve) => setTimeout(() => resolve(value), ms));

console.log(await delay(10, "done")); // done
```

In Node.js, many APIs already have promise versions, such as `node:fs/promises` and `node:timers/promises`.
