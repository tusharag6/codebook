---
sidebar_position: 12
---

# Network requests and API typing

Making network calls is a core task in full-stack applications. TypeScript helps ensure your code handles response data and error paths predictably, whether you use Axios or the native Fetch API.

---

## 1. Compile-time types vs runtime responses

TypeScript only checks types during compilation. When your application makes an HTTP request, the incoming JSON payload arrives over the network as unstructured data.

When you annotate a network response with a type, you tell the compiler: "Assume the server returns data in this shape." If the server alters the field names or returns unexpected fields, TypeScript cannot catch that at runtime on its own. Typing network calls provides autocomplete and prevents mistakes within your code, but you must still handle HTTP errors and runtime exceptions defensively.

---

## 2. Typing requests with Axios

Axios provides first-class TypeScript support out of the box without requiring extra `@types` packages.

### Defining data models and typing responses

Start by defining an interface for the payload you expect from the server:

```typescript
import axios from "axios";
import type { AxiosResponse } from "axios";

interface Todo {
  userId: number;
  id: number;
  title: string;
  completed: boolean;
}

const fetchTodo = async (todoId: number): Promise<Todo | null> => {
  try {
    const response: AxiosResponse<Todo> = await axios.get(
      `https://jsonplaceholder.typicode.com/todos/${todoId}`
    );

    // response.data is typed as Todo
    console.log("Todo Title:", response.data.title);
    console.log("Is Completed:", response.data.completed);

    return response.data;
  } catch (error) {
    if (axios.isAxiosError(error)) {
      console.log("Axios error message:", error.message);

      // Server responded with an HTTP status outside the 2xx range
      if (error.response) {
        console.log("HTTP status code:", error.response.status);
        console.log("Server error payload:", error.response.data);
      } else if (error.request) {
        // The request was sent but no response was received (offline or timeout)
        console.log("No response received from server");
      }
    } else if (error instanceof Error) {
      console.log("General error:", error.message);
    }

    return null;
  }
};
```

### Type-safe error handling with axios.isAxiosError

In TypeScript, `catch (error)` binds `error` to the `unknown` type under strict settings. You cannot directly access `error.response` or `error.message` without narrowing the type first.

Axios exports a built-in type guard named `axios.isAxiosError(error)`. When this guard returns `true`, TypeScript narrows `error` to `AxiosError<T>`, unlocking access to:
- **`error.response`**: Contains `status`, `statusText`, `headers`, and typed `data`.
- **`error.request`**: The underlying `XMLHttpRequest` or Node `http.ClientRequest` object.
- **`error.code`**: The error code string (such as `"ERR_NETWORK"` or `"ECONNABORTED"`).

```typescript
interface ApiErrorResponse {
  message: string;
  errorCode: string;
}

try {
  await axios.get("/api/dashboard");
} catch (error) {
  if (axios.isAxiosError<ApiErrorResponse>(error)) {
    if (error.response?.data) {
      // error.response.data is typed as ApiErrorResponse
      console.error(`API Error [${error.response.data.errorCode}]: ${error.response.data.message}`);
    }
  }
}
```

### Typing request bodies (POST / PUT)

When sending data, you can type both the request body and the response:

```typescript
interface CreateTodoPayload {
  title: string;
  userId: number;
}

interface CreateTodoResponse {
  id: number;
  title: string;
  userId: number;
  completed: boolean;
  createdAt: string;
}

async function createTodo(payload: CreateTodoPayload): Promise<CreateTodoResponse> {
  const response = await axios.post<CreateTodoResponse>(
    "https://jsonplaceholder.typicode.com/todos",
    payload
  );

  return response.data;
}
```

---

## 3. Typing requests with native Fetch

The browser and Node 18+ include the standard `fetch` API. Unlike Axios, `fetch` has two distinct behaviors you must account for in TypeScript:

1. **`response.json()` returns `Promise<any>`**: Native `fetch` has no generic type parameter on the request. You must explicitly type the parsed JSON.
2. **`fetch` does not reject on HTTP errors**: A response with status `404 Not Found` or `500 Internal Server Error` still resolves the promise successfully. You must inspect `response.ok` manually.

### Typed fetch pattern

```typescript
interface Todo {
  userId: number;
  id: number;
  title: string;
  completed: boolean;
}

const fetchTodoWithFetch = async (todoId: number): Promise<Todo> => {
  try {
    const response = await fetch(`https://jsonplaceholder.typicode.com/todos/${todoId}`);

    // Check if HTTP status is outside the 200-299 range
    if (!response.ok) {
      throw new Error(`HTTP error! Status: ${response.status} (${response.statusText})`);
    }

    // Cast the parsed body to the expected interface
    const data = (await response.json()) as Todo;
    return data;
  } catch (error) {
    if (error instanceof Error) {
      console.error("Fetch failed:", error.message);
    } else {
      console.error("An unexpected error occurred:", error);
    }
    throw error;
  }
};
```

---

## 4. Comparing Axios and Fetch

| Feature | Axios | Native Fetch |
| :--- | :--- | :--- |
| **Response typing** | `axios.get<T>()` returns `AxiosResponse<T>` | `(await res.json()) as T` manual assertion |
| **HTTP error handling** | Rejects automatically on 4xx/5xx codes | Resolves normally; requires `if (!res.ok)` check |
| **Error type guard** | `axios.isAxiosError(error)` provided | Must use `error instanceof Error` |
| **JSON parsing** | Automatic; available under `response.data` | Manual via `await response.json()` |
| **Install requirement** | Extra dependency (`npm install axios`) | Built-in to modern runtimes |

---

## 5. Building a generic API client

To avoid repeating error checks and status validations across every request, write a generic API client wrapper:

```typescript
interface ApiResponse<T> {
  data: T | null;
  error: string | null;
  status: number;
}

async function typedFetch<T>(
  url: string,
  options?: RequestInit
): Promise<ApiResponse<T>> {
  try {
    // Headers objects, arrays and plain objects all work this way
    const headers = new Headers(options?.headers);
    // only for string (JSON) bodies: fetch sets its own header for FormData
    if (typeof options?.body === "string" && !headers.has("Content-Type")) {
      headers.set("Content-Type", "application/json");
    }

    // headers goes AFTER ...options, or options.headers would replace it
    const response = await fetch(url, { ...options, headers });

    if (!response.ok) {
      return {
        data: null,
        error: `Request failed with status ${response.status}: ${response.statusText}`,
        status: response.status,
      };
    }

    // 204 No Content has no body, and response.json() would fail on it
    const data = response.status === 204 ? null : ((await response.json()) as T);
    return {
      data,
      error: null,
      status: response.status,
    };
  } catch (error) {
    const errorMessage = error instanceof Error ? error.message : "Unknown network error";
    return {
      data: null,
      error: errorMessage,
      status: 0,
    };
  }
}
```

### Using the generic wrapper

```typescript
interface UserProfile {
  id: string;
  name: string;
  email: string;
}

async function loadProfile(userId: string) {
  const result = await typedFetch<UserProfile>(`/api/users/${userId}`);

  if (result.error) {
    console.error("Failed to load profile:", result.error);
    return;
  }

  // result.data is still UserProfile | null here (checking `error`
  // does not narrow `data` with this interface), so we use ?.
  console.log(`Welcome, ${result.data?.name}`);
}
```

A **discriminated union** return type fixes that narrowing: declare the result as `{ ok: true; data: T | null } | { ok: false; error: string }` and check `result.ok` (`null` is the 204 case).

---

## 6. Runtime schema validation

Type assertions like `as Todo` only reassure the compiler. If the backend changes its response schema, your code will fail silently until an undefined property is accessed downstream.

For mission-critical data boundaries, validate network responses at runtime using a validation library such as Zod:

```typescript
import { z } from "zod";

const TodoSchema = z.object({
  userId: z.number(),
  id: z.number(),
  title: z.string(),
  completed: z.boolean(),
});

// Infer the TypeScript type directly from the runtime schema
type Todo = z.infer<typeof TodoSchema>;

async function fetchValidatedTodo(id: number): Promise<Todo> {
  const response = await fetch(`https://jsonplaceholder.typicode.com/todos/${id}`);
  if (!response.ok) {
    throw new Error(`HTTP error: ${response.status}`);
  }

  const rawJson = await response.json();

  // Throws if a field is missing or has the wrong type.
  // Extra fields are silently removed; use z.strictObject() to reject them.
  const validatedData: Todo = TodoSchema.parse(rawJson);
  return validatedData;
}
```
