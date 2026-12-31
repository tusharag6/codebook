---
sidebar_position: 2.5
---

# Forms

## Controlled inputs

React state holds the value; the input only shows it.

```jsx
import { useState } from "react";

function OrderForm({ onOrder }) {
  const [name, setName] = useState("");
  const [sugar, setSugar] = useState("1");
  const [error, setError] = useState("");

  function handleSubmit(event) {
    event.preventDefault(); // no page reload
    if (name.trim().length < 2) {
      setError("Enter your name");
      return;
    }
    setError("");
    onOrder({ name: name.trim(), sugar: Number(sugar) });
    setName("");
  }

  return (
    <form onSubmit={handleSubmit}>
      <label>
        Name
        <input value={name} onChange={(e) => setName(e.target.value)} />
      </label>
      <label>
        Sugar
        <select value={sugar} onChange={(e) => setSugar(e.target.value)}>
          <option value="0">None</option>
          <option value="1">One</option>
          <option value="2">Two</option>
        </select>
      </label>
      {error && <p role="alert">{error}</p>}
      <button>Order</button>
    </form>
  );
}
```

- Use it when the UI depends on the value **while typing** (live preview, instant validation).
- Checkboxes use `checked`, not `value`.
- `value` without `onChange` makes the input read-only.

## Uncontrolled inputs

The DOM holds the value; you read it on submit. Less code.

```jsx
function SearchForm({ onSearch }) {
  function handleSubmit(event) {
    event.preventDefault();
    const data = new FormData(event.currentTarget);
    onSearch(data.get("q"));
  }

  return (
    <form onSubmit={handleSubmit}>
      <input name="q" defaultValue="" aria-label="Search" />
      <button>Search</button>
    </form>
  );
}
```

## React 19: Actions

Pass a function to `<form action={...}>`. React calls it with the `FormData`, and **`useActionState`** tracks the result and the pending state for you.

```jsx
import { useActionState } from "react";

export default function Subscribe({ save }) {
  const [state, formAction, isPending] = useActionState(async (previous, formData) => {
    const email = formData.get("email");
    if (!email.includes("@")) return { error: "Enter a valid email", email };

    try {
      await save(email);
      return { message: "Subscribed!" };
    } catch {
      return { error: "Could not subscribe, try again", email };
    }
  }, {});

  return (
    <form action={formAction}>
      <input name="email" aria-label="Email" defaultValue={state.email} />
      <button disabled={isPending}>{isPending ? "Saving..." : "Subscribe"}</button>
      {state.error && <p role="alert">{state.error}</p>}
      {state.message && <p role="status">{state.message}</p>}
    </form>
  );
}
```

- No `preventDefault` and no `isLoading` state of your own.
- After the action, React **resets** uncontrolled fields. Return the value and use it as `defaultValue` to keep it on errors.

`useFormStatus` (from `react-dom`) lets a button **inside** the form know it is submitting:

```jsx
import { useFormStatus } from "react-dom";

function SubmitButton() {
  const { pending } = useFormStatus();
  return <button disabled={pending}>{pending ? "Sending..." : "Send"}</button>;
}
```

## Big forms

For many fields and complex rules, use **React Hook Form** with a **Zod** schema. Always validate on the server too.
