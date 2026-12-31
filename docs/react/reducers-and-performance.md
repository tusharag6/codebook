---
sidebar_position: 3.4
---

# Reducers & Performance

## `useReducer`

When several actions change the same state, put all the update logic in one function: the **reducer**. It receives the current state and an **action**, and returns the **new** state.

```jsx
import { useReducer } from "react";

function cartReducer(cart, action) {
  switch (action.type) {
    case "added": {
      const found = cart.find((item) => item.name === action.name);
      return found
        ? cart.map((item) => (item === found ? { ...item, qty: item.qty + 1 } : item))
        : [...cart, { name: action.name, qty: 1 }];
    }
    case "removed":
      return cart.filter((item) => item.name !== action.name);
    case "cleared":
      return [];
    default:
      throw new Error(`Unknown action: ${action.type}`);
  }
}

function Cart() {
  const [cart, dispatch] = useReducer(cartReducer, []);

  return (
    <>
      <button onClick={() => dispatch({ type: "added", name: "Chai" })}>Add chai</button>
      <button onClick={() => dispatch({ type: "cleared" })}>Clear</button>
      <ul>
        {cart.map((item) => (
          <li key={item.name}>
            {item.name} x {item.qty}
          </li>
        ))}
      </ul>
    </>
  );
}
```

- A reducer is **pure**: no fetching, no timers, no changing the old state.
- Being a plain function, it is easy to test.
- Simple state: `useState`. Many related updates: `useReducer`.

## When does a component re-render?

1. Its own state changes.
2. Its parent re-renders.
3. A context it reads changes.

A re-render is usually cheap. **Measure first** (React DevTools Profiler) before optimising.

## `useMemo`

Remembers the **result** of a calculation until a dependency changes.

```jsx
import { useMemo, useState } from "react";

function Search({ items }) {
  const [query, setQuery] = useState("");
  const [dark, setDark] = useState(false);

  // toggling the theme does not filter the list again
  const matches = useMemo(
    () => items.filter((item) => item.toLowerCase().includes(query.toLowerCase())),
    [items, query]
  );

  return (
    <div className={dark ? "dark" : ""}>
      <button onClick={() => setDark(!dark)}>Theme</button>
      <input value={query} onChange={(e) => setQuery(e.target.value)} aria-label="Search" />
      <p>{matches.length} results</p>
    </div>
  );
}
```

## `memo`, `useCallback`, `useMemo`

| Tool | Remembers |
| :--- | :--- |
| `memo(Component)` | Skips a re-render if props are the same |
| `useMemo` | A value |
| `useCallback` | A function |

`memo` compares props with `Object.is`, so a new object or function on each render defeats it. That is where the other two help. See [React Hooks](react-hooks.md).

## Cheaper fixes, try these first

- **Move state down** to the component that uses it.
- **Pass content as `children`**, so it is not re-created when the wrapper's state changes.
- Render long lists with **virtualisation** (only the visible rows).
- The [React Compiler](https://react.dev/learn/react-compiler) adds memoization for you.
