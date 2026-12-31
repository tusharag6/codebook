---
sidebar_position: 3.5
---
# Browser Basics

Things you need on almost every web page: running code at the right time, handling forms, and saving data in the browser.

## When does your script run?

The browser reads HTML from top to bottom. A normal `<script>` **stops** that reading, runs, and then continues. If it runs before an element exists, `querySelector` returns `null`.

| How you load it | When it runs |
| :--- | :--- |
| `<script src="app.js">` | Immediately, blocking the page |
| `<script src="app.js" defer>` | After the HTML is parsed, in order |
| `<script src="app.js" async>` | As soon as it downloads, in any order |
| `<script type="module" src="app.js">` | Deferred by default |

```html
<head>
  <script src="app.js" defer></script>
</head>
```

You may also see the event version:

```js
document.addEventListener("DOMContentLoaded", () => {
  // the HTML is parsed, elements can be selected
});
```

- `DOMContentLoaded`: the HTML is ready.
- `load` (on `window`): images and stylesheets are ready too.

## Forms

Listen to the form's **`submit`** event, not the button's click. Then Enter works too.

```html
<form id="order">
  <label>Name <input name="name" required minlength="2" /></label>
  <label>Cups <input name="cups" type="number" min="1" max="10" value="1" /></label>
  <button>Order</button>
</form>
<p id="message" role="status"></p>

<script>
  const form = document.querySelector("#order");
  const message = document.querySelector("#message");

  form.addEventListener("submit", (event) => {
    event.preventDefault(); // stop the page from reloading

    const data = new FormData(form);
    const order = Object.fromEntries(data); // { name: "...", cups: "1" }
    order.cups = Number(order.cups); // text and number inputs give strings

    message.textContent = `${order.cups} chai for ${order.name}`;
    form.reset();
  });
</script>
```

- `FormData` reads the fields that have a `name`. Disabled fields and unticked checkboxes are skipped, and file inputs give `File` objects.
- `textContent`, never `innerHTML`, for anything the user typed.

## Validation

### Built into HTML

| Attribute | Checks |
| :--- | :--- |
| `required` | Not empty |
| `type="email"`, `type="url"` | The format |
| `min`, `max`, `step` | Numbers and dates |
| `minlength`, `maxlength` | Text length |
| `pattern="[0-9]{6}"` | A regular expression |

The browser blocks `submit` and shows a message by itself.

### Your own rules

```js
const password = document.querySelector("#password");
const confirm = document.querySelector("#confirm");

function checkMatch() {
  const same = confirm.value === password.value;
  confirm.setCustomValidity(same ? "" : "Passwords do not match");
}

// both fields: the user may go back and change the first one
password.addEventListener("input", checkMatch);
confirm.addEventListener("input", checkMatch);
```

`setCustomValidity` with a non-empty string marks the field invalid. An empty string clears it.

> [!WARNING]
> Browser validation is for **user experience** only. Anyone can send a request without your page, so the **server must validate again**.

## Useful events

| Event | Fires when |
| :--- | :--- |
| `input` | The value changes (every keystroke) |
| `change` | The change is committed (e.g. leaving the field) |
| `submit` | The form is submitted |
| `keydown` | A key is pressed (`event.key`) |
| `focus` / `blur` | A field gains or loses focus |

### Listener options

```js
button.addEventListener("click", handler, { once: true }); // runs one time
window.addEventListener("scroll", onScroll, { passive: true }); // promises not to block scrolling

// Remove many listeners at once
const controller = new AbortController();
window.addEventListener("resize", onResize, { signal: controller.signal });
window.addEventListener("keydown", onKey, { signal: controller.signal });
controller.abort(); // both removed
```

`removeEventListener` only works with the **same function** you added, so an inline arrow function can't be removed that way.

## Debounce

Events like `input` fire very often. **Debouncing** waits until the user stops.

```javascript
function debounce(fn, delay) {
  let timer;
  return (...args) => {
    clearTimeout(timer);
    timer = setTimeout(() => fn(...args), delay);
  };
}

const search = debounce((text) => console.log("searching:", text), 50);

search("c");
search("ch");
search("chai"); // only this one runs: "searching: chai"
```

## `localStorage` and `sessionStorage`

Small key–value storage inside the browser.

| | `localStorage` | `sessionStorage` |
| :--- | :--- | :--- |
| Lives until | You delete it | The tab is closed |
| Shared between tabs | Yes (same origin) | No |

Both store **strings only**, so use JSON for objects.

```js
const cart = [{ name: "Masala Chai", qty: 2 }];

localStorage.setItem("cart", JSON.stringify(cart));
const saved = JSON.parse(localStorage.getItem("cart") ?? "[]");
localStorage.removeItem("cart");
```

Reading can fail if someone changed the value by hand, or storage is blocked:

```js
function load(key, fallback) {
  try {
    const value = localStorage.getItem(key);
    return value === null ? fallback : JSON.parse(value);
  } catch {
    return fallback;
  }
}
```

> [!CAUTION]
> Never store passwords or tokens that matter in `localStorage`. Any script on your page (including an XSS attack) can read it. Use `httpOnly` cookies for login tokens.
