---
sidebar_position: 13
---

# TypeScript in React

Using TypeScript with React ensures that components receive valid props, state transitions remain predictable, and DOM event handlers interact with the correct element types.

---

## 1. Component props

Define props using either an `interface` or a `type` alias. Avoid using `React.FC` or `React.FunctionComponent` in modern React, because standard function signatures provide better type inference for generics and default props.

### Basic props and optional fields

```tsx
interface ButtonProps {
  label: string;
  variant?: "primary" | "secondary" | "danger";
  disabled?: boolean;
  onClick: (event: React.MouseEvent<HTMLButtonElement>) => void;
}

export function Button({
  label,
  variant = "primary",
  disabled = false,
  onClick,
}: ButtonProps) {
  return (
    <button
      className={`btn btn-${variant}`}
      disabled={disabled}
      onClick={onClick}
    >
      {label}
    </button>
  );
}
```

### Extending native HTML attributes

When building design system components, extend the native HTML element attributes so the component accepts standard properties like `id`, `aria-label`, or `tabIndex` without manually declaring each one:

```tsx
interface CustomInputProps extends React.ComponentPropsWithoutRef<"input"> {
  label: string;
  errorMessage?: string;
}

export function CustomInput({ label, errorMessage, ...rest }: CustomInputProps) {
  return (
    <div className="input-group">
      <label>{label}</label>
      <input className={errorMessage ? "input-error" : "input-default"} {...rest} />
      {errorMessage && <span className="error-text">{errorMessage}</span>}
    </div>
  );
}
```

Using `React.ComponentPropsWithoutRef<"input">` excludes the `ref` prop, preventing subtle ref forwarding type mismatches.

---

## 2. Typing children and slots

React provides different types for component children depending on what content you accept:

| Type | Allowed values | Common use case |
| :--- | :--- | :--- |
| `React.ReactNode` | JSX, strings, numbers, fragments, booleans, `null`, `undefined` | Standard component wrapper or container |
| `React.ReactElement` | Only a valid JSX element (objects returned by `React.createElement`) | When the parent needs to clone or inspect child props |
| `PropsWithChildren<P>` | Utility combining `P` with `children?: React.ReactNode` | Quick prop extension for simple containers |

### Using ReactNode for layouts

```tsx
interface CardProps {
  title: string;
  children: React.ReactNode;
  footer?: React.ReactNode;
}

export function Card({ title, children, footer }: CardProps) {
  return (
    <div className="card">
      <header className="card-header">
        <h3>{title}</h3>
      </header>
      <div className="card-body">{children}</div>
      {footer && <footer className="card-footer">{footer}</footer>}
    </div>
  );
}
```

### Render props

When children are passed as a function that receives data:

```tsx
interface DataListProps<T> {
  items: T[];
  children: (item: T, index: number) => React.ReactNode;
}

export function DataList<T>({ items, children }: DataListProps<T>) {
  return <ul>{items.map((item, index) => children(item, index))}</ul>;
}
```

---

## 3. Typing state with useState

TypeScript infers the type of state when you pass a primitive initial value:

```tsx
// Inferred as number
const [count, setCount] = useState(0);

// Inferred as string
const [username, setUsername] = useState("");

// Inferred as boolean
const [isOpen, setIsOpen] = useState(false);
```

### Explicit type parameters for unions

When state changes across discrete string literals, provide the type parameter explicitly:

```tsx
type RequestStatus = "idle" | "loading" | "success" | "error";

const [status, setStatus] = useState<RequestStatus>("idle");

// Error: Type '"failed"' is not assignable to type 'RequestStatus'.
setStatus("failed");
```

### Nullable state for asynchronous data

When data starts as empty and loads asynchronously, use a union with `null`:

```tsx
interface User {
  id: string;
  email: string;
  displayName: string;
}

export function UserProfile() {
  const [user, setUser] = useState<User | null>(null);

  useEffect(() => {
    fetch("/api/me")
      .then((res) => res.json())
      .then((data: User) => setUser(data));
  }, []);

  if (!user) {
    return <p>Loading user profile...</p>;
  }

  // TypeScript narrows user to User (non-null) here
  return (
    <div>
      <h2>{user.displayName}</h2>
      <p>{user.email}</p>
    </div>
  );
}
```

---

## 4. Events and forms

React uses synthetic event wrappers around native browser events. Always import or qualify the event types from the `React` namespace.

### Common synthetic event types

- **`React.MouseEvent<T>`**: Click, mouse enter, mouse leave on element `T`.
- **`React.ChangeEvent<T>`**: Value changes on input, textarea, or select element `T`.
- **`React.FormEvent<T>`**: Form submission or reset on element `T`.
- **`React.KeyboardEvent<T>`**: Keydown, keyup, keypress on element `T`.
- **`React.FocusEvent<T>`**: Focus and blur events on element `T`.

### Inline vs extracted event handlers

When writing an event handler inline, TypeScript infers the event type automatically:

```tsx
<input onChange={(e) => console.log(e.target.value)} />
```

When extracting the handler to a separate function, you must type the event parameter explicitly:

```tsx
export function SearchBox() {
  const [query, setQuery] = useState("");

  const handleChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    setQuery(event.target.value);
  };

  const handleKeyDown = (event: React.KeyboardEvent<HTMLInputElement>) => {
    if (event.key === "Enter") {
      console.log("Searching for:", query);
    }
  };

  return (
    <input
      type="text"
      value={query}
      onChange={handleChange}
      onKeyDown={handleKeyDown}
      placeholder="Search..."
    />
  );
}
```

### Complete typed form example

```tsx
interface FeedbackFormData {
  fullName: string;
  rating: number;
  comments: string;
  subscribe: boolean;
}

export function FeedbackForm() {
  const [formState, setFormState] = useState<FeedbackFormData>({
    fullName: "",
    rating: 5,
    comments: "",
    subscribe: false,
  });

  const handleTextInput = (
    event: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>
  ) => {
    const { name, value } = event.target;
    setFormState((prev) => ({ ...prev, [name]: value }));
  };

  const handleCheckbox = (event: React.ChangeEvent<HTMLInputElement>) => {
    const { name, checked } = event.target;
    setFormState((prev) => ({ ...prev, [name]: checked }));
  };

  const handleSubmit = (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    console.log("Submitting feedback:", formState);
  };

  return (
    <form onSubmit={handleSubmit}>
      <input
        type="text"
        name="fullName"
        value={formState.fullName}
        onChange={handleTextInput}
        placeholder="Full name"
      />
      <textarea
        name="comments"
        value={formState.comments}
        onChange={handleTextInput}
        placeholder="Your comments"
      />
      <label>
        <input
          type="checkbox"
          name="subscribe"
          checked={formState.subscribe}
          onChange={handleCheckbox}
        />
        Subscribe to updates
      </label>
      <button type="submit">Submit Feedback</button>
    </form>
  );
}
```

---

## 5. Hooks in depth

### useRef

`useRef` has two distinct uses in React, and TypeScript types them differently based on how you initialize the ref:

#### 1. DOM element references

When attaching a ref to a JSX DOM element, initialize it with `null`:

```tsx
export function AutoFocusInput() {
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    // inputRef.current is HTMLInputElement | null
    inputRef.current?.focus();
  }, []);

  return <input ref={inputRef} type="text" />;
}
```

When initialized as `useRef<HTMLInputElement>(null)`, the type of `inputRef.current` is `HTMLInputElement | null`, so check it before calling `.focus()`. React sets it for you, so don't assign to it yourself. (With React 18 types the compiler stopped you; with React 19 types it is allowed, so this is now a rule you follow, not one that is enforced.)

#### 2. Mutable instance values

To store a value that persists between renders without causing a re-render (such as a timer ID), include the "empty" case in the type and pass the starting value:

```tsx
export function Timer() {
  const [seconds, setSeconds] = useState(0);
  const intervalRef = useRef<number | null>(null);

  const startTimer = () => {
    if (intervalRef.current !== null) return;

    intervalRef.current = window.setInterval(() => {
      setSeconds((prev) => prev + 1);
    }, 1000);
  };

  const stopTimer = () => {
    if (intervalRef.current !== null) {
      clearInterval(intervalRef.current);
      intervalRef.current = null;
    }
  };

  return (
    <div>
      <p>Elapsed: {seconds}s</p>
      <button onClick={startTimer}>Start</button>
      <button onClick={stopTimer}>Stop</button>
    </div>
  );
}
```

### useReducer with discriminated unions

Using `useReducer` with discriminated unions produces strict, exhaustively checked state machines:

```tsx
interface CounterState {
  count: number;
  lastUpdated: Date | null;
}

type CounterAction =
  | { type: "increment"; amount: number }
  | { type: "decrement"; amount: number }
  | { type: "reset" };

function counterReducer(
  state: CounterState,
  action: CounterAction
): CounterState {
  switch (action.type) {
    case "increment":
      return { count: state.count + action.amount, lastUpdated: new Date() };
    case "decrement":
      return { count: state.count - action.amount, lastUpdated: new Date() };
    case "reset":
      return { count: 0, lastUpdated: new Date() };
    default: {
      // Exhaustive check ensuring all action branches are handled
      const _exhaustiveCheck: never = action;
      return state;
    }
  }
}

export function Counter() {
  const [state, dispatch] = useReducer(counterReducer, {
    count: 0,
    lastUpdated: null,
  });

  return (
    <div>
      <p>Count: {state.count}</p>
      <button onClick={() => dispatch({ type: "increment", amount: 1 })}>+1</button>
      <button onClick={() => dispatch({ type: "decrement", amount: 1 })}>-1</button>
      <button onClick={() => dispatch({ type: "reset" })}>Reset</button>
    </div>
  );
}
```

### useContext

When creating a context, the initial value must match the declared context type. To avoid providing fake placeholder methods, initialize the context with `null` and create a consumer hook that asserts existence:

```tsx
interface AuthContextType {
  user: { id: string; email: string } | null;
  login: (token: string) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextType | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<{ id: string; email: string } | null>(null);

  const login = async (token: string) => {
    setUser({ id: "usr_10", email: "user@example.com" });
  };

  const logout = () => {
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

// Custom hook to consume the context safely
export function useAuth(): AuthContextType {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return context;
}
```

Any component calling `useAuth()` receives `AuthContextType` directly without having to check for `null`.

### Custom hooks and as const

When a custom hook returns a tuple (similar to `useState`), TypeScript infers the return type as an array of unions `(boolean | (() => void))[]`. Use `as const` so TypeScript infers a strict tuple `readonly [boolean, () => void]`:

```tsx
export function useToggle(initialValue: boolean = false) {
  const [value, setValue] = useState(initialValue);

  const toggle = useCallback(() => {
    setValue((prev) => !prev);
  }, []);

  // as const locks the tuple types and indices
  return [value, toggle] as const;
}

// In consumer:
function Modal() {
  const [isOpen, toggleOpen] = useToggle(false);
  // isOpen is typed as boolean
  // toggleOpen is typed as () => void
}
```

---

## 6. Generic components

Generic components allow you to write reusable UI widgets that adapt to arbitrary object shapes without losing property types:

```tsx
interface SelectProps<T> {
  options: T[];
  getLabel: (item: T) => string;
  getValue: (item: T) => string;
  selectedValue: string;
  onSelect: (item: T) => void;
}

export function Select<T>({
  options,
  getLabel,
  getValue,
  selectedValue,
  onSelect,
}: SelectProps<T>) {
  return (
    <select
      value={selectedValue}
      onChange={(e) => {
        const found = options.find((opt) => getValue(opt) === e.target.value);
        if (found) onSelect(found);
      }}
    >
      {options.map((item) => (
        <option key={getValue(item)} value={getValue(item)}>
          {getLabel(item)}
        </option>
      ))}
    </select>
  );
}
```

When rendering `<Select>`, TypeScript infers `T` from the `options` prop, providing autocomplete for `getLabel` and `getValue`:

```tsx
interface TeaOption {
  id: string;
  name: string;
  price: number;
}

const teaMenu: TeaOption[] = [
  { id: "tea_1", name: "Masala Chai", price: 20 },
  { id: "tea_2", name: "Ginger Chai", price: 25 },
];

function TeaOrder() {
  const [selectedId, setSelectedId] = useState("tea_1");

  return (
    <Select
      options={teaMenu}
      selectedValue={selectedId}
      getValue={(tea) => tea.id}
      getLabel={(tea) => `${tea.name} (Rs. ${tea.price})`}
      onSelect={(tea) => {
        setSelectedId(tea.id);
        console.log("Selected:", tea.name);
      }}
    />
  );
}
```
