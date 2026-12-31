---
sidebar_position: 1.5
---

# Rendering Lists & Conditions

A component is a function that returns what the screen should look like. You use plain JavaScript to decide **what** to return.

## Conditional Rendering

- **`if` with an early return**: best for loading and error states.
- **Ternary `? :`**: choose between two things.
- **`&&`**: show something or nothing.

```jsx
function Orders({ loading, orders, isAdmin }) {
  if (loading) return <p>Loading...</p>;

  return (
    <section>
      <h2>{orders.length === 0 ? "No orders yet" : "Your orders"}</h2>
      {isAdmin && <button>Manage</button>}
      {orders.length > 0 && <p>{orders.length} in the queue</p>}
    </section>
  );
}
```

> [!WARNING]
> `{orders.length && <p>...</p>}` renders a **0** on screen when the list is empty. Compare: `orders.length > 0 && ...`.

`false`, `null` and `undefined` render nothing.

## Lists with `map`

```jsx
const menu = [
  { id: "c1", name: "Masala Chai", price: 20 },
  { id: "c2", name: "Ginger Chai", price: 25 },
];

function Menu() {
  return (
    <ul>
      {menu.map((tea) => (
        <li key={tea.id}>
          {tea.name}: ₹{tea.price}
        </li>
      ))}
    </ul>
  );
}
```

## Keys

A **key** tells React which item is which between renders.

- Unique among **siblings**, and **stable**: the same item keeps the same key.
- Use an id from your data.
- The array **index** is only safe when the list never reorders, inserts or deletes. Otherwise the typed text of one row can appear on another.
- Never `key={Math.random()}`: every render would destroy and recreate each row.

Changing the `key` of a component **resets its state**, which is handy:

```jsx
<ProfileForm key={user.id} user={user} />
```

## Updating objects in state

State is **read-only**. Create a new object instead of changing the old one, otherwise React sees the same object and may not re-render.

```jsx
import { useState } from "react";

function Profile() {
  const [user, setUser] = useState({ name: "Tushar", address: { city: "Pune" } });

  const moveTo = (city) => {
    // copy every level you change
    setUser({ ...user, address: { ...user.address, city } });
  };

  return <button onClick={() => moveTo("Delhi")}>{user.address.city}</button>;
}
```

## Updating arrays in state

| Want to | Use | Avoid (changes the original) |
| :--- | :--- | :--- |
| Add | `[...items, item]` | `push`, `unshift` |
| Remove | `items.filter(...)` | `splice`, `pop` |
| Change one | `items.map(...)` | `items[i] = x` |
| Sort | `items.toSorted(...)` | `sort`, `reverse` |

```jsx
import { useState } from "react";

function Todos() {
  const [todos, setTodos] = useState([{ id: 1, text: "Boil water", done: false }]);

  const add = (text) => setTodos((list) => [...list, { id: crypto.randomUUID(), text, done: false }]);
  const toggle = (id) =>
    setTodos((list) => list.map((t) => (t.id === id ? { ...t, done: !t.done } : t)));
  const remove = (id) => setTodos((list) => list.filter((t) => t.id !== id));

  return (
    <>
      <button onClick={() => add("Add tea leaves")}>Add</button>
      <ul>
        {todos.map((todo) => (
          <li key={todo.id}>
            <label>
              <input type="checkbox" checked={todo.done} onChange={() => toggle(todo.id)} />
              {todo.text}
            </label>
            <button onClick={() => remove(todo.id)}>Delete</button>
          </li>
        ))}
      </ul>
    </>
  );
}
```

## Don't store what you can calculate

```jsx
// No extra state for this: work it out while rendering
const remaining = todos.filter((t) => !t.done).length;
```
