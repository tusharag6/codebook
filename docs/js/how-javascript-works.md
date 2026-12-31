---
sidebar_position: 2
---
# How JS Works

JavaScript is a **single-threaded** language: it runs one piece of code at a time, on one **call stack**. Yet it can wait for a server, run timers and respond to clicks without freezing. This page explains how.

## Execution Context

Whenever JavaScript runs code, it runs it inside an **execution context**. Think of it as a box that holds everything that piece of code needs.

- **Global Execution Context**: created once, when your file starts running.
- **Function Execution Context**: created every time a function is **called**.

Each context is built in two phases:

1. **Memory creation phase**: JavaScript scans the code and reserves memory for variables and functions.
   - `var` variables are set to `undefined`.
   - `let` and `const` are reserved but not initialised (the *temporal dead zone*).
   - Function declarations are stored completely.
2. **Execution phase**: the code runs line by line and the variables get their values.

This is why **hoisting** happens:

```javascript
console.log(teaName); // undefined (reserved, no value yet)
console.log(makeTea()); // "Making chai" (functions are ready to use)

var teaName = "Masala";

function makeTea() {
  return "Making chai";
}
```

## Call Stack

The **call stack** is how JavaScript remembers where it is. It works like a stack of plates: the last one put on is the first one taken off (**LIFO**: Last In, First Out).

- Calling a function **pushes** its execution context on the stack.
- Returning from it **pops** it off.

```javascript
function boilWater() {
  console.log("Boiling water");
}

function makeChai() {
  boilWater();
  console.log("Adding tea leaves");
}

makeChai();
```

The stack while this runs:

```
                              | boilWater() |
              | makeChai() |  | makeChai()  |  | makeChai() |
| global |    | global     |  | global      |  | global     |    | global |
  start         makeChai()      boilWater()      it returns       done
```

### Stack Overflow

The stack has a limited size. A function that keeps calling itself fills it up:

```javascript
function forever() {
  return forever();
}

try {
  forever();
} catch (error) {
  console.log(error.name); // RangeError
}
```

A **recursive** function always needs a condition that stops it (the *base case*).

## Blocking the Stack

While something is on the stack, **nothing else can run**: no clicks, no timers, no rendering.

```javascript
function block(ms) {
  const end = Date.now() + ms;
  while (Date.now() < end) {} // busy waiting, don't do this
}

setTimeout(() => console.log("timer"), 0);
block(200);
console.log("finished blocking");
// finished blocking
// timer
```

The timer was set to `0` ms, but it had to wait until the stack was empty.

## The Runtime Around JavaScript

The language itself has no timers and no network. These come from the **runtime** (the browser or Node.js):

| Feature | Provided by |
| :--- | :--- |
| `setTimeout`, `setInterval` | Browser and Node.js |
| `fetch` | Browser and Node.js |
| DOM, click events | Browser |
| Reading files (`fs`) | Node.js |

When you call one of these, the runtime does the waiting **outside** the call stack. When it is done, your callback is placed in a **queue**.

## The Event Loop

The **event loop** is a simple rule that runs forever:

> If the call stack is empty, take the next job from a queue and put it on the stack.

This is the browser model (Node.js has event loop phases, plus a `process.nextTick` queue). Two kinds of queue matter, and they do not have the same priority:

| Queue | What goes in it | Priority |
| :--- | :--- | :--- |
| **Microtask queue** | `.then()` / `.catch()` / `.finally()`, code after `await`, `queueMicrotask()` | Higher: emptied **completely** first |
| **Task queue** (macrotask) | `setTimeout`, `setInterval`, click and other events | Lower: **one** task at a time |

```
  Call Stack                 Web APIs / Node APIs
 +-----------+   calls      +----------------------+
 |           | -----------> | timers, fetch, DOM   |
 |           |              +----------+-----------+
 +-----^-----+                         | done
       |                               v
       |        Microtask queue  [ promise callbacks ]   <- first
       +------- Task queue       [ timers, events ]      <- then
              Event loop
```

### The classic question

```javascript
console.log("1: start");

setTimeout(() => console.log("4: timeout"), 0);

Promise.resolve().then(() => console.log("3: promise"));

console.log("2: end");
```

Output:

```
1: start
2: end
3: promise
4: timeout
```

1. `"start"` and `"end"` are normal (synchronous) code, so they run first.
2. The stack is now empty. All **microtasks** run: `"promise"`.
3. Then one **task**: `"timeout"`.

### `await` splits a function

Code before `await` runs immediately. Code after it is a microtask.

```javascript
async function order() {
  console.log("B: inside, before await");
  await null;
  console.log("D: after await");
}

console.log("A: before call");
order();
console.log("C: after call");
```

Output is `A`, `B`, `C`, `D`.

## Timer delays are a minimum

`setTimeout(fn, 1000)` means "not before 1000 ms", not "exactly at 1000 ms". If the stack is busy, `fn` waits longer.

## Memory and Garbage Collection

- Primitive values and references live with the execution context.
- Objects live in an area called the **heap**.
- When nothing can reach an object any more, the **garbage collector** frees it.

A common **memory leak** is keeping a reference you no longer need: a `setInterval` that is never cleared, or an array that only grows.

## Key Takeaways

- One thread, one call stack.
- Slow synchronous code blocks everything.
- Waiting happens in the runtime, not on the stack.
- Microtasks (promises) always run before the next task (timers, events).
