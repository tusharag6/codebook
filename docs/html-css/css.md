---
sidebar_position: 2
---
# CSS

**CSS** (Cascading Style Sheets) controls how HTML looks.

```css
selector {
  property: value;
}
```

## Selectors

| Selector | Matches |
| :--- | :--- |
| `p` | Every paragraph |
| `.card` | Class `card` |
| `#menu` | The element with id `menu` |
| `.card h2` | `h2` anywhere inside a card |
| `.card > h2` | Direct children only |
| `a:hover`, `button:focus-visible` | A state |

## The cascade and specificity

When two rules of the same origin and importance set the same property (and no `@layer` is involved):

1. **Specificity** wins: id > class > element.
2. If equal, the **later** rule wins.

`!important` overrides this and makes styles hard to change. Prefer simple class selectors.

Some properties (`color`, `font`) are **inherited** by children; others (`margin`, `border`) are not.

## The box model

Every element is a box: **content → padding → border → margin**.

```css
*,
*::before,
*::after {
  box-sizing: border-box; /* width includes padding and border */
}
```

## Units

| Unit | Relative to |
| :--- | :--- |
| `px` | Fixed |
| `rem` | Root font size (respects user settings) |
| `em` | Element's font size (in `font-size`: the parent's) |
| `%` | Depends on the property, often the parent |
| `vw`, `dvh` | Viewport |

## Flexbox: one direction

```css
.navbar {
  display: flex;
  justify-content: space-between; /* along the main axis */
  align-items: center; /* across it */
  gap: 1rem;
  flex-wrap: wrap;
}

.navbar .search {
  flex: 1; /* take the free space */
}
```

Centering anything:

```css
.center {
  display: flex;
  justify-content: center;
  align-items: center;
}
```

## Grid: rows and columns

```css
.cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(16rem, 100%), 1fr));
  gap: 1rem;
}
```

As many columns as fit, with no media query.

## Position

| Value | Behaviour |
| :--- | :--- |
| `static` | Normal flow (default) |
| `relative` | Nudged from its place; anchor for children |
| `absolute` | Placed against the nearest positioned ancestor |
| `fixed` | Stays on screen |
| `sticky` | Scrolls, then sticks (needs e.g. `top: 0`) |

## Responsive design

Write styles for phones first, then add to them for bigger screens.

```css
.layout {
  display: grid;
  gap: 1rem;
}

@media (min-width: 48rem) {
  .layout {
    grid-template-columns: 16rem 1fr;
  }
}

img {
  max-width: 100%;
  height: auto;
}

h1 {
  font-size: clamp(1.5rem, 1rem + 2vw, 3rem); /* min, preferred, max */
}
```

## Variables and dark mode

```css
:root {
  --bg: #fff;
  --text: #111;
}

@media (prefers-color-scheme: dark) {
  :root {
    --bg: #111;
    --text: #eee;
  }
}

body {
  background: var(--bg);
  color: var(--text);
}
```

## Motion

```css
.button {
  transition: transform 150ms ease;
}

.button:hover {
  transform: translateY(-2px);
}

@media (prefers-reduced-motion: reduce) {
  *,
  *::before,
  *::after {
    transition: none !important;
    animation: none !important;
  }
}
```

Animating `transform` and `opacity` is cheap; animating `width` or `top` recalculates the layout.
