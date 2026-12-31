---
sidebar_position: 4.6
---
# Modules

A **module** is a file with its own scope. Nothing inside it is visible outside unless you **export** it, and you use things from other files by **importing** them.

## ES Modules (the standard)

### Named exports

```js
// tea.js
export const MILK_ML = 100;

export function brew(type) {
  return `Brewing ${type}`;
}

const secretRecipe = "cardamom"; // not exported, stays private
```

```js
// app.js
import { brew, MILK_ML } from "./tea.js";
import { brew as makeTea } from "./tea.js"; // rename
import * as tea from "./tea.js"; // everything as one object

console.log(tea.brew("masala"));
```

### Default export

A file can have **one** default export.

```js
// Kettle.js
export default class Kettle {}
```

```js
import Kettle from "./Kettle.js"; // no braces, any name works
```

| | Named | Default |
| :--- | :--- | :--- |
| How many per file | Many | One |
| Import syntax | `{ name }` | `anyName` |
| Typos | Caught as an error | Silently get a new name |

Named exports are easier to search and rename.

### Re-exporting

An `index.js` file can gather a folder's exports:

```js
// utils/index.js
export { brew } from "./tea.js";
export { default as Kettle } from "./Kettle.js";
```

## Using modules

### In the browser

```html
<script type="module" src="app.js"></script>
```

- The browser requests the path exactly as written, so write the extension: `"./tea.js"`.
- Module scripts are deferred and run in strict mode.
- Top-level `this` is `undefined`, and top-level variables are not added to `window`.
- They must be served over `http://` or `https://` (use a local server while developing), not opened as a `file://`.

### In Node.js

Either add this to `package.json`:

```json
{ "type": "module" }
```

or name the file `.mjs`.

## Things to know

### A module runs only once

However many files import it, it is evaluated one time and they share the same values. This is a simple way to share one database connection or one config object.

### Imports are hoisted

All imports are loaded **before** any line of the file runs.

```js
import "dotenv/config"; // first, so the next module can read process.env
import { connect } from "./db.js";
```

### Imports are read-only live views

```js
// counter.js
export let count = 0;
export const increment = () => count++;

// app.js
import { count, increment } from "./counter.js";
increment();
console.log(count); // 1 (it follows the original)
count = 10; // TypeError: assignment to constant variable
```

### Top-level `await`

Allowed in ES modules:

```javascript
const value = await Promise.resolve("ready");
console.log(value); // ready
```

### Dynamic `import()`

Load code only when it is needed. It returns a promise.

```js
button.addEventListener("click", async () => {
  const { drawChart } = await import("./chart.js");
  drawChart();
});
```

## CommonJS (the older Node.js system)

```js
// tea.cjs
function brew(type) {
  return `Brewing ${type}`;
}
module.exports = { brew };

// app.cjs
const { brew } = require("./tea.cjs");
```

| | ES Modules | CommonJS |
| :--- | :--- | :--- |
| Syntax | `import` / `export` | `require` / `module.exports` |
| Loading | Analysed before running | While running |
| `__dirname` | `import.meta.dirname` (Node 20.11+) | `__dirname` |
| Works in browsers | Yes | No |

- ES modules can import CommonJS modules.
- Recent Node.js versions can also `require()` an ES module, as long as it has no top-level `await`.

**For new code, use ES modules.**

## Packages and npm

```bash
npm init -y          # creates package.json
npm install express  # a dependency
npm install -D vitest # only needed while developing
```

```js
import express from "express"; // no "./": it comes from node_modules
```

- `package.json` lists what your project needs.
- The lock file (`package-lock.json`) records exact versions. Commit it.
- Don't commit `node_modules`.
