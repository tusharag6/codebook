"""
JavaScript Flashcards Collection.
Curated from docs/js/ covering:
- Basics & Scoping (basics.md)
- Data Types, Memory & Coercion (basics.md)
- Functions, Closures & Lexical Scope (basics.md)
- Arrays, Objects & Iteration (basics.md)
- Asynchronous Code, Event Loop & Promises (async.md)
- DOM Manipulation & Event Architecture (dom-and-events.md)
- Prototypes, OOP & 'this' Binding (oop.md)
"""

JAVASCRIPT_CARDS = [
    # --- BASICS & SCOPING ---
    {
        "deck": "Web Tech::JavaScript::Scoping & Variables",
        "topic": "JavaScript Scoping",
        "question": "What are the primary differences between <code>var</code>, <code>let</code>, and <code>const</code> regarding scope, redeclaration, and reassignment?",
        "answer": """
<table>
  <tr><th>Feature</th><th><code>var</code></th><th><code>let</code></th><th><code>const</code></th></tr>
  <tr><td>Scope</td><td>Function-scoped</td><td>Block-scoped (<code>{ }</code>)</td><td>Block-scoped (<code>{ }</code>)</td></tr>
  <tr><td>Redeclaration</td><td>Allowed in same scope</td><td>SyntaxError</td><td>SyntaxError</td></tr>
  <tr><td>Reassignment</td><td>Allowed</td><td>Allowed</td><td>TypeError</td></tr>
  <tr><td>Initialization</td><td>Optional (defaults to <code>undefined</code>)</td><td>Optional</td><td>Mandatory upon declaration</td></tr>
</table>
""",
        "tags": ["javascript", "basics", "variables", "scoping"]
    },
    {
        "deck": "Web Tech::JavaScript::Scoping & Variables",
        "topic": "JavaScript Scoping",
        "question": "What is the <b>Temporal Dead Zone (TDZ)</b> in JavaScript, and how does it relate to hoisting for <code>let</code> and <code>const</code>?",
        "answer": """
<p>The <b>TDZ</b> is the period between entering a scope and the actual variable declaration where the variable cannot be accessed.</p>
<ul>
  <li><code>var</code> is hoisted and initialized with <code>undefined</code>.</li>
  <li><code>let</code> and <code>const</code> are hoisted to the top of their block, but remain <b>uninitialized</b> in the TDZ.</li>
  <li>Accessing a <code>let</code> or <code>const</code> variable inside the TDZ throws a <code>ReferenceError</code>.</li>
</ul>
<pre><code>console.log(a); // Output: undefined
var a = 10;

console.log(b); // ReferenceError: Cannot access 'b' before initialization
let b = 20;</code></pre>
""",
        "tags": ["javascript", "hoisting", "tdz", "scoping"]
    },
    {
        "deck": "Web Tech::JavaScript::Scoping & Variables",
        "topic": "JavaScript Scoping",
        "question": "Does declaring a variable with <code>var</code> at the global scope attach it to the <code>window</code> object? What about <code>let</code> and <code>const</code>?",
        "answer": """
<p><b>Yes</b> for <code>var</code>; <b>No</b> for <code>let</code> and <code>const</code>.</p>
<ul>
  <li>Global <code>var foo = 'bar'</code> creates a property on the global object (<code>window.foo === 'bar'</code> in browsers).</li>
  <li>Global <code>let baz = 'qux'</code> and <code>const</code> are declared in the global declarative environment record and <b>do not</b> pollute the <code>window</code> object (<code>window.baz === undefined</code>).</li>
</ul>
""",
        "tags": ["javascript", "scoping", "window", "globals"]
    },
    {
        "deck": "Web Tech::JavaScript::Scoping & Variables",
        "topic": "JavaScript Scoping",
        "question": "What is variable shadowing in JavaScript?",
        "answer": """
<p><b>Variable Shadowing</b> occurs when a variable declared within an inner scope (like a block or function) shares the same name as a variable in an outer scope.</p>
<p>The inner variable "shadows" (overrides) the outer variable within that block without altering the outer variable's value outside the block.</p>
<pre><code>let count = 10;
{
  let count = 20; // Shadows outer count
  console.log(count); // 20
}
console.log(count); // 10</code></pre>
<p><i>Illegal shadowing:</i> Declaring a <code>var</code> inside a block with the same name as an outer <code>let</code> throws a <code>SyntaxError</code>.</p>
""",
        "tags": ["javascript", "scoping", "shadowing"]
    },

    # --- DATA TYPES & MEMORY ---
    {
        "deck": "Web Tech::JavaScript::Data Types & Memory",
        "topic": "JavaScript Data Types",
        "question": "What are the 8 fundamental data types defined in the ECMAScript specification?",
        "answer": """
<p>JavaScript has <b>7 Primitive types</b> and <b>1 Reference type</b>:</p>
<ol>
  <li><code>Number</code> (IEEE 754 64-bit float)</li>
  <li><code>BigInt</code> (arbitrary precision integers)</li>
  <li><code>String</code> (UTF-16 code units)</li>
  <li><code>Boolean</code> (<code>true</code> or <code>false</code>)</li>
  <li><code>null</code> (intentional absence of value)</li>
  <li><code>undefined</code> (variable declared but unassigned)</li>
  <li><code>Symbol</code> (unique and immutable identifier)</li>
  <li><code>Object</code> (Reference type: arrays, functions, dates, plain objects)</li>
</ol>
""",
        "tags": ["javascript", "data-types", "primitives"]
    },
    {
        "deck": "Web Tech::JavaScript::Data Types & Memory",
        "topic": "JavaScript Memory",
        "question": "How are <b>Primitive types</b> stored and copied compared to <b>Reference types</b> in JavaScript memory?",
        "answer": """
<ul>
  <li><b>Primitive Types:</b> Stored directly in the <b>Stack memory</b>. Copied by <b>value</b>. Modifying the copy has no effect on the original value.</li>
  <li><b>Reference Types (Objects):</b> Stored in the <b>Heap memory</b>. The variable on the stack only stores a pointer/reference to the heap address. Copied by <b>reference</b>. Mutating properties via one reference affects all references pointing to that heap location.</li>
</ul>
<pre><code>// Primitive (Value)
let x = 5;
let y = x;
y = 10; // x is still 5

// Reference (Pointer)
let obj1 = { name: "Alice" };
let obj2 = obj1;
obj2.name = "Bob"; // obj1.name is now "Bob"</code></pre>
""",
        "tags": ["javascript", "memory", "stack", "heap", "references"]
    },
    {
        "deck": "Web Tech::JavaScript::Data Types & Memory",
        "topic": "JavaScript Data Types",
        "question": "What does <code>typeof null</code> evaluate to, and what is the technical reason behind this result?",
        "answer": """
<p><code>typeof null</code> evaluates to <b><code>'object'</code></b>.</p>
<div class="callout callout-warning">
  <b>Technical Reason:</b> This is an acknowledged bug in JavaScript's initial implementation (1995). In the original C implementation, JS values were stored with a type tag in the lower 3 bits. The tag for objects was <code>000</code>. Since <code>null</code> was represented as the NULL pointer (<code>0x00</code>), its type tag was also <code>000</code>, causing <code>typeof</code> to report <code>'object'</code>. It is retained for backward compatibility.
</div>
""",
        "tags": ["javascript", "quirks", "typeof", "null"]
    },
    {
        "deck": "Web Tech::JavaScript::Data Types & Memory",
        "topic": "JavaScript Data Types",
        "question": "What is the difference between <code>isNaN(value)</code> and <code>Number.isNaN(value)</code>?",
        "answer": """
<ul>
  <li><b><code>isNaN(value)</code>:</b> Coerces the argument to a number first before checking. Returns <code>true</code> for anything that cannot be converted to a valid number.
    <pre><code>isNaN("hello"); // true (coerces "hello" to NaN)
isNaN(undefined); // true</code></pre>
  </li>
  <li><b><code>Number.isNaN(value)</code>:</b> Strict check with <b>no type coercion</b>. Returns <code>true</code> <i>only</i> if the value is currently of type Number AND is exactly <code>NaN</code>.
    <pre><code>Number.isNaN("hello"); // false
Number.isNaN(NaN); // true</code></pre>
  </li>
</ul>
""",
        "tags": ["javascript", "nan", "coercion", "methods"]
    },
    {
        "deck": "Web Tech::JavaScript::Data Types & Memory",
        "topic": "JavaScript Data Types",
        "question": "What is <code>Number.MAX_SAFE_INTEGER</code> in JavaScript, and why does precision break beyond it?",
        "answer": """
<p><code>Number.MAX_SAFE_INTEGER</code> is <b>2<sup>53</sup> - 1</b> (<code>9007199254740991</code>).</p>
<p>JavaScript numbers follow the <b>IEEE 754 double-precision 64-bit float</b> standard:</p>
<ul>
  <li>1 sign bit</li>
  <li>11 exponent bits</li>
  <li>52 fraction (mantissa) bits (with 1 implicit bit = 53 bits of precision).</li>
</ul>
<p>Beyond 2<sup>53</sup> - 1, JavaScript cannot distinguish between adjacent integers (e.g. <code>9007199254740992 === 9007199254740993</code> evaluates to <code>true</code>). Use <b><code>BigInt</code></b> for arbitrarily large integers.</p>
""",
        "tags": ["javascript", "numbers", "ieee754", "bigint"]
    },
    {
        "deck": "Web Tech::JavaScript::Data Types & Memory",
        "topic": "JavaScript Data Types",
        "question": "What is a <code>Symbol</code> in JavaScript, and what are its primary use cases?",
        "answer": """
<p>A <code>Symbol</code> is an immutable, guaranteed-unique primitive value created via <code>Symbol('optional description')</code>.</p>
<p><b>Primary Use Cases:</b></p>
<ol>
  <li><b>Hidden/Collision-free Object Keys:</b> Avoids accidental property name collisions when extending 3rd party objects or plugins.</li>
  <li><b>Well-Known Symbols:</b> Built-in metaprogramming hooks such as <code>Symbol.iterator</code> (making objects iterable with <code>for...of</code>), <code>Symbol.toPrimitive</code>, and <code>Symbol.hasInstance</code>.</li>
</ol>
<p><i>Note:</i> Symbols are skipped by <code>for...in</code>, <code>Object.keys()</code>, and <code>JSON.stringify()</code>, but can be retrieved via <code>Object.getOwnPropertySymbols()</code>.</p>
""",
        "tags": ["javascript", "symbols", "metaprogramming"]
    },

    # --- TYPE COERCION & EQUALITY ---
    {
        "deck": "Web Tech::JavaScript::Coercion & Equality",
        "topic": "Type Coercion",
        "question": "What are the coercion rules for the <code>+</code> operator versus the <code>-</code>, <code>*</code>, and <code>/</code> operators?",
        "answer": """
<ul>
  <li><b>The <code>+</code> operator:</b> Acts as string concatenation if <i>either</i> operand is a string (or converts to a string via <code>toString</code>). Otherwise, coerces both to numbers.
    <pre><code>"1" + 2;   // "12"
1 + "2";   // "12"
1 + 2;     // 3
true + 1;  // 2</code></pre>
  </li>
  <li><b>The <code>-</code>, <code>*</code>, <code>/</code> operators:</b> Strictly mathematical. They always coerce both operands to <b>numbers</b> via <code>Number()</code>.
    <pre><code>"6" - "2"; // 4
"5" * 2;   // 10
"foo" - 1; // NaN</code></pre>
  </li>
</ul>
""",
        "tags": ["javascript", "coercion", "operators"]
    },
    {
        "deck": "Web Tech::JavaScript::Coercion & Equality",
        "topic": "Type Coercion",
        "question": "What do the following expressions evaluate to: <code>Number(null)</code>, <code>Number(undefined)</code>, <code>Number(\"\")</code>, and <code>Number(true)</code>?",
        "answer": """
<table>
  <tr><th>Expression</th><th>Result</th><th>Explanation</th></tr>
  <tr><td><code>Number(null)</code></td><td><b><code>0</code></b></td><td>Standard ECMAScript ToNumber conversion converts <code>null</code> to 0.</td></tr>
  <tr><td><code>Number(undefined)</code></td><td><b><code>NaN</code></b></td><td><code>undefined</code> has no numeric equivalent.</td></tr>
  <tr><td><code>Number("")</code></td><td><b><code>0</code></b></td><td>Empty or whitespace-only strings convert to 0.</td></tr>
  <tr><td><code>Number(true)</code></td><td><b><code>1</code></b></td><td>Boolean <code>true</code> maps to 1; <code>false</code> maps to 0.</td></tr>
</table>
""",
        "tags": ["javascript", "coercion", "type-conversion"]
    },
    {
        "deck": "Web Tech::JavaScript::Coercion & Equality",
        "topic": "Type Coercion",
        "question": "List all 8 falsy values in JavaScript.",
        "answer": """
<p>When coerced into a boolean (<code>Boolean(x)</code> or in conditional statements), only these <b>8 values</b> evaluate to <code>false</code>:</p>
<ol>
  <li><code>false</code></li>
  <li><code>0</code></li>
  <li><code>-0</code></li>
  <li><code>0n</code> (BigInt zero)</li>
  <li><code>""</code> (empty string)</li>
  <li><code>null</code></li>
  <li><code>undefined</code></li>
  <li><code>NaN</code></li>
</ol>
<p><i>Every other value is truthy</i>, including <code>[]</code>, <code>{}</code>, <code>"0"</code>, <code>"false"</code>, and negative non-zero numbers.</p>
""",
        "tags": ["javascript", "truthy-falsy", "boolean"]
    },
    {
        "deck": "Web Tech::JavaScript::Coercion & Equality",
        "topic": "Equality Operators",
        "question": "Compare <code>==</code>, <code>===</code>, and <code>Object.is()</code> with edge cases (<code>NaN</code> and <code>+0 / -0</code>).",
        "answer": """
<table>
  <tr><th>Comparison</th><th><code>==</code> (Loose)</th><th><code>===</code> (Strict)</th><th><code>Object.is()</code></th></tr>
  <tr><td>Type Coercion?</td><td>Yes</td><td>No</td><td>No</td></tr>
  <tr><td><code>NaN === NaN</code></td><td><code>false</code></td><td><code>false</code></td><td><b><code>true</code></b></td></tr>
  <tr><td><code>+0 === -0</code></td><td><code>true</code></td><td><code>true</code></td><td><b><code>false</code></b></td></tr>
  <tr><td><code>null == undefined</code></td><td><b><code>true</code></b></td><td><code>false</code></td><td><code>false</code></td></tr>
</table>
""",
        "tags": ["javascript", "equality", "object-is", "comparison"]
    },
    {
        "deck": "Web Tech::JavaScript::Coercion & Equality",
        "topic": "Operators",
        "question": "What is the difference between the Nullish Coalescing operator (<code>??</code>) and the Logical OR operator (<code>||</code>)?",
        "answer": """
<ul>
  <li><b><code>||</code> (Logical OR):</b> Returns the right-hand operand if the left operand is <b>any falsy value</b> (<code>0</code>, <code>""</code>, <code>false</code>, <code>NaN</code>, <code>null</code>, <code>undefined</code>).</li>
  <li><b><code>??</code> (Nullish Coalescing):</b> Returns the right-hand operand <i>only</i> if the left operand is strictly <b><code>null</code></b> or <b><code>undefined</code></b>.</li>
</ul>
<pre><code>const count = 0;
const a = count || 10; // 10 (treats 0 as falsy - unintended bug!)
const b = count ?? 10; // 0  (preserves valid 0)

const text = "";
const x = text || "default"; // "default"
const y = text ?? "default"; // ""</code></pre>
""",
        "tags": ["javascript", "operators", "nullish-coalescing"]
    },

    # --- FUNCTIONS, THIS & CLOSURES ---
    {
        "deck": "Web Tech::JavaScript::Functions & Closures",
        "topic": "JavaScript Functions",
        "question": "What are the 4 fundamental differences between Arrow Functions and regular Function Declarations?",
        "answer": """
<ol>
  <li><b>No lexical <code>this</code>:</b> Arrow functions do not have their own <code>this</code>; they retain the <code>this</code> value of the enclosing lexical scope.</li>
  <li><b>No <code>arguments</code> object:</b> Arrow functions do not bind <code>arguments</code>. Use rest parameters (<code>...args</code>) instead.</li>
  <li><b>Cannot be used as constructors:</b> Arrow functions lack a <code>[[Construct]]</code> method and have no <code>prototype</code> property; calling them with <code>new</code> throws a <code>TypeError</code>.</li>
  <li><b>No duplicate parameter names:</b> Arrow functions forbid duplicate parameter names even in non-strict mode.</li>
</ol>
""",
        "tags": ["javascript", "functions", "arrow-functions", "this"]
    },
    {
        "deck": "Web Tech::JavaScript::Functions & Closures",
        "topic": "Closures",
        "question": "What is a <b>Closure</b> in JavaScript, and what enables its existence?",
        "answer": """
<p>A <b>Closure</b> is the combination of a function bundled together with references to its surrounding lexical state (the <b>Lexical Environment</b>).</p>
<p>In JavaScript, functions form closures around the variables they reference. When an outer function returns an inner function, the inner function retains access to the outer function's scope variables even after the outer function has completed execution and left the call stack.</p>
<pre><code>function createCounter() {
  let count = 0; // Private variable encapsulated by closure
  return function() {
    count++;
    return count;
  };
}

const counter = createCounter();
console.log(counter()); // 1
console.log(counter()); // 2</code></pre>
""",
        "tags": ["javascript", "closures", "functions", "lexical-scope"]
    },
    {
        "deck": "Web Tech::JavaScript::Functions & Closures",
        "topic": "Closures",
        "question": "What does the following code print, and how do you fix it using modern JavaScript?<br/><pre><code>for (var i = 0; i &lt; 3; i++) {\\n  setTimeout(() =&gt; console.log(i), 100);\\n}</code></pre>",
        "answer": """
<p><b>Output:</b> Prints <code>3</code>, <code>3</code>, <code>3</code>.</p>
<p><b>Why:</b> <code>var</code> is function-scoped. A single shared binding <code>i</code> is hoisted. By the time the <code>setTimeout</code> callbacks execute after the call stack clears, the loop has finished and <code>i</code> equals 3.</p>
<p><b>Fix 1 (Modern):</b> Change <code>var</code> to <code>let</code>. Because <code>let</code> is block-scoped, a new distinct binding for <code>i</code> is created for every iteration of the loop:</p>
<pre><code>for (let i = 0; i &lt; 3; i++) {
  setTimeout(() =&gt; console.log(i), 100); // Prints: 0, 1, 2
}</code></pre>
<p><b>Fix 2 (ES5 IIFE):</b> Pass <code>i</code> into an Immediately Invoked Function Expression to capture its value per iteration.</p>
""",
        "tags": ["javascript", "closures", "event-loop", "interview"]
    },
    {
        "deck": "Web Tech::JavaScript::Functions & Closures",
        "topic": "JavaScript Functions",
        "question": "What is an <b>IIFE (Immediately Invoked Function Expression)</b>, and why was it traditionally used?",
        "answer": """
<p>An IIFE is a function that runs immediately upon definition:</p>
<pre><code>(function() {
  const privateVar = "secret";
  console.log("IIFE executed");
})();</code></pre>
<p><b>Traditional Uses:</b></p>
<ul>
  <li><b>Scope Isolation:</b> Before block scoping (<code>let</code>/<code>const</code>) and ES modules, IIFEs were the primary mechanism to create local scope and prevent variables from polluting the global <code>window</code> object.</li>
  <li><b>Module Pattern:</b> Exposing public APIs while encapsulating private state.</li>
</ul>
""",
        "tags": ["javascript", "iife", "modules", "scoping"]
    },

    # --- ARRAYS & OBJECTS ---
    {
        "deck": "Web Tech::JavaScript::Arrays & Objects",
        "topic": "Array Methods",
        "question": "Which standard Array methods mutate the original array, and which return a new array?",
        "answer": """
<ul>
  <li><b>Mutating (In-Place):</b>
    <ul>
      <li><code>push()</code>, <code>pop()</code></li>
      <li><code>shift()</code>, <code>unshift()</code></li>
      <li><code>splice()</code></li>
      <li><code>reverse()</code>, <code>sort()</code></li>
    </ul>
  </li>
  <li><b>Non-Mutating (Pure / Return New Copy):</b>
    <ul>
      <li><code>slice()</code>, <code>concat()</code></li>
      <li><code>map()</code>, <code>filter()</code></li>
      <li><code>toSorted()</code>, <code>toReversed()</code>, <code>toSpliced()</code> (ES2023)</li>
      <li><code>flat()</code>, <code>flatMap()</code></li>
    </ul>
  </li>
</ul>
""",
        "tags": ["javascript", "arrays", "immutability", "methods"]
    },
    {
        "deck": "Web Tech::JavaScript::Arrays & Objects",
        "topic": "Array Methods",
        "question": "Compare <code>Array.prototype.slice()</code> and <code>Array.prototype.splice()</code>.",
        "answer": """
<table>
  <tr><th>Feature</th><th><code>slice(start, end)</code></th><th><code>splice(start, deleteCount, ...items)</code></th></tr>
  <tr><td><b>Mutation</b></td><td>Non-mutating (returns shallow copy)</td><td><b>Mutates</b> original array in place</td></tr>
  <tr><td><b>Parameters</b></td><td>Start index (inclusive) to End index (exclusive)</td><td>Start index, number of items to delete, optional replacement items</td></tr>
  <tr><td><b>Return Value</b></td><td>New array of extracted elements</td><td>New array of removed elements</td></tr>
</table>
<pre><code>const arr = [1, 2, 3, 4, 5];
const sliced = arr.slice(1, 3); // [2, 3] | arr remains [1, 2, 3, 4, 5]

const spliced = arr.splice(1, 2, 99); // [2, 3] | arr is now [1, 99, 4, 5]</code></pre>
""",
        "tags": ["javascript", "arrays", "slice", "splice"]
    },
    {
        "deck": "Web Tech::JavaScript::Arrays & Objects",
        "topic": "Array Methods",
        "question": "How does <code>Array.prototype.reduce()</code> work, and why must an initial accumulator value be supplied?",
        "answer": """
<p><code>reduce()</code> executes a reducer callback function on each element of the array, resulting in a single output value:</p>
<pre><code>array.reduce((accumulator, currentValue, currentIndex, array) => {
  return updatedAccumulator;
}, initialValue);</code></pre>
<div class="callout callout-warning">
  <b>Why always pass <code>initialValue</code>?</b>
  <ul>
    <li>If <code>initialValue</code> is provided: The accumulator starts as <code>initialValue</code>, and the loop starts at index 0.</li>
    <li>If <code>initialValue</code> is omitted: The first element (index 0) becomes the accumulator, and the loop starts at index 1.</li>
    <li><b>Fatal Bug:</b> Calling <code>reduce()</code> on an <b>empty array</b> without an <code>initialValue</code> throws an immediate <code>TypeError: Reduce of empty array with no initial value</code>.</li>
  </ul>
</div>
""",
        "tags": ["javascript", "arrays", "reduce"]
    },
    {
        "deck": "Web Tech::JavaScript::Arrays & Objects",
        "topic": "Objects",
        "question": "What is the difference between a <b>Shallow Copy</b> and a <b>Deep Copy</b> of an object in JavaScript?",
        "answer": """
<ul>
  <li><b>Shallow Copy:</b> Copies top-level primitive properties by value, but nested objects/arrays are copied by <b>reference</b> (they still point to the same memory addresses).
    <pre><code>const shallow = Object.assign({}, obj);
const shallowSpread = { ...obj };</code></pre>
  </li>
  <li><b>Deep Copy:</b> Recursively duplicates all nested objects and arrays so no references are shared.
    <pre><code>// Native modern approach (Node 17+, modern browsers):
const deep = structuredClone(obj);

// Legacy approach (fails with Functions, Date, Map, Set, undefined, Symbols):
const legacyDeep = JSON.parse(JSON.stringify(obj));</code></pre>
  </li>
</ul>
""",
        "tags": ["javascript", "objects", "cloning", "structured-clone"]
    },

    # --- ASYNC JAVASCRIPT & EVENT LOOP ---
    {
        "deck": "Web Tech::JavaScript::Async & Event Loop",
        "topic": "Event Loop",
        "question": "Describe the architecture of the JavaScript runtime and how the <b>Event Loop</b> coordinates tasks.",
        "answer": """
<p>JavaScript is <b>single-threaded</b> with non-blocking I/O managed via the Event Loop:</p>
<ol>
  <li><b>Call Stack:</b> Executes synchronous code frames (LIFO).</li>
  <li><b>Web APIs / Node APIs:</b> Background threads handle timers (<code>setTimeout</code>), network requests (<code>fetch</code>), and I/O.</li>
  <li><b>Microtask Queue (Jobs):</b> High-priority queue for Promise callbacks (<code>.then</code>, <code>.catch</code>, <code>.finally</code>), <code>queueMicrotask</code>, and <code>process.nextTick</code>.</li>
  <li><b>Macrotask Queue (Tasks):</b> Standard queue for <code>setTimeout</code>, <code>setInterval</code>, <code>setImmediate</code>, and UI events.</li>
</ol>
<div class="callout">
  <b>Event Loop Cycle:</b>
  Whenever the Call Stack becomes completely empty:
  1. The engine executes <b>ALL available microtasks</b> until the microtask queue is empty.
  2. The browser renders UI changes (if needed).
  3. The engine picks <b>ONE macrotask</b> from the task queue and pushes it onto the Call Stack.
</div>
""",
        "tags": ["javascript", "async", "event-loop", "microtasks", "macrotasks"]
    },
    {
        "deck": "Web Tech::JavaScript::Async & Event Loop",
        "topic": "Event Loop",
        "question": "What is the exact execution order of the following snippet?<br/><pre><code>console.log('1');\\nsetTimeout(() => console.log('2'), 0);\\nPromise.resolve().then(() => console.log('3'));\\nconsole.log('4');</code></pre>",
        "answer": """
<p><b>Output:</b> <code>1</code>, <code>4</code>, <code>3</code>, <code>2</code></p>
<p><b>Step-by-Step Reason:</b></p>
<ol>
  <li><code>console.log('1')</code> executes synchronously on the Call Stack -> <b>Logs 1</b>.</li>
  <li><code>setTimeout(..., 0)</code> schedules its callback onto the <b>Macrotask Queue</b>.</li>
  <li><code>Promise.resolve().then(...)</code> schedules its callback onto the <b>Microtask Queue</b>.</li>
  <li><code>console.log('4')</code> executes synchronously on the Call Stack -> <b>Logs 4</b>.</li>
  <li>Call stack is now empty! Event loop checks Microtask Queue first: executes promise callback -> <b>Logs 3</b>.</li>
  <li>Microtask queue is empty. Event loop picks the next macrotask: executes timer callback -> <b>Logs 2</b>.</li>
</ol>
""",
        "tags": ["javascript", "async", "event-loop", "promises"]
    },
    {
        "deck": "Web Tech::JavaScript::Async & Event Loop",
        "topic": "Promises",
        "question": "What are the 3 states of a JavaScript Promise, and can a settled promise change state?",
        "answer": """
<p>A Promise has 3 mutually exclusive states:</p>
<ol>
  <li><b><code>pending</code>:</b> Initial state; neither fulfilled nor rejected.</li>
  <li><b><code>fulfilled</code>:</b> The asynchronous operation completed successfully with a resolved <code>value</code>.</li>
  <li><b><code>rejected</code>:</b> The operation failed with a <code>reason</code> (error).</li>
</ol>
<p><b>Immutability:</b> Once a promise transitions to either <code>fulfilled</code> or <code>rejected</code>, it is <b>settled</b> and its state and payload become permanently immutable. Further calls to <code>resolve()</code> or <code>reject()</code> inside the executor function are silently ignored.</p>
""",
        "tags": ["javascript", "promises", "states"]
    },
    {
        "deck": "Web Tech::JavaScript::Async & Event Loop",
        "topic": "Promises",
        "question": "Compare the 4 standard Promise combinators: <code>Promise.all</code>, <code>Promise.allSettled</code>, <code>Promise.race</code>, and <code>Promise.any</code>.",
        "answer": """
<table>
  <tr><th>Combinator</th><th>Fulfills When...</th><th>Rejects When...</th></tr>
  <tr><td><b><code>Promise.all</code></b></td><td><b>All</b> promises fulfill (returns array of values).</td><td><b>Any single</b> promise rejects (immediate fail-fast).</td></tr>
  <tr><td><b><code>Promise.allSettled</code></b></td><td><b>All</b> promises settle (never rejects; returns array of <code>{ status, value/reason }</code>).</td><td>Never rejects.</td></tr>
  <tr><td><b><code>Promise.race</code></b></td><td><b>First</b> promise settles (fulfilled).</td><td><b>First</b> promise settles (rejected).</td></tr>
  <tr><td><b><code>Promise.any</code></b></td><td><b>First</b> promise to <b>fulfill</b>.</td><td><b>All</b> promises reject (rejects with <code>AggregateError</code>).</td></tr>
</table>
""",
        "tags": ["javascript", "promises", "combinators"]
    },
    {
        "deck": "Web Tech::JavaScript::Async & Event Loop",
        "topic": "Async/Await",
        "question": "What does an <code>async</code> function return under the hood, and how does <code>await</code> work with promises?",
        "answer": """
<ul>
  <li>An <code>async</code> function <b>always returns a Promise</b>. If the function returns a non-promise value (e.g. <code>return 42</code>), JavaScript automatically wraps it in <code>Promise.resolve(42)</code>.</li>
  <li>The <code>await</code> keyword can only be used inside async functions (or top-level modules). It yields execution back to the event loop, pausing only that async function until the awaited promise settles.</li>
  <li>If the awaited promise fulfills, <code>await</code> unwraps and yields the value. If it rejects, <code>await</code> throws the rejection reason as an exception, caught via standard <code>try...catch</code>.</li>
</ul>
""",
        "tags": ["javascript", "async-await", "promises"]
    },

    # --- DOM & EVENTS ---
    {
        "deck": "Web Tech::JavaScript::DOM & Events",
        "topic": "DOM",
        "question": "What is the difference between a <b>Node</b> and an <b>Element</b> in the DOM?",
        "answer": """
<ul>
  <li><b>Node:</b> The generic base interface representing any node in the DOM tree hierarchy, including Element nodes (tags), Text nodes (raw text inside tags), Comment nodes, and the Document node itself. (e.g. <code>node.childNodes</code> includes whitespace text nodes).</li>
  <li><b>Element:</b> A specific subtype inheriting from Node (type 1) that specifically represents an HTML/XML tag (e.g., <code>&lt;div&gt;</code>, <code>&lt;p&gt;</code>). (e.g. <code>element.children</code> contains only element nodes, ignoring text and comments).</li>
</ul>
""",
        "tags": ["javascript", "dom", "nodes", "elements"]
    },
    {
        "deck": "Web Tech::JavaScript::DOM & Events",
        "topic": "DOM",
        "question": "Compare <code>textContent</code>, <code>innerText</code>, and <code>innerHTML</code> regarding security and performance.",
        "answer": """
<table>
  <tr><th>Property</th><th>Retrieves</th><th>Reflow / Performance</th><th>Security</th></tr>
  <tr><td><code>textContent</code></td><td>All text content, including hidden elements (<code>display: none</code>) and <code>&lt;script&gt;</code> tags.</td><td>Fast; does not trigger layout recalculation (reflow).</td><td>Safe against XSS; automatically encodes HTML entities.</td></tr>
  <tr><td><code>innerText</code></td><td>Rendered human-readable text only, respecting CSS visibility and styling.</td><td>Slower; forces layout reflow to compute CSS styles.</td><td>Safe against XSS.</td></tr>
  <tr><td><code>innerHTML</code></td><td>Parses and returns raw HTML tags and markup.</td><td>Expensive; requires invoking HTML parser.</td><td><b>Major XSS vulnerability</b> if used with unsanitized user inputs.</td></tr>
</table>
""",
        "tags": ["javascript", "dom", "xss", "security", "performance"]
    },
    {
        "deck": "Web Tech::JavaScript::DOM & Events",
        "topic": "DOM Performance",
        "question": "What is a <code>DocumentFragment</code>, and why is it used for batch DOM updates?",
        "answer": """
<p>A <code>DocumentFragment</code> is a minimal, lightweight in-memory container that has no parent and does not belong to the active DOM tree.</p>
<div class="callout">
  <b>Performance Benefit:</b>
  Appending 100 elements directly to the active DOM one by one causes 100 separate browser reflows and repaints.
  Appending those 100 elements to a <code>DocumentFragment</code> in memory and then appending the fragment to the DOM triggers <b>only a single reflow/repaint</b>. The fragment itself dissolves upon insertion.
</div>
<pre><code>const fragment = document.createDocumentFragment();
for (let i = 0; i &lt; 100; i++) {
  const li = document.createElement('li');
  li.textContent = `Item ${i}`;
  fragment.appendChild(li);
}
document.getElementById('list').appendChild(fragment); // Single DOM write</code></pre>
""",
        "tags": ["javascript", "dom", "performance", "document-fragment"]
    },
    {
        "deck": "Web Tech::JavaScript::DOM & Events",
        "topic": "Event Flow",
        "question": "Explain the 3 phases of the DOM <b>Event Flow</b>.",
        "answer": """
<ol>
  <li><b>Capturing Phase (Trickling):</b> The event starts at the top of the DOM tree (<code>window</code> &rarr; <code>document</code> &rarr; <code>&lt;html&gt;</code> &rarr; <code>&lt;body&gt;</code> ...) and trickles down toward the target element.</li>
  <li><b>Target Phase:</b> The event arrives at the actual element where the interaction originated (<code>event.target</code>).</li>
  <li><b>Bubbling Phase:</b> The event bubbles back up from the target element through all its parent ancestor nodes all the way to <code>window</code>.</li>
</ol>
<p>By default, <code>addEventListener(event, fn)</code> listens only during the <b>Bubbling phase</b>. To listen during Capturing, pass <code>true</code> or <code>{ capture: true }</code> as the 3rd argument.</p>
""",
        "tags": ["javascript", "events", "bubbling", "capturing"]
    },
    {
        "deck": "Web Tech::JavaScript::DOM & Events",
        "topic": "Event Architecture",
        "question": "What is the difference between <code>event.stopPropagation()</code>, <code>event.stopImmediatePropagation()</code>, and <code>event.preventDefault()</code>?",
        "answer": """
<ul>
  <li><b><code>event.preventDefault()</code>:</b> Cancels the browser's default native action for the event (e.g. stops link navigation or form submission). <i>Does NOT stop event propagation.</i></li>
  <li><b><code>event.stopPropagation()</code>:</b> Prevents the event from traveling further up (bubbling) or down (capturing) the DOM tree. However, other event listeners attached to the <i>same</i> element still execute.</li>
  <li><b><code>event.stopImmediatePropagation()</code>:</b> Completely stops propagation up/down the DOM tree <b>AND</b> prevents any subsequent event listeners attached to the <i>exact same element</i> from executing.</li>
</ul>
""",
        "tags": ["javascript", "events", "propagation"]
    },
    {
        "deck": "Web Tech::JavaScript::DOM & Events",
        "topic": "Event Architecture",
        "question": "What is the difference between <code>event.target</code> and <code>event.currentTarget</code>?",
        "answer": """
<ul>
  <li><b><code>event.target</code>:</b> The deepest, originating element that physically triggered the event (e.g., the specific <code>&lt;button&gt;</code> or <code>&lt;span&gt;</code> that the user clicked).</li>
  <li><b><code>event.currentTarget</code>:</b> The element to which the event handler was explicitly attached via <code>addEventListener</code> (equivalent to <code>this</code> inside non-arrow event handlers).</li>
</ul>
""",
        "tags": ["javascript", "events", "target", "current-target"]
    },
    {
        "deck": "Web Tech::JavaScript::DOM & Events",
        "topic": "Event Architecture",
        "question": "What is <b>Event Delegation</b>, and what are its advantages?",
        "answer": """
<p><b>Event Delegation</b> is a design pattern where instead of attaching event listeners to dozens of individual child elements, you attach a <b>single event listener to their common ancestor</b> and inspect <code>event.target</code> using <code>event.target.closest('selector')</code>.</p>
<p><b>Advantages:</b></p>
<ol>
  <li><b>Drastically Lower Memory Footprint:</b> Conserves memory by allocating 1 listener instead of hundreds.</li>
  <li><b>Dynamic Element Handling:</b> Automatically works on new child elements added to the DOM in the future without needing to re-bind listeners.</li>
</ol>
<pre><code>document.getElementById('parent-list').addEventListener('click', (e) => {
  const item = e.target.closest('li.item');
  if (item) {
    console.log('Clicked item:', item.dataset.id);
  }
});</code></pre>
""",
        "tags": ["javascript", "events", "event-delegation", "performance"]
    },

    # --- PROTOTYPES & OOP ---
    {
        "deck": "Web Tech::JavaScript::OOP & Prototypes",
        "topic": "Prototypes",
        "question": "What is the Prototype Chain in JavaScript, and what is the difference between <code>prototype</code> and <code>__proto__</code>?",
        "answer": """
<p>Every object in JavaScript has an internal link to another object called its <b>Prototype</b>. When accessing a property on an object, JavaScript looks for it on the object itself. If not found, it traverses up the prototype chain until it finds the property or reaches <code>null</code> (the end of <code>Object.prototype</code>).</p>
<ul>
  <li><b><code>ConstructorFunction.prototype</code>:</b> An object property that exists exclusively on functions. It defines the prototype that will be assigned to all instances instantiated via <code>new ConstructorFunction()</code>.</li>
  <li><b><code>instance.__proto__</code>:</b> The historical getter/setter that exposes the internal <code>[[Prototype]]</code> of an instance (pointing to <code>ConstructorFunction.prototype</code>). In modern JS, prefer <code>Object.getPrototypeOf(instance)</code>.</li>
</ul>
""",
        "tags": ["javascript", "prototypes", "oop", "prototype-chain"]
    },
    {
        "deck": "Web Tech::JavaScript::OOP & Prototypes",
        "topic": "OOP",
        "question": "What 4 internal steps are performed when the <code>new</code> operator is executed?",
        "answer": """
<p>When executing <code>const user = new User('Masala Chai');</code>:</p>
<ol>
  <li><b>Creates a new empty object</b> in memory (<code>{}</code>).</li>
  <li><b>Links the prototype:</b> Sets the newly created object's internal <code>[[Prototype]]</code> to the constructor function's <code>prototype</code> property (<code>Object.setPrototypeOf(obj, User.prototype)</code>).</li>
  <li><b>Executes the constructor:</b> Calls <code>User</code> with <code>this</code> bound to the newly created object, passing all arguments.</li>
  <li><b>Returns the instance:</b> If the constructor explicitly returns a non-primitive Object, that object is returned. Otherwise, returns the newly created object.</li>
</ol>
""",
        "tags": ["javascript", "oop", "new-operator", "constructors"]
    },
    {
        "deck": "Web Tech::JavaScript::OOP & Prototypes",
        "topic": "Explicit Binding",
        "question": "Compare <code>Function.prototype.call()</code>, <code>apply()</code>, and <code>bind()</code>.",
        "answer": """
<table>
  <tr><th>Method</th><th>Execution Timing</th><th>Arguments Format</th><th>Return Value</th></tr>
  <tr><td><b><code>call()</code></b></td><td><b>Immediately</b> invokes function</td><td>Comma-separated arguments list: <code>fn.call(thisArg, a, b)</code></td><td>Result of function execution</td></tr>
  <tr><td><b><code>apply()</code></b></td><td><b>Immediately</b> invokes function</td><td>Array of arguments: <code>fn.apply(thisArg, [a, b])</code></td><td>Result of function execution</td></tr>
  <tr><td><b><code>bind()</code></b></td><td><b>Does not</b> invoke immediately</td><td>Comma-separated preset arguments: <code>fn.bind(thisArg, a)</code></td><td>A <b>new function</b> with <code>this</code> and arguments permanently bound</td></tr>
</table>
""",
        "tags": ["javascript", "this", "call", "apply", "bind"]
    },
    {
        "deck": "Web Tech::JavaScript::OOP & Prototypes",
        "topic": "Object Properties",
        "question": "What are the 4 attributes of an Object Property Descriptor, and what is the difference between <code>Object.freeze()</code> and <code>Object.seal()</code>?",
        "answer": """
<p><b>Property Descriptor Attributes:</b></p>
<ul>
  <li><code>value</code>: The data stored in the property.</li>
  <li><code>writable</code>: If <code>true</code>, the value can be changed via assignment.</li>
  <li><code>enumerable</code>: If <code>true</code>, the property appears during <code>for...in</code> loops and <code>Object.keys()</code>.</li>
  <li><code>configurable</code>: If <code>true</code>, the property can be deleted and its descriptor attributes can be modified.</li>
</ul>
<hr class="divider">
<p><b><code>Object.freeze()</code> vs <code>Object.seal()</code>:</b></p>
<ul>
  <li><b><code>Object.seal(obj)</code>:</b> Prevents adding or deleting properties (<code>configurable: false</code>), but existing properties can still be modified if they were already <code>writable: true</code>.</li>
  <li><b><code>Object.freeze(obj)</code>:</b> Highest level of immutability. Prevents adding, deleting, OR modifying any property (<code>configurable: false</code> AND <code>writable: false</code>).</li>
</ul>
""",
        "tags": ["javascript", "objects", "property-descriptors", "freeze", "seal"]
    },

    # --- ADVANCED JAVASCRIPT EXPANSIONS ---
    {
        "deck": "Web Tech::JavaScript::Functions & Closures",
        "topic": "JavaScript Functions",
        "question": "Compare the <code>arguments</code> object in classic functions with <b>Rest Parameters (<code>...args</code>)</b>.",
        "answer": """
<table>
  <tr><th>Feature</th><th><code>arguments</code> Object</th><th>Rest Parameters (<code>...args</code>)</th></tr>
  <tr><td>Type</td><td><b>Array-like object</b> (has length and indexed keys, but lacks array methods like <code>map</code>, <code>filter</code>, <code>reduce</code>)</td><td><b>Real Array instance</b> (inherits all methods from <code>Array.prototype</code>)</td></tr>
  <tr><td>Availability</td><td>Only in non-arrow function declarations & expressions</td><td>Available in <b>all functions</b> including arrow functions</td></tr>
  <tr><td>Subsetting</td><td>Captures <i>all</i> arguments passed</td><td>Captures only un-named trailing arguments (<code>fn(a, b, ...rest)</code>)</td></tr>
</table>
""",
        "tags": ["javascript", "functions", "arguments", "rest-parameters"]
    },
    {
        "deck": "Web Tech::JavaScript::Arrays & Objects",
        "topic": "Object Iteration",
        "question": "Compare <code>for...in</code> and <code>for...of</code> loops in JavaScript.",
        "answer": """
<table>
  <tr><th>Feature</th><th><code>for...in</code></th><th><code>for...of</code></th></tr>
  <tr><td><b>Iterates Over</b></td><td>Enumerable <b>property keys / indices</b> (strings)</td><td>Iterated <b>values</b> from iterable objects</td></tr>
  <tr><td><b>Applicable Targets</b></td><td>Plain Objects (and arrays, though discouraged)</td><td><b>Iterables only</b> (Arrays, Strings, Maps, Sets, NodeLists)</td></tr>
  <tr><td><b>Prototype Chain</b></td><td>Traverses up the prototype chain unless checked with <code>Object.hasOwn()</code></td><td>Only iterates over the collection's defined iterator</td></tr>
</table>
<pre><code>const arr = ['a', 'b'];
for (const key in arr) console.log(key); // "0", "1" (strings)
for (const val of arr) console.log(val); // "a", "b" (values)</code></pre>
""",
        "tags": ["javascript", "loops", "for-in", "for-of", "iteration"]
    },
    {
        "deck": "Web Tech::JavaScript::Arrays & Objects",
        "topic": "Object Methods",
        "question": "Explain <code>Object.entries()</code> and <code>Object.fromEntries()</code> with a practical use case.",
        "answer": """
<ul>
  <li><b><code>Object.entries(obj)</code>:</b> Converts an object into an array of <code>[key, value]</code> pairs.</li>
  <li><b><code>Object.fromEntries(iterable)</code>:</b> Reconstructs an object from an iterable of <code>[key, value]</code> pairs (the exact inverse).</li>
</ul>
<div class="callout">
  <b>Use Case: Transforming an Object using Array methods:</b>
</div>
<pre><code>const prices = { tea: 20, coffee: 40, juice: 50 };

// Double all prices while keeping the object structure:
const doubled = Object.fromEntries(
  Object.entries(prices).map(([item, price]) => [item, price * 2])
);
// Result: { tea: 40, coffee: 80, juice: 100 }</code></pre>
""",
        "tags": ["javascript", "objects", "object-entries", "object-fromentries"]
    },
    {
        "deck": "Web Tech::JavaScript::Arrays & Objects",
        "topic": "Array Methods",
        "question": "Compare <code>Array.prototype.find()</code>, <code>findIndex()</code>, and <code>filter()</code>.",
        "answer": """
<table>
  <tr><th>Method</th><th>Returns</th><th>Stopping Condition</th></tr>
  <tr><td><b><code>find(predicate)</code></b></td><td>The <b>first element</b> that satisfies the condition (or <code>undefined</code> if none match).</td><td>Stops iterating immediately upon first match.</td></tr>
  <tr><td><b><code>findIndex(predicate)</code></b></td><td>The <b>index</b> of the first matching element (or <code>-1</code> if not found).</td><td>Stops iterating immediately upon first match.</td></tr>
  <tr><td><b><code>filter(predicate)</code></b></td><td>A <b>new array</b> containing <i>all</i> elements that satisfy the condition (or empty array <code>[]</code>).</td><td>Always iterates through the <b>entire array</b>.</td></tr>
</table>
""",
        "tags": ["javascript", "arrays", "find", "filter", "methods"]
    },
    {
        "deck": "Web Tech::JavaScript::Arrays & Objects",
        "topic": "Array Methods",
        "question": "What is the difference between <code>Array.prototype.flat()</code> and <code>flatMap()</code>?",
        "answer": """
<ul>
  <li><b><code>flat(depth = 1)</code>:</b> Recursively flattens nested sub-array elements up to the specified depth.
    <pre><code>[1, [2, [3]]].flat(2); // [1, 2, 3]
[1, [2, [3]]].flat(Infinity); // Completely flattens all nesting</code></pre>
  </li>
  <li><b><code>flatMap(fn)</code>:</b> Maps each element using a mapping function and flattens the result by 1 level (equivalent to <code>arr.map(fn).flat(1)</code>, but more performant as it performs both in a single pass).</li>
</ul>
""",
        "tags": ["javascript", "arrays", "flat", "flatmap"]
    },
    {
        "deck": "Web Tech::JavaScript::Arrays & Objects",
        "topic": "Array Methods",
        "question": "What does the <code>delete</code> operator do when applied to an array element versus an object property?",
        "answer": """
<ul>
  <li><b>On an Object:</b> Deletes the property key completely from the object. Returns <code>true</code>.
    <pre><code>const obj = { a: 1, b: 2 };
delete obj.a; // obj is now { b: 2 }</code></pre>
  </li>
  <li><b>On an Array (Dangerous Gotcha):</b> Deletes the value at that index but <b>DOES NOT change the array's length</b>! It leaves an empty slot (creating a <b>sparse array</b> with an empty hole / <code>undefined</code> hole):
    <pre><code>const arr = [1, 2, 3];
delete arr[1]; // arr is now [1, empty, 3]; arr.length is STILL 3!</code></pre>
    <b>Rule:</b> Always use <code>arr.splice(index, 1)</code> or <code>arr.filter()</code> to remove items from arrays.
  </li>
</ul>
""",
        "tags": ["javascript", "delete-operator", "arrays", "gotchas"]
    },
    {
        "deck": "Web Tech::JavaScript::Async & Event Loop",
        "topic": "Event Loop Internals",
        "question": "What is <b>Microtask Starvation</b> in the JavaScript Event Loop, and how does it happen?",
        "answer": """
<p>The Event Loop will not move to the next macrotask or allow the browser to paint until the <b>Microtask Queue is completely drained</b>.</p>
<div class="callout callout-warning">
  <b>Microtask Starvation:</b>
  If microtasks continuously schedule additional microtasks recursively (e.g., via infinite <code>Promise.resolve().then(...)</code> or <code>queueMicrotask()</code>):
  <ul>
    <li>The microtask queue never empties.</li>
    <li>Macrotasks (timers, click events, keyboard inputs) can never run.</li>
    <li>Browser UI rendering is completely starved and the entire tab freezes permanently.</li>
  </ul>
</div>
""",
        "tags": ["javascript", "async", "event-loop", "starvation", "microtasks"]
    },
    {
        "deck": "Web Tech::JavaScript::Async & Event Loop",
        "topic": "Async HTTP",
        "question": "How do you abort an in-flight <code>fetch()</code> network request using <b><code>AbortController</code></b>?",
        "answer": """
<pre><code>const controller = new AbortController();
const signal = controller.signal;

// Pass the signal to fetch:
fetch("https://api.example.com/data", { signal })
  .then(res => res.json())
  .then(data => console.log(data))
  .catch(err => {
    if (err.name === "AbortError") {
      console.log("Fetch request was successfully aborted!");
    } else {
      console.error("Network error:", err);
    }
  });

// Cancel the request at any time (e.g. user navigated away or timed out):
controller.abort();</code></pre>
""",
        "tags": ["javascript", "fetch", "abort-controller", "async"]
    },
    {
        "deck": "Web Tech::JavaScript::Async & Event Loop",
        "topic": "Async Patterns",
        "question": "What is the critical performance difference between sequential <code>await</code> calls and parallel <code>Promise.all</code>?",
        "answer": """
<pre><code>// 1. Sequential (Slow - Total time: t1 + t2):
const user = await fetchUser();       // Waits 500ms
const posts = await fetchPosts();     // Waits another 500ms (Total: 1000ms)

// 2. Parallel with Promise.all (Fast - Total time: max(t1, t2)):
const [user, posts] = await Promise.all([
  fetchUser(), // Both requests fire simultaneously
  fetchPosts()
]); // Total: 500ms!</code></pre>
<p><b>Rule:</b> Only await sequentially if the second request directly requires output data from the first request.</p>
""",
        "tags": ["javascript", "async-await", "performance", "promise-all"]
    },
    {
        "deck": "Web Tech::JavaScript::DOM & Events",
        "topic": "Event Performance",
        "question": "What does the <code>{ passive: true }</code> option do in <code>addEventListener</code>, and why is it critical for scroll performance?",
        "answer": """
<p>By default, browser scroll and touch event handlers block smooth scrolling on the main UI thread because the browser must wait to see if the handler calls <code>event.preventDefault()</code> before scrolling the page.</p>
<div class="callout">
  Passing <code>{ passive: true }</code> promises the browser that the event handler will <b>never call <code>event.preventDefault()</code></b>.
  This allows the browser's compositor thread to scroll the page smoothly and instantly without waiting for JavaScript execution on the main thread.
</div>
<pre><code>window.addEventListener('scroll', onScroll, { passive: true });</code></pre>
""",
        "tags": ["javascript", "dom", "events", "performance", "passive-listeners"]
    },
    {
        "deck": "Web Tech::JavaScript::OOP & Prototypes",
        "topic": "Prototypes",
        "question": "How does the <b><code>instanceof</code></b> operator work internally in JavaScript?",
        "answer": """
<p>The <code>instanceof</code> operator checks whether the <code>prototype</code> property of a constructor function appears anywhere along the prototype chain of an object.</p>
<pre><code>// obj instanceof Constructor internally executes:
function customInstanceOf(obj, Constructor) {
  let proto = Object.getPrototypeOf(obj);
  while (proto !== null) {
    if (proto === Constructor.prototype) return true;
    proto = Object.getPrototypeOf(proto);
  }
  return false;
}</code></pre>
""",
        "tags": ["javascript", "instanceof", "prototypes", "internals"]
    }
]
