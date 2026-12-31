---
sidebar_position: 1
---
# HTML

**HTML** (HyperText Markup Language) describes the **structure and meaning** of a page. CSS decides how it looks, JavaScript how it behaves.

## A complete page

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Chai Corner</title>
    <link rel="stylesheet" href="styles.css" />
    <script src="app.js" defer></script>
  </head>
  <body>
    <h1>Chai Corner</h1>
  </body>
</html>
```

- `<!doctype html>` switches on standards mode.
- The **viewport** meta tag makes the page fit phone screens.
- `lang` helps screen readers pronounce the text.

## Elements and attributes

```html
<a href="/menu" title="Our menu">Menu</a>
<img src="chai.jpg" alt="A cup of masala chai" width="400" height="300" />
```

- `href`, `src`, `alt` are **attributes**.
- `alt` describes the image. Use `alt=""` if it is only decoration.
- Setting `width` and `height` stops the page jumping while images load.

## Semantic elements

Use the element that says what the content **is**.

| Element | For |
| :--- | :--- |
| `<header>`, `<footer>` | Top and bottom of a page or section |
| `<nav>` | Navigation links |
| `<main>` | The main content (one per page) |
| `<article>` | Content that stands alone, like a blog post |
| `<section>` | A themed group with a heading |
| `<button>` | Something that **does** an action |
| `<a>` | Something that **goes** somewhere |

A `<div>` or `<span>` means nothing. Use them only for layout.

> [!WARNING]
> A `<div onclick>` is not a button: it can't be reached with the keyboard and screen readers don't announce it.

## Headings, lists and tables

```html
<h1>Menu</h1>
<h2>Hot drinks</h2>
<ul>
  <li>Masala chai</li>
  <li>Ginger chai</li>
</ul>

<table>
  <caption>Prices</caption>
  <tr><th scope="col">Drink</th><th scope="col">Price</th></tr>
  <tr><td>Masala chai</td><td>20</td></tr>
</table>
```

Don't skip heading levels, and don't use tables for layout.

## Forms

```html
<form action="/order" method="post">
  <label for="name">Name</label>
  <input id="name" name="name" autocomplete="name" required />

  <fieldset>
    <legend>Size</legend>
    <label><input type="radio" name="size" value="small" checked /> Small</label>
    <label><input type="radio" name="size" value="large" /> Large</label>
  </fieldset>

  <button>Order</button>
</form>
```

- Every input needs a **label**. A placeholder is not a label.
- `name` is the key that is sent to the server.
- `method="get"` puts values in the URL (search); `post` puts them in the body.

## Accessibility checklist

- [ ] Works with the keyboard only (Tab, Enter, Space)
- [ ] Visible focus outline
- [ ] Images have `alt`, inputs have labels
- [ ] Enough colour contrast
- [ ] Meaning is not shown by colour alone

Native elements give you most of this for free. Use ARIA to fill the gaps, such as `aria-label` when there is no visible label.
