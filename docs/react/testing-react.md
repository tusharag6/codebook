---
sidebar_position: 7
---

# Testing React

**React Testing Library** tests components the way a person uses them: find things by their text and role, click, type, and check what appears.

## Setup (Vite + Vitest)

```bash
npm install -D vitest jsdom @testing-library/react @testing-library/user-event @testing-library/jest-dom
```

```js
// vite.config.js
export default defineConfig({
  plugins: [react()],
  test: { environment: "jsdom", setupFiles: "./src/setupTests.js" },
});
```

```js
// src/setupTests.js
import "@testing-library/jest-dom/vitest";
import { cleanup } from "@testing-library/react";
import { afterEach } from "vitest";

afterEach(cleanup); // empty the page between tests
```

## A first test

```jsx
// Counter.jsx
import { useState } from "react";

export default function Counter() {
  const [count, setCount] = useState(0);
  return <button onClick={() => setCount(count + 1)}>Cups: {count}</button>;
}
```

```jsx
// Counter.test.jsx
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { expect, test } from "vitest";
import Counter from "./Counter.jsx";

test("counts clicks", async () => {
  const user = userEvent.setup();
  render(<Counter />);

  await user.click(screen.getByRole("button", { name: /cups: 0/i }));

  expect(screen.getByRole("button")).toHaveTextContent("Cups: 1");
});
```

## Finding elements

Prefer them in this order:

1. `getByRole` (button, heading, textbox) with a `name`
2. `getByLabelText` (form fields)
3. `getByText`
4. `getByTestId` (last resort)

| Prefix | If not found | Use for |
| :--- | :--- | :--- |
| `getBy` | Throws | It should be there now |
| `queryBy` | Returns `null` | Asserting it is **absent** |
| `findBy` | Waits, then throws | It appears later |

## Testing a form and async work

```jsx
// Subscribe.test.jsx
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { expect, test, vi } from "vitest";
import Subscribe from "./Subscribe.jsx";

test("saves a valid email", async () => {
  const user = userEvent.setup();
  const save = vi.fn().mockResolvedValue(undefined); // fake server call
  render(<Subscribe save={save} />);

  await user.type(screen.getByLabelText("Email"), "t@example.com");
  await user.click(screen.getByRole("button", { name: "Subscribe" }));

  expect(await screen.findByRole("status")).toHaveTextContent("Subscribed!");
  expect(save).toHaveBeenCalledWith("t@example.com");
});
```

(`Subscribe` is the component from [Forms](forms.md).)

## Good habits

- Test behaviour, not state or component internals.
- Fake the network (for example with **Mock Service Worker**), not React.
- If an element is hard to find by role or label, it is probably hard to use with a screen reader too.
