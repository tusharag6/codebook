"""
React Flashcards Collection.
Curated from docs/react/ covering:
- Virtual DOM, Reconciliation & JSX Architecture (basics.md)
- Props, State & Immutability (basics.md)
- React Hooks in Depth: useState, useEffect, useRef, useMemo, useCallback (react-hooks.md)
- Component Lifecycle & Controlled Components (state-and-lifecycle.md)
- Context API Architecture & Optimization (context-api.md)
- Client-Side Routing with React Router (react-router.md)
"""

REACT_CARDS = [
    # --- VIRTUAL DOM & RECONCILIATION ---
    {
        "deck": "Web Tech::React::Core & Virtual DOM",
        "topic": "React Architecture",
        "question": "What is the <b>Virtual DOM (VDOM)</b>, and why does React use it instead of directly manipulating the real DOM?",
        "answer": """
<p>The <b>Virtual DOM</b> is a lightweight JavaScript object tree in memory that mirrors the actual browser DOM.</p>
<div class="callout">
  <b>Why React uses it:</b>
  Direct browser DOM manipulation is slow because modifying nodes frequently triggers expensive browser layout recalculations (<b>reflows</b>) and visual repaints.
  React updates the in-memory Virtual DOM first, compares it with the previous snapshot (<b>Diffing</b>), calculates the minimal required set of changes, and batches updates into the real DOM efficiently.
</div>
""",
        "tags": ["react", "virtual-dom", "performance", "architecture"]
    },
    {
        "deck": "Web Tech::React::Core & Virtual DOM",
        "topic": "Reconciliation",
        "question": "What are the two key heuristic assumptions behind React's <b>Reconciliation (Diffing) Algorithm</b>?",
        "answer": """
<ol>
  <li><b>Elements of Different Types:</b> If two elements have different tag or component types (e.g., switching from <code>&lt;div&gt;</code> to <code>&lt;span&gt;</code>, or <code>&lt;Profile&gt;</code> to <code>&lt;Dashboard&gt;</code>), React tears down the old tree completely (unmounting all children and discarding state) and builds the new tree from scratch.</li>
  <li><b>Keys for Stable Identity:</b> When children change in a list, React uses the <code>key</code> prop to match children between the old and new trees, ensuring elements are reordered or updated rather than destroyed and recreated.</li>
</ol>
""",
        "tags": ["react", "reconciliation", "diffing", "fiber"]
    },
    {
        "deck": "Web Tech::React::Core & Virtual DOM",
        "topic": "Reconciliation",
        "question": "Why is using array index as a <code>key</code> in React an anti-pattern when rendering dynamic lists?",
        "answer": """
<p>The <code>key</code> prop provides a <b>stable identity</b> across renders.</p>
<div class="callout callout-warning">
  <b>Why Index Keys Break:</b>
  If the list is reordered, sorted, filtered, or items are inserted at the beginning:
  <ul>
    <li>The item at index 0 changes, but its key remains <code>0</code>!</li>
    <li>React assumes the component at index 0 is unchanged and preserves its internal uncontrolled state (e.g. form inputs, checkboxes, animations).</li>
    <li>Results in visual glitches, wrong input states attached to wrong records, and degraded performance.</li>
  </ul>
  <b>Rule:</b> Always use a unique, persistent identifier (e.g., database <code>item.id</code>).
</div>
""",
        "tags": ["react", "keys", "reconciliation", "lists", "gotchas"]
    },
    {
        "deck": "Web Tech::React::Core & Virtual DOM",
        "topic": "React Architecture",
        "question": "What are the 2 distinct phases in React Fiber architecture?",
        "answer": """
<ol>
  <li><b>Render / Reconciliation Phase:</b> React traverses the component tree, compares Virtual DOM nodes, and prepares the list of DOM changes (effect list).
    <ul>
      <li><i>Asynchronous & Non-blocking:</i> Work can be paused, scheduled, aborted, or restarted based on browser idle deadlines. Has zero side effects on the actual screen.</li>
    </ul>
  </li>
  <li><b>Commit Phase:</b> React applies the calculated mutations to the actual browser DOM (insertions, updates, deletions) and runs synchronous layout effects.
    <ul>
      <li><i>Synchronous & Blocking:</i> Executed in a single uninterrupted pass to ensure UI consistency.</li>
    </ul>
  </li>
</ol>
""",
        "tags": ["react", "fiber", "render-phase", "commit-phase"]
    },

    # --- IMMUTABILITY & STATE ---
    {
        "deck": "Web Tech::React::State & Immutability",
        "topic": "Immutability",
        "question": "Why is <b>immutability</b> mandatory when updating state in React?",
        "answer": """
<p>React relies on <b>shallow reference equality (<code>Object.is()</code>)</b> to detect whether state has changed.</p>
<pre><code>// Direct Mutation (FATAL BUG):
user.name = "Masala Chai";
setUser(user); // React compares old user reference === new user reference -> NO RE-RENDER!

// Immutable Update (CORRECT):
setUser({ ...user, name: "Masala Chai" }); // Creates a new object reference in memory!</code></pre>
<p>Mutating state directly bypasses React's change detection, causing components to fail to re-render, and corrupts time-travel debugging and memoization.</p>
""",
        "tags": ["react", "immutability", "state", "reactivity"]
    },
    {
        "deck": "Web Tech::React::State & Immutability",
        "topic": "State Batching",
        "question": "What is <b>Automatic Batching</b> in React 18?",
        "answer": """
<p><b>Batching</b> is when React groups multiple state update calls into a single re-render to maximize performance.</p>
<ul>
  <li><b>Prior to React 18:</b> Only state updates inside React event handlers were batched. Updates inside <code>setTimeout</code>, Promises, or native event listeners triggered multiple re-renders.</li>
  <li><b>React 18 Automatic Batching:</b> ALL state updates—regardless of whether they originate in event handlers, <code>fetch</code> promises, <code>setTimeout</code>, or intervals—are automatically batched into <b>a single render pass</b>.</li>
</ul>
<pre><code>// In React 18, triggers ONLY 1 re-render:
setTimeout(() => {
  setCount(c => c + 1);
  setFlag(f => !f);
}, 100);</code></pre>
""",
        "tags": ["react", "state", "batching", "react18"]
    },

    # --- HOOKS IN DEPTH ---
    {
        "deck": "Web Tech::React::Hooks",
        "topic": "Rules of Hooks",
        "question": "What are the 2 Rules of Hooks in React, and what is the technical reason behind them?",
        "answer": """
<ol>
  <li><b>Only Call Hooks at the Top Level:</b> Do not call hooks inside loops, conditional statements, or nested functions.</li>
  <li><b>Only Call Hooks from React Functions:</b> Call them only from React functional components or custom hooks.</li>
</ol>
<div class="callout">
  <b>Technical Reason:</b> React internally tracks hook state using a <b>linked list</b> ordered strictly by the sequence in which hooks are called during each render.
  If a hook call is skipped inside an <code>if</code> condition, the order of subsequent hooks shifts, misaligning hook pointers and fatally corrupting component state.
</div>
""",
        "tags": ["react", "hooks", "rules-of-hooks", "internals"]
    },
    {
        "deck": "Web Tech::React::Hooks",
        "topic": "useState",
        "question": "When must you use the <b>Functional Update Form</b> with <code>useState</code>?",
        "answer": """
<p>Use the functional update form <code>setState(prev => prev + 1)</code> whenever the new state depends directly on the previous state.</p>
<div class="callout callout-warning">
  <b>Why:</b> Standard state updates capture the state value from the current render's closure. If multiple updates occur or updates happen inside async callbacks, standard updates operate on <b>stale state</b>:
</div>
<pre><code>// Stale closure bug:
setCount(count + 1);
setCount(count + 1);
// Result: count increments only by 1!

// Functional update (Correct):
setCount(prev => prev + 1);
setCount(prev => prev + 1);
// Result: count reliably increments by 2!</code></pre>
""",
        "tags": ["react", "hooks", "useState", "functional-update"]
    },
    {
        "deck": "Web Tech::React::Hooks",
        "topic": "useEffect",
        "question": "Compare the 3 behaviors of <code>useEffect</code> based on its dependency array argument.",
        "answer": """
<table>
  <tr><th>Dependency Array</th><th>When Callback Executes</th><th>Typical Use Case</th></tr>
  <tr><td><b>Omitted</b> (no array)<br/><code>useEffect(fn)</code></td><td>After <b>every single render</b> (mount and every update).</td><td>Logging, syncing non-state side-effects (rarely recommended).</td></tr>
  <tr><td><b>Empty Array</b><br/><code>useEffect(fn, [])</code></td><td><b>Only once</b> after initial component mount.</td><td>One-time initial data fetching, setting up global listeners.</td></tr>
  <tr><td><b>With Dependencies</b><br/><code>useEffect(fn, [a, b])</code></td><td>After mount, and after any re-render where <code>a</code> or <code>b</code> changed by reference.</td><td>Fetching details when an ID prop changes, reactive subscriptions.</td></tr>
</table>
""",
        "tags": ["react", "hooks", "useEffect", "dependencies"]
    },
    {
        "deck": "Web Tech::React::Hooks",
        "topic": "useEffect",
        "question": "What is the purpose of the <b>Cleanup Function</b> in <code>useEffect</code>, and when does it execute?",
        "answer": """
<p>The cleanup function is returned by the effect callback:</p>
<pre><code>useEffect(() => {
  const controller = new AbortController();
  fetch(url, { signal: controller.signal });

  return () => {
    controller.abort(); // Cleanup function
  };
}, [url]);</code></pre>
<p><b>Execution Timing:</b></p>
<ol>
  <li>Runs <b>before the effect re-runs</b> on subsequent renders (cleaning up the previous execution with previous props/state).</li>
  <li>Runs when the component <b>unmounts</b> from the DOM.</li>
</ol>
<p><b>Primary Uses:</b> Aborting in-flight HTTP requests, clearing timers, unsubscribing from WebSockets or event listeners to prevent memory leaks.</p>
""",
        "tags": ["react", "hooks", "useEffect", "cleanup"]
    },
    {
        "deck": "Web Tech::React::Hooks",
        "topic": "useRef",
        "question": "What are the 2 primary use cases for <code>useRef</code>, and how does it differ from <code>useState</code>?",
        "answer": """
<p><code>useRef</code> returns a mutable object: <code>{ current: initialValue }</code>.</p>
<ol>
  <li><b>Direct DOM Access:</b> Referencing native DOM elements (e.g. focusing an input, scrolling, reading element dimensions).</li>
  <li><b>Persisting Mutable Values Across Renders:</b> Storing values that persist across the entire component lifecycle (like interval IDs or previous prop values).</li>
</ol>
<div class="callout">
  <b>Critical Difference from <code>useState</code>:</b>
  Modifying <code>ref.current = newValue</code> <b>does NOT trigger a component re-render</b>.
  Updating state via <code>setState(newValue)</code> triggers a scheduled re-render.
</div>
""",
        "tags": ["react", "hooks", "useRef", "dom"]
    },
    {
        "deck": "Web Tech::React::Hooks",
        "topic": "useMemo vs useCallback",
        "question": "Compare <code>useMemo</code> and <code>useCallback</code>.",
        "answer": """
<table>
  <tr><th>Hook</th><th>What it Memoizes</th><th>Syntax</th><th>Primary Use Case</th></tr>
  <tr><td><b><code>useMemo</code></b></td><td>The <b>result of a calculation</b> (value/object/array)</td><td><code>useMemo(() =&gt; compute(a), [a])</code></td><td>Preventing expensive data processing; caching object references for dependency arrays.</td></tr>
  <tr><td><b><code>useCallback</code></b></td><td>A <b>function definition</b> (stable function reference)</td><td><code>useCallback(() =&gt; doWork(a), [a])</code></td><td>Passing stable callback references to memoized child components (<code>React.memo</code>) to prevent child re-renders.</td></tr>
</table>
<p><i>Note:</i> <code>useCallback(fn, deps)</code> is syntactic sugar for <code>useMemo(() =&gt; fn, deps)</code>.</p>
""",
        "tags": ["react", "hooks", "useMemo", "useCallback", "optimization"]
    },

    # --- LIFECYCLE & FORMS ---
    {
        "deck": "Web Tech::React::Forms & Lifecycle",
        "topic": "Forms",
        "question": "What is the difference between a <b>Controlled Component</b> and an <b>Uncontrolled Component</b> in React?",
        "answer": """
<ul>
  <li><b>Controlled Component:</b> The form element's current value is driven directly by React state via the <code>value</code> prop, and updated via <code>onChange</code> handlers.
    <pre><code>&lt;input value={name} onChange={e => setName(e.target.value)} /&gt;</code></pre>
    <i>Benefit:</i> React is the single source of truth; enables instant field validation, dynamic disabling, and conditional UI.
  </li>
  <li><b>Uncontrolled Component:</b> The form element's value is stored natively inside the browser DOM. React reads the value on demand using a <code>useRef</code> when submitting.
    <pre><code>const inputRef = useRef();
// Access via: inputRef.current.value upon submit</code></pre>
  </li>
</ul>
""",
        "tags": ["react", "forms", "controlled", "uncontrolled"]
    },
    {
        "deck": "Web Tech::React::Forms & Lifecycle",
        "topic": "Component Architecture",
        "question": "What does <b>Lifting State Up</b> mean in React?",
        "answer": """
<p><b>Lifting State Up</b> is the architectural practice of moving shared state up to the <b>closest common ancestor</b> component when two or more sibling components need to share or coordinate the same data.</p>
<p>The common parent component holds the state and passes:</p>
<ol>
  <li>The state down to child components as <b>props</b> (for display).</li>
  <li>Handler functions down as <b>callbacks</b> (so children can request state modifications).</li>
</ol>
""",
        "tags": ["react", "state", "architecture", "lifting-state"]
    },

    # --- CONTEXT API ---
    {
        "deck": "Web Tech::React::Context API",
        "topic": "Context API",
        "question": "What problem does the React <b>Context API</b> solve, and what is its major performance pitfall?",
        "answer": """
<p><b>Problem Solved:</b> Eliminates <b>Prop Drilling</b> (passing props through multiple intermediate layers of components that have no direct use for the data).</p>
<div class="callout callout-warning">
  <b>Major Performance Pitfall:</b>
  Whenever the <code>value</code> supplied to a <code>&lt;Context.Provider value={value}&gt;</code> changes reference (via <code>Object.is</code>):
  <b>EVERY component calling <code>useContext(MyContext)</code> automatically re-renders</b>, completely bypassing <code>React.memo</code>.
</div>
<p><b>Optimization Solutions:</b></p>
<ul>
  <li><b>Context Splitting:</b> Separate state from dispatch (e.g., <code>ThemeStateContext</code> and <code>ThemeDispatchContext</code>).</li>
  <li><b>Memoize Provider Value:</b> Wrap the provider's value in <code>useMemo</code> so it only updates when required.</li>
</ul>
""",
        "tags": ["react", "context-api", "prop-drilling", "performance"]
    },

    # --- REACT ROUTER ---
    {
        "deck": "Web Tech::React::React Router",
        "topic": "React Router",
        "question": "Why use <code>&lt;Link&gt;</code> instead of a standard HTML <code>&lt;a&gt;</code> tag in React Router?",
        "answer": """
<ul>
  <li><b><code>&lt;a href=\"/dashboard\"&gt;</code>:</b> Triggers a full browser request to the server, resetting all in-memory JavaScript state, re-downloading HTML/CSS/JS bundles, and causing a noticeable page flicker.</li>
  <li><b><code>&lt;Link to=\"/dashboard\"&gt;</code>:</b> Intercepts the click event, prevents the default browser reload, and updates the URL using the HTML5 <b>History API (<code>pushState</code>)</b>. React Router then swaps the active view components instantly in memory.</li>
</ul>
""",
        "tags": ["react", "react-router", "spa", "link"]
    },
    {
        "deck": "Web Tech::React::React Router",
        "topic": "React Router",
        "question": "What is the role of the <b><code>&lt;Outlet /&gt;</code></b> component in React Router?",
        "answer": """
<p><code>&lt;Outlet /&gt;</code> serves as a placeholder inside parent layout components where matched <b>nested child routes</b> are dynamically rendered.</p>
<pre><code>// Route Definition:
&lt;Route path=\"/\" element={&lt;AppLayout /&gt;}&gt;
  &lt;Route path=\"dashboard\" element={&lt;Dashboard /&gt;} /&gt;
  &lt;Route path=\"profile\" element={&lt;Profile /&gt;} /&gt;
&lt;/Route&gt;

// In AppLayout:
function AppLayout() {
  return (
    &lt;div&gt;
      &lt;Sidebar /&gt;
      &lt;main&gt;
        &lt;Outlet /&gt; {/* Rendered child route appears here! */}
      &lt;/main&gt;
    &lt;/div&gt;
  );
}</code></pre>
""",
        "tags": ["react", "react-router", "outlet", "nested-routes"]
    },
    {
        "deck": "Web Tech::React::React Router",
        "topic": "React Router Hooks",
        "question": "Compare <code>useParams()</code>, <code>useSearchParams()</code>, and <code>useNavigate()</code> in React Router.",
        "answer": """
<ul>
  <li><b><code>useParams()</code>:</b> Extracts dynamic URL segment parameters defined with colons in the route path (e.g. <code>/users/:userId</code> &rarr; <code>const { userId } = useParams();</code>).</li>
  <li><b><code>useSearchParams()</code>:</b> Reads and modifies URL query strings after <code>?</code> (e.g. <code>?query=masala&page=1</code> &rarr; <code>const [params, setParams] = useSearchParams();</code>).</li>
  <li><b><code>useNavigate()</code>:</b> Returns an imperative navigation function for programmatic redirection (e.g. <code>const navigate = useNavigate(); navigate('/login');</code>).</li>
</ul>
""",
        "tags": ["react", "react-router", "hooks", "navigation"]
    },

    # --- ADVANCED REACT EXPANSIONS ---
    {
        "deck": "Web Tech::React::Hooks",
        "topic": "useEffect vs useLayoutEffect",
        "question": "What is the difference between <code>useEffect</code> and <code>useLayoutEffect</code>?",
        "answer": """
<table>
  <tr><th>Hook</th><th>Execution Timing</th><th>Blocks Painting?</th><th>Primary Use Case</th></tr>
  <tr><td><b><code>useEffect</code></b></td><td><b>Asynchronous</b>, runs <i>after</i> the browser has painted DOM updates to the screen.</td><td><b>No</b> (keeps UI responsive)</td><td>Data fetching, event subscriptions, timers, logging (99% of effects).</td></tr>
  <tr><td><b><code>useLayoutEffect</code></b></td><td><b>Synchronous</b>, runs immediately <i>after</i> DOM mutations but <i>before</i> the browser paints.</td><td><b>Yes</b> (blocks paint)</td><td>Measuring DOM layout (e.g. tooltip coordinates, scroll positions) and applying immediate visual fixes before screen paints to avoid visible flicker.</td></tr>
</table>
""",
        "tags": ["react", "hooks", "useEffect", "useLayoutEffect", "dom"]
    },
    {
        "deck": "Web Tech::React::Hooks",
        "topic": "Refs & Imperative Methods",
        "question": "How do <code>forwardRef</code> and <code>useImperativeHandle</code> work together to expose custom methods from child to parent?",
        "answer": """
<p><code>forwardRef</code> enables a child component to receive a <code>ref</code> from its parent. <code>useImperativeHandle</code> customizes the instance value that the parent sees on that ref:</p>
<pre><code>// Child:
const CustomInput = forwardRef((props, ref) => {
  const inputRef = useRef();

  useImperativeHandle(ref, () => ({
    focusAndHighlight: () => {
      inputRef.current.focus();
      inputRef.current.style.borderColor = "red";
    }
  }));

  return &lt;input ref={inputRef} /&gt;;
});

// Parent:
const parentRef = useRef();
&lt;CustomInput ref={parentRef} /&gt;
// Parent calls: parentRef.current.focusAndHighlight();</code></pre>
""",
        "tags": ["react", "hooks", "forwardRef", "useImperativeHandle", "refs"]
    },
    {
        "deck": "Web Tech::React::Optimization",
        "topic": "React.memo",
        "question": "How does <code>React.memo</code> work, and what is the role of its custom comparator function?",
        "answer": """
<p><code>React.memo</code> is a higher-order component that wraps a component to prevent unnecessary re-renders if its props have not changed.</p>
<p>By default, it performs a <b>shallow comparison</b> of current props vs next props using <code>Object.is()</code>.</p>
<div class="callout callout-warning">
  <b>Custom Comparator Gotcha:</b>
  Unlike <code>shouldComponentUpdate</code> in class components (which returned true to re-render), <code>React.memo</code>'s custom comparator returns <b><code>true</code> to SKIP the render</b> and <code>false</code> to re-render:
  <pre><code>function arePropsEqual(prevProps, nextProps) {
  return prevProps.id === nextProps.id; // true = DO NOT re-render
}
export default React.memo(UserCard, arePropsEqual);</code></pre>
</div>
""",
        "tags": ["react", "optimization", "react-memo", "props"]
    },
    {
        "deck": "Web Tech::React::Core & Virtual DOM",
        "topic": "Portals",
        "question": "What is <code>ReactDOM.createPortal</code>, and how does event bubbling behave across portal boundaries?",
        "answer": """
<p><b>Portals</b> provide a first-class way to render children into a DOM node that exists outside the DOM hierarchy of the parent component (e.g. rendering a Modal directly inside <code>document.body</code> to bypass <code>overflow: hidden</code> or <code>z-index</code> stacking contexts):</p>
<pre><code>ReactDOM.createPortal(childJSX, document.getElementById('modal-root'));</code></pre>
<div class="callout">
  <b>Event Bubbling Behavior:</b>
  Even though a portal renders into a separate branch of the physical browser DOM, <b>React event bubbling behaves strictly according to the React Virtual DOM tree</b>.
  A click inside the modal portal will still bubble up to its parent component in the React tree!
</div>
""",
        "tags": ["react", "portals", "dom", "events", "modals"]
    },
    {
        "deck": "Web Tech::React::Optimization",
        "topic": "React 18 Concurrent",
        "question": "Compare <code>useTransition</code> and <code>useDeferredValue</code> in React 18.",
        "answer": """
<table>
  <tr><th>Hook</th><th>Input / Target</th><th>Syntax</th><th>Primary Use Case</th></tr>
  <tr><td><b><code>useTransition</code></b></td><td>Wraps a <b>state updater function</b></td><td><code>const [isPending, startTransition] = useTransition();<br/>startTransition(() =&gt; setQuery(val));</code></td><td>Marking a state update as non-urgent/interruptible so urgent inputs (typing) remain responsive.</td></tr>
  <tr><td><b><code>useDeferredValue</code></b></td><td>Wraps an <b>existing value</b> (e.g. a prop or state)</td><td><code>const deferredQuery = useDeferredValue(query);</code></td><td>Deferring expensive re-renders driven by a rapidly changing prop/value (e.g. large filtered list).</td></tr>
</table>
""",
        "tags": ["react", "react18", "concurrent", "useTransition", "useDeferredValue"]
    },
    {
        "deck": "Web Tech::React::Core & Virtual DOM",
        "topic": "Error Boundaries",
        "question": "What is an <b>Error Boundary</b> in React, and why must it be implemented as a Class Component?",
        "answer": """
<p>An <b>Error Boundary</b> is a component that catches JavaScript errors anywhere in its child component tree, logs the errors, and displays a fallback UI instead of crashing the whole application.</p>
<p><b>Why Class Components:</b></p>
<p>As of React 19, React has <i>no hook equivalent</i> for the two lifecycle methods required to catch render-time errors:</p>
<ol>
  <li><code>static getDerivedStateFromError(error)</code>: Renders a fallback UI upon error.</li>
  <li><code>componentDidCatch(error, errorInfo)</code>: Logs error details to telemetry services (e.g. Sentry).</li>
</ol>
<p><i>Note:</i> Error boundaries catch errors during rendering, lifecycle methods, and constructors, but do <b>NOT</b> catch errors inside event handlers or asynchronous code (use <code>try/catch</code> for those).</p>
""",
        "tags": ["react", "error-boundaries", "lifecycle", "architecture"]
    }
]
