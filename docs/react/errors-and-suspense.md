---
sidebar_position: 6
---

# Error Boundaries & Suspense

## Error Boundaries

An error thrown while **rendering** removes the whole app from the screen. An **error boundary** catches it and shows a fallback for just that part.

React has no hook for this yet, so write one class, or use the `react-error-boundary` package.

```jsx
import { Component } from "react";

class ErrorBoundary extends Component {
  state = { error: null };

  static getDerivedStateFromError(error) {
    return { error };
  }

  componentDidCatch(error, info) {
    console.error(error, info.componentStack); // send to your error service
  }

  render() {
    if (this.state.error) {
      return (
        <div role="alert">
          <p>Something went wrong.</p>
          <button onClick={() => this.setState({ error: null })}>Try again</button>
        </div>
      );
    }
    return this.props.children;
  }
}
```

```jsx
<ErrorBoundary>
  <Comments />
</ErrorBoundary>
```

Boundaries do **not** catch errors in event handlers, timers or your own async code. Use `try`/`catch` there.

## Suspense

`<Suspense>` shows a fallback while something inside it is **not ready yet**.

## Lazy loading

`lazy` splits a component into its own file, downloaded only when it is first shown.

```jsx
import { lazy, Suspense, useState } from "react";

const Chart = lazy(() => import("./Chart.jsx")); // needs a default export

function Dashboard() {
  const [show, setShow] = useState(false);

  return (
    <>
      <button onClick={() => setShow(true)}>Show chart</button>
      {show && (
        <ErrorBoundary>
          <Suspense fallback={<p>Loading chart...</p>}>
            <Chart />
          </Suspense>
        </ErrorBoundary>
      )}
    </>
  );
}
```

- Declare `lazy` components **outside** other components.
- The error boundary handles a download that fails. **Try again** is not enough there: React remembers the failed `lazy` import, so reload the page (`window.location.reload()`).

## Reading a promise with `use`

React 19's `use` reads a promise; Suspense shows the fallback until it resolves.

```jsx
import { Suspense, use } from "react";

function Message({ messagePromise }) {
  const message = use(messagePromise);
  return <p>{message}</p>;
}

function Page({ messagePromise }) {
  return (
    <Suspense fallback={<p>Loading...</p>}>
      <Message messagePromise={messagePromise} />
    </Suspense>
  );
}
```

> [!WARNING]
> The promise must be **cached**: created outside the component, by a framework or a data library. A new promise on every render never finishes loading. Suspense does not detect data fetched inside `useEffect`.
