---
sidebar_position: 3.2
---

# Effects & Data Fetching

An **effect** synchronises your component with something **outside** React: a server, a timer, a browser API.

## You might not need an effect

| Need | Do this instead |
| :--- | :--- |
| A value calculated from props or state | Calculate it during render |
| React to a click or submit | Put the code in the event handler |
| Reset state when an id changes | Give the component a `key` |

## Cleanup

Whatever an effect starts, its cleanup should stop. The cleanup runs before the effect runs again, and when the component is removed.

```jsx
import { useEffect, useState } from "react";

function Clock() {
  const [now, setNow] = useState(new Date());

  useEffect(() => {
    const id = setInterval(() => setNow(new Date()), 1000);
    return () => clearInterval(id);
  }, []);

  return <p>{now.toLocaleTimeString()}</p>;
}
```

> [!NOTE]
> In development, **StrictMode** runs every effect twice (start, clean up, start) to expose missing cleanup.

## Fetching data

A correct fetch handles **four** things: loading, error, success, and an old response arriving late.

```jsx
import { useEffect, useState } from "react";

function useJson(url) {
  const [result, setResult] = useState({ url: null, data: null, error: null });

  useEffect(() => {
    const controller = new AbortController();

    fetch(url, { signal: controller.signal })
      .then((response) => {
        if (!response.ok) throw new Error(`Request failed: ${response.status}`);
        return response.json();
      })
      .then((data) => setResult({ url, data, error: null }))
      .catch((error) => {
        if (error.name !== "AbortError") setResult({ url, data: null, error });
      });

    return () => controller.abort(); // url changed or component removed
  }, [url]);

  // While the answer for this url has not arrived, we are loading
  const loading = result.url !== url;
  return { loading, data: loading ? null : result.data, error: loading ? null : result.error };
}

function User({ id }) {
  const { loading, data, error } = useJson(`/api/users/${id}`);

  if (loading) return <p>Loading...</p>;
  if (error) return <p role="alert">{error.message}</p>;
  return <h2>{data.name}</h2>;
}
```

## TanStack Query

Real apps also need **caching**, sharing one request between components, refetching and retries. A library does that well.

```bash
npm install @tanstack/react-query
```

```jsx
import { QueryClient, QueryClientProvider, useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

const queryClient = new QueryClient();

const getTeas = async ({ signal }) => {
  const response = await fetch("/api/teas", { signal });
  if (!response.ok) throw new Error("Could not load teas");
  return response.json();
};

function Teas() {
  const client = useQueryClient();
  const { data, isPending, error } = useQuery({ queryKey: ["teas"], queryFn: getTeas });

  const addTea = useMutation({
    mutationFn: async (name) => {
      const response = await fetch("/api/teas", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name }),
      });
      if (!response.ok) throw new Error("Could not add tea");
    },
    onSuccess: () => client.invalidateQueries({ queryKey: ["teas"] }), // refetch the list
  });

  if (isPending) return <p>Loading...</p>;
  if (error) return <p role="alert">{error.message}</p>;

  return (
    <>
      <button disabled={addTea.isPending} onClick={() => addTea.mutate("Lemon Tea")}>
        Add
      </button>
      <ul>
        {data.map((tea) => (
          <li key={tea.id}>{tea.name}</li>
        ))}
      </ul>
    </>
  );
}

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <Teas />
    </QueryClientProvider>
  );
}
```

- **`queryKey`** names the data. Include everything the request depends on: `["tea", id]`.
- **Server data** belongs in a query cache; **UI state** (open menu, typed text) belongs in `useState`.

Frameworks such as Next.js and React Router also load data before the page renders.
