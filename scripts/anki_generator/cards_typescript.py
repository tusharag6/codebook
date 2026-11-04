"""
TypeScript Flashcards Collection.
Curated from docs/ts/ covering:
- Setup, Compiler & Compilation Architecture (setup-and-compiler.md, ts.md)
- Basics, Primitives, Union & Top/Bottom Types (basics-and-primitives.md)
- Arrays, Tuples & Enums (arrays-tuples-and-enums.md)
- Objects & Structural Typing (objects-and-structural-typing.md)
- Interfaces vs Type Aliases & Declaration Merging (interfaces-and-type-aliases.md)
- Functions, Signatures & Overloads (functions.md)
- Generics & Generic Constraints (generics.md)
- Type Narrowing, Guards & Discriminated Unions (type-narrowing-and-guards.md)
- Type Assertions, Satisfies & Query Operators (type-assertions-and-operators.md)
- Classes & OOP Modifiers (classes-and-oop.md)
- Network Requests & Runtime Type Safety (network-requests-and-apis.md)
- Declaration Files (.d.ts) & Ambient Types (declaration-files-and-dts.md)
- TypeScript in React (typescript-in-react.md)
"""

TYPESCRIPT_CARDS = [
    # --- COMPILER & ARCHITECTURE ---
    {
        "deck": "Web Tech::TypeScript::Compiler & Architecture",
        "topic": "TypeScript Architecture",
        "question": "Describe the 5 stages of the TypeScript compilation pipeline (TS Code &rarr; JS).",
        "answer": """
<ol>
  <li><b>Scanner / Lexer:</b> Converts raw TS source text into a stream of syntax tokens.</li>
  <li><b>Parser:</b> Consumes tokens to construct the <b>Abstract Syntax Tree (AST)</b>.</li>
  <li><b>Binder:</b> Links AST nodes into <b>Symbols</b> and builds the symbol table (connecting declarations to identifiers).</li>
  <li><b>Type Checker:</b> Evaluates semantics and verifies type safety against language rules across all symbols and AST nodes.</li>
  <li><b>Emitter / Generator:</b> Strips type annotations and outputs plain JavaScript (<code>.js</code>), declaration files (<code>.d.ts</code>), and source maps (<code>.map</code>).</li>
</ol>
""",
        "tags": ["typescript", "compiler", "architecture", "ast"]
    },
    {
        "deck": "Web Tech::TypeScript::Compiler & Architecture",
        "topic": "TypeScript Runtimes",
        "question": "Why do modern runtimes like Node.js 22+, Bun, and Deno strip types without type checking, and what must developers do to ensure safety?",
        "answer": """
<p>Modern runtimes strip TypeScript syntax at execution time using high-speed parsers (like SWC or Babel) to run pure JavaScript instantly without the performance overhead of full semantic type-checking.</p>
<div class="callout callout-warning">
  <b>Critical Rule:</b> Because the runtime does <i>zero type checking</i>, passing incorrect types will not cause runtime errors until code breaks in production.
  Teams must enforce type safety during build and CI pipelines by running:
  <pre><code>npx tsc --noEmit</code></pre>
</div>
""",
        "tags": ["typescript", "runtimes", "bun", "node", "ci"]
    },
    {
        "deck": "Web Tech::TypeScript::Compiler & Architecture",
        "topic": "tsconfig.json",
        "question": "What does the <code>\"strict\": true</code> flag enable in <code>tsconfig.json</code>?",
        "answer": """
<p><code>"strict": true</code> acts as a master toggle that enables all strict type-checking flags simultaneously, including:</p>
<ul>
  <li><code>noImplicitAny</code>: Disallows variables and expressions falling back to <code>any</code> without explicit annotation.</li>
  <li><code>strictNullChecks</code>: Ensures <code>null</code> and <code>undefined</code> are distinct types and not automatically assignable to other types.</li>
  <li><code>strictFunctionTypes</code>: Enforces contravariant checking for function parameters.</li>
  <li><code>strictPropertyInitialization</code>: Ensures class properties are initialized in the constructor.</li>
  <li><code>strictBindCallApply</code>: Enforces strict typing on <code>call</code>, <code>bind</code>, and <code>apply</code>.</li>
  <li><code>noImplicitThis</code>: Raises errors on <code>this</code> expressions with an implied <code>any</code> type.</li>
</ul>
""",
        "tags": ["typescript", "tsconfig", "strict-mode"]
    },
    {
        "deck": "Web Tech::TypeScript::Compiler & Architecture",
        "topic": "tsconfig.json",
        "question": "Why install <code>@types/node</code> in a TypeScript backend project, and why doesn't TypeScript bundle it by default?",
        "answer": """
<p>TypeScript ships with standard ECMAScript library definitions (<code>Array</code>, <code>Promise</code>, <code>Math</code>, <code>Map</code>), but does not assume the target environment is Node.js (it could be a browser, Cloudflare Worker, or embedded device).</p>
<p>The <b><code>@types/node</code></b> package provides ambient declarations for Node.js-specific host APIs such as <code>fs</code>, <code>path</code>, <code>http</code>, <code>buffer</code>, and <code>process</code>.</p>
""",
        "tags": ["typescript", "tsconfig", "node", "types"]
    },
    {
        "deck": "Web Tech::TypeScript::Compiler & Architecture",
        "topic": "tsconfig.json",
        "question": "What is the difference between <code>target</code> and <code>module</code> in <code>tsconfig.json</code>?",
        "answer": """
<ul>
  <li><b><code>target</code>:</b> Specifies the version of the ECMAScript language standard to emit for JavaScript syntax (e.g., <code>"ES2022"</code>, <code>"ES6"</code>). Determines which JS features are transpiled down to polyfilled helpers versus kept native (e.g. arrow functions, classes, async/await).</li>
  <li><b><code>module</code>:</b> Specifies the module system used in the emitted JavaScript files (e.g., <code>"NodeNext"</code>, <code>"ESNext"</code>, <code>"CommonJS"</code>). Dictates whether output uses <code>import/export</code> or <code>require/module.exports</code>.</li>
</ul>
""",
        "tags": ["typescript", "tsconfig", "target", "module"]
    },

    # --- PRIMITIVES, UNIONS & TOP/BOTTOM TYPES ---
    {
        "deck": "Web Tech::TypeScript::Types & Primitives",
        "topic": "Type Systems",
        "question": "Compare the top types <code>any</code> and <code>unknown</code> in TypeScript.",
        "answer": """
<table>
  <tr><th>Feature</th><th><code>any</code></th><th><code>unknown</code></th></tr>
  <tr><td>Type Safety</td><td><b>Unsound</b> (disables compiler checking)</td><td><b>Type-safe</b> top type</td></tr>
  <tr><td>Assignment to it</td><td>Any value can be assigned to <code>any</code></td><td>Any value can be assigned to <code>unknown</code></td></tr>
  <tr><td>Assignment from it</td><td>Can be assigned to <i>any other type</i> without error</td><td>Can <b>only</b> be assigned to <code>unknown</code> or <code>any</code></td></tr>
  <tr><td>Property Access / Calling</td><td>Allowed freely without checks (runtime crash risk)</td><td><b>Forbidden</b> without prior type narrowing (e.g. <code>typeof</code>, type guard)</td></tr>
</table>
<pre><code>let u: unknown = "Masala Chai";
// u.toUpperCase(); // Error: Object is of type 'unknown'

if (typeof u === "string") {
  console.log(u.toUpperCase()); // OK (narrowed to string)
}</code></pre>
""",
        "tags": ["typescript", "types", "any", "unknown", "top-type"]
    },
    {
        "deck": "Web Tech::TypeScript::Types & Primitives",
        "topic": "Type Systems",
        "question": "What is the <b><code>never</code></b> type in TypeScript, and what are its two primary use cases?",
        "answer": """
<p><code>never</code> is the <b>bottom type</b> of the TypeScript type lattice, representing values that <i>can never occur</i>.</p>
<p><b>Primary Use Cases:</b></p>
<ol>
  <li><b>Unreachable Code / Terminal Functions:</b> Functions that never return (they either throw an exception or run an infinite loop).
    <pre><code>function fail(msg: string): never {
  throw new Error(msg);
}</code></pre>
  </li>
  <li><b>Exhaustive Type Checking:</b> In <code>switch</code> or <code>if/else</code> statements over discriminated unions, assigning the remaining value to <code>never</code> guarantees compile-time errors if a union variant was forgotten.
    <pre><code>default:
  const _exhaustive: never = shape; // Error if unhandled shape exists!</code></pre>
  </li>
</ol>
""",
        "tags": ["typescript", "types", "never", "bottom-type", "exhaustive-check"]
    },
    {
        "deck": "Web Tech::TypeScript::Types & Primitives",
        "topic": "Union & Literal Types",
        "question": "What is a <b>Literal Type</b> in TypeScript, and how does it combine with Union Types?",
        "answer": """
<p>A <b>Literal Type</b> represents an exact, specific value rather than an entire category of values (e.g., the string <code>"admin"</code> instead of any <code>string</code>, or the number <code>404</code> instead of any <code>number</code>).</p>
<p>When combined into <b>Union Types (<code>|</code>)</b>, they create strictly bounded sets of allowable values:</p>
<pre><code>type HTTPMethod = "GET" | "POST" | "PUT" | "DELETE";
type StatusCode = 200 | 201 | 400 | 404 | 500;

function send(method: HTTPMethod, status: StatusCode) { ... }

send("GET", 200);   // OK
// send("PATCH", 200); // Compiler Error: Argument '"PATCH"' is not assignable</code></pre>
""",
        "tags": ["typescript", "literal-types", "unions"]
    },

    # --- ARRAYS, TUPLES & ENUMS ---
    {
        "deck": "Web Tech::TypeScript::Arrays, Tuples & Enums",
        "topic": "Tuples",
        "question": "What is a <b>Tuple</b> in TypeScript, and how does it differ from a standard Typed Array?",
        "answer": """
<ul>
  <li><b>Typed Array (<code>string[]</code>):</b> An array of arbitrary length where every element shares the same type.</li>
  <li><b>Tuple (<code>[string, number, boolean]</code>):</b> A typed array with a <b>fixed length</b> and <b>specific types at fixed ordinal positions</b>.</li>
</ul>
<pre><code>// Labeled Tuple with optional and rest elements
type UserRecord = [id: number, name: string, email?: string, ...roles: string[]];

const user: UserRecord = [1, "Tushar", "tushar@google.com", "admin", "editor"];</code></pre>
""",
        "tags": ["typescript", "tuples", "arrays"]
    },
    {
        "deck": "Web Tech::TypeScript::Arrays, Tuples & Enums",
        "topic": "Enums",
        "question": "What is the difference between <b>Numeric Enums</b> and <b>String Enums</b> in TypeScript, and what is reverse mapping?",
        "answer": """
<ul>
  <li><b>Numeric Enums:</b> Values auto-increment from 0 (or a starting number). TypeScript generates a <b>bidirectional reverse mapping</b> in the emitted JavaScript, allowing lookups from value to name.
    <pre><code>enum Direction { Up, Down }
// Emitted JS allows:
Direction.Up;   // 0
Direction[0];   // "Up" (Reverse Mapping)</code></pre>
  </li>
  <li><b>String Enums:</b> Every member must be initialized with a string literal. <b>No reverse mapping</b> is emitted in JavaScript.
    <pre><code>enum Role { Admin = "ADMIN", User = "USER" }
Role.Admin; // "ADMIN"
// Role["ADMIN"] does NOT work as a reverse lookup</code></pre>
  </li>
</ul>
""",
        "tags": ["typescript", "enums", "reverse-mapping"]
    },
    {
        "deck": "Web Tech::TypeScript::Arrays, Tuples & Enums",
        "topic": "Enums vs Literal Unions",
        "question": "Why do modern TypeScript codebases prefer <b>String Literal Unions with <code>as const</code></b> over standard <code>enum</code>?",
        "answer": """
<ol>
  <li><b>Zero Runtime Code:</b> Enums emit JavaScript objects and IIFE functions into the compiled bundle. String literal unions have <b>zero runtime cost</b> and are fully erased.</li>
  <li><b>Nominal Quirks with Enums:</b> TypeScript treats numeric enums nominally, which can allow invalid numbers to bypass type safety.</li>
  <li><b>Tree-Shaking:</b> Object maps defined with <code>as const</code> tree-shake cleanly in modern bundlers.</li>
</ol>
<pre><code>// Modern Best Practice:
export const Status = {
  Pending: "PENDING",
  Success: "SUCCESS",
} as const;

export type Status = (typeof Status)[keyof typeof Status]; // "PENDING" | "SUCCESS"</code></pre>
""",
        "tags": ["typescript", "enums", "as-const", "best-practices"]
    },

    # --- OBJECTS & STRUCTURAL TYPING ---
    {
        "deck": "Web Tech::TypeScript::Objects & Types",
        "topic": "Structural Typing",
        "question": "What is <b>Structural Typing</b> (Duck Typing) in TypeScript?",
        "answer": """
<p>TypeScript's type system is <b>structural</b>, not nominal.</p>
<p>Two types are considered compatible if their <b>internal shapes/structures match</b>, regardless of how or where they were declared (or what their names are).</p>
<pre><code>interface Point2D { x: number; y: number; }
interface Coordinates { x: number; y: number; }

let p: Point2D = { x: 10, y: 20 };
let c: Coordinates = p; // OK: identical shapes!

class Vector {
  constructor(public x: number, public y: number) {}
}
let v: Point2D = new Vector(1, 2); // OK: matches shape of Point2D</code></pre>
""",
        "tags": ["typescript", "structural-typing", "duck-typing"]
    },
    {
        "deck": "Web Tech::TypeScript::Objects & Types",
        "topic": "Structural Typing",
        "question": "What is <b>Excess Property Checking</b>, and why does passing an object literal trigger errors that an intermediate variable does not?",
        "answer": """
<p>When an object is passed as a <b>direct object literal</b>, TypeScript performs Excess Property Checking to catch typos in property names:</p>
<pre><code>interface User { name: string; age: number; }

// Error: 'role' does not exist in type 'User'
const u1: User = { name: "Tushar", age: 24, role: "admin" };

// Intermediate variable bypasses excess property check:
const temp = { name: "Tushar", age: 24, role: "admin" };
const u2: User = temp; // OK! Because 'temp' structurally contains 'name' and 'age'</code></pre>
<p><i>Rationale:</i> If you define an inline literal with unused extra properties, it is almost certainly a bug or typo.</p>
""",
        "tags": ["typescript", "excess-properties", "structural-typing"]
    },
    {
        "deck": "Web Tech::TypeScript::Objects & Types",
        "topic": "Utility Types",
        "question": "Explain the built-in TypeScript utility types: <code>Partial&lt;T&gt;</code>, <code>Required&lt;T&gt;</code>, <code>Pick&lt;T, K&gt;</code>, and <code>Omit&lt;T, K&gt;</code>.",
        "answer": """
<ul>
  <li><b><code>Partial&lt;T&gt;</code>:</b> Constructs a type with all properties of <code>T</code> set to optional (<code>?</code>).
    <pre><code>type UpdateUserDTO = Partial&lt;User&gt;;</code></pre>
  </li>
  <li><b><code>Required&lt;T&gt;</code>:</b> Constructs a type with all properties of <code>T</code> set to required (removes <code>?</code>).</li>
  <li><b><code>Pick&lt;T, K&gt;</code>:</b> Constructs a type by picking a specific set of keys <code>K</code> from <code>T</code>.
    <pre><code>type UserCredentials = Pick&lt;User, "email" | "password"&gt;;</code></pre>
  </li>
  <li><b><code>Omit&lt;T, K&gt;</code>:</b> Constructs a type by removing keys <code>K</code> from <code>T</code>.
    <pre><code>type PublicUser = Omit&lt;User, "password" | "refreshToken"&gt;;</code></pre>
  </li>
</ul>
""",
        "tags": ["typescript", "utility-types", "partial", "pick", "omit"]
    },

    # --- INTERFACES VS TYPES ---
    {
        "deck": "Web Tech::TypeScript::Interfaces & Types",
        "topic": "Interfaces vs Types",
        "question": "What are the primary differences between <code>interface</code> and <code>type</code> aliases?",
        "answer": """
<table>
  <tr><th>Feature</th><th><code>interface</code></th><th><code>type</code></th></tr>
  <tr><td><b>Declaration Merging</b></td><td><b>Yes</b> (multiple declarations with same name merge automatically)</td><td><b>No</b> (duplicate identifier SyntaxError)</td></tr>
  <tr><td><b>Unions & Primitives</b></td><td>Cannot model raw unions or primitive aliases</td><td><b>Yes</b> (<code>type ID = string | number</code>)</td></tr>
  <tr><td><b>Tuples</b></td><td>Awkward to define</td><td>Native and ergonomic (<code>type Pair = [T, U]</code>)</td></tr>
  <tr><td><b>Extending Syntax</b></td><td><code>interface B extends A</code></td><td>Intersection: <code>type B = A & { extra: string }</code></td></tr>
  <tr><td><b>Best Use Case</b></td><td>Public library APIs, class contracts, OOP models</td><td>Unions, primitives, tuples, utility transforms</td></tr>
</table>
""",
        "tags": ["typescript", "interface", "type-alias", "declaration-merging"]
    },
    {
        "deck": "Web Tech::TypeScript::Interfaces & Types",
        "topic": "Declaration Merging",
        "question": "What is <b>Declaration Merging</b> in TypeScript, and how is it used to augment third-party packages or <code>window</code>?",
        "answer": """
<p><b>Declaration Merging</b> means the compiler merges two or more separate interface declarations with the same name into a single combined interface.</p>
<pre><code>// Augmenting Express Request
declare global {
  namespace Express {
    interface Request {
      user?: {
        _id: string;
        email: string;
      };
    }
  }
}</code></pre>
<p>Now all Express controllers safely recognize <code>req.user._id</code> with full compiler type checking!</p>
""",
        "tags": ["typescript", "declaration-merging", "express", "augmenting"]
    },

    # --- FUNCTIONS & OVERLOADING ---
    {
        "deck": "Web Tech::TypeScript::Functions",
        "topic": "Function Signatures",
        "question": "What is the difference in behavior between a <code>void</code> return type in a function declaration versus a <code>void</code> return type in a callback signature?",
        "answer": """
<ul>
  <li><b>Function Declaration:</b> A function declared to return <code>void</code> <b>must not return a value</b> (can only return <code>undefined</code> or empty <code>return;</code>).
    <pre><code>function log(): void {
  // return 42; // Compiler Error!
}</code></pre>
  </li>
  <li><b>Callback Signature:</b> When a callback parameter is typed as <code>() => void</code>, the caller can supply a function that returns <i>any value</i>, but TypeScript signals that the consumer will <b>ignore the return value</b>.
    <pre><code>// Array.prototype.forEach callback is typed to return void:
const nums = [1, 2, 3];
const list = [];
nums.forEach(n => list.push(n)); // OK! (even though push returns length number)</code></pre>
  </li>
</ul>
""",
        "tags": ["typescript", "functions", "void", "callbacks"]
    },
    {
        "deck": "Web Tech::TypeScript::Functions",
        "topic": "Function Overloading",
        "question": "How does <b>Function Overloading</b> work in TypeScript?",
        "answer": """
<p>TypeScript function overloading consists of <b>one or more overload signatures</b> followed by a single <b>implementation signature</b>:</p>
<pre><code>// Overload Signature 1:
function parseDate(timestamp: number): Date;
// Overload Signature 2:
function parseDate(dateStr: string): Date;

// Implementation Signature (hidden from callers):
function parseDate(value: number | string): Date {
  return typeof value === "number" ? new Date(value) : new Date(Date.parse(value));
}

parseDate(1700000000000); // OK (resolves to overload 1)
parseDate("2026-11-04");   // OK (resolves to overload 2)
// parseDate(true);        // Compiler Error: No overload matches this call</code></pre>
""",
        "tags": ["typescript", "functions", "overloading"]
    },

    # --- GENERICS ---
    {
        "deck": "Web Tech::TypeScript::Generics",
        "topic": "Generics",
        "question": "What is a <b>Generic Type Parameter</b> (<code>&lt;T&gt;</code>), and why is it superior to using <code>any</code>?",
        "answer": """
<p>A Generic Type Parameter acts as a <b>type variable</b> that captures the exact type passed by the caller, preserving type relationships between arguments and return values.</p>
<pre><code>// Using 'any': Type relationship is completely lost
function identityAny(arg: any): any { return arg; }
const res1 = identityAny("Masala Chai"); // Inferred type is 'any'

// Using Generics: Exact type is captured and preserved
function identity&lt;T&gt;(arg: T): T { return arg; }
const res2 = identity("Masala Chai"); // Inferred type is strictly 'string'</code></pre>
""",
        "tags": ["typescript", "generics", "type-safety"]
    },
    {
        "deck": "Web Tech::TypeScript::Generics",
        "topic": "Generic Constraints",
        "question": "How do <b>Generic Constraints</b> using the <code>extends</code> keyword work in TypeScript?",
        "answer": """
<p>Generic constraints limit the allowable types that can be supplied for a type parameter <code>T</code>.</p>
<pre><code>// Constraint: T must have a .length property of type number
interface HasLength {
  length: number;
}

function logLength&lt;T extends HasLength&gt;(item: T): number {
  return item.length;
}

logLength("Hello");      // OK (strings have length)
logLength([1, 2, 3]);    // OK (arrays have length)
// logLength(12345);     // Error: Argument of type 'number' does not have 'length'</code></pre>
""",
        "tags": ["typescript", "generics", "constraints", "extends"]
    },
    {
        "deck": "Web Tech::TypeScript::Generics",
        "topic": "Generic Constraints",
        "question": "How does the <code>keyof</code> operator combine with Generics to safely retrieve an object's property?",
        "answer": """
<p>Combining <code>keyof</code> with a generic constraint ensures that the key parameter <code>K</code> can only be a valid property key of object <code>T</code>, and the return type matches that property's exact type <code>T[K]</code>:</p>
<pre><code>function getProperty&lt;T, K extends keyof T&gt;(obj: T, key: K): T[K] {
  return obj[key];
}

const user = { id: 1, name: "Tushar", isActive: true };

const name = getProperty(user, "name");     // Type: string
const isActive = getProperty(user, "isActive"); // Type: boolean
// getProperty(user, "email"); // Compiler Error: Argument '"email"' is not assignable to 'id' | 'name' | 'isActive'</code></pre>
""",
        "tags": ["typescript", "generics", "keyof", "indexed-access"]
    },

    # --- TYPE NARROWING & GUARDS ---
    {
        "deck": "Web Tech::TypeScript::Narrowing & Guards",
        "topic": "Type Guards",
        "question": "What is a <b>User-Defined Type Guard</b> (Type Predicate) in TypeScript?",
        "answer": """
<p>A User-Defined Type Guard is a function whose return type annotation is a <b>Type Predicate</b> of the form <code>param is Type</code>.</p>
<p>When the function returns <code>true</code>, TypeScript narrows the type of <code>param</code> to <code>Type</code> in subsequent conditional blocks.</p>
<pre><code>interface AdminUser { role: "admin"; permissions: string[]; }
interface RegularUser { role: "user"; }

type AppUser = AdminUser | RegularUser;

function isAdmin(user: AppUser): user is AdminUser {
  return user.role === "admin";
}

function handle(user: AppUser) {
  if (isAdmin(user)) {
    console.log(user.permissions); // Narrowed to AdminUser!
  }
}</code></pre>
""",
        "tags": ["typescript", "type-guards", "type-predicates", "narrowing"]
    },
    {
        "deck": "Web Tech::TypeScript::Narrowing & Guards",
        "topic": "Discriminated Unions",
        "question": "What is a <b>Discriminated Union</b> (Tagged Union), and how is it used for type safety?",
        "answer": """
<p>A <b>Discriminated Union</b> is a pattern where a group of types each contain a common property (the <i>discriminant</i> or <i>tag</i>) with a unique literal type.</p>
<pre><code>interface LoadingState { status: "loading"; }
interface SuccessState { status: "success"; data: string[]; }
interface ErrorState   { status: "error"; error: Error; }

type FetchState = LoadingState | SuccessState | ErrorState;

function render(state: FetchState) {
  switch (state.status) {
    case "loading": return "Spinner...";
    case "success": return `Items: ${state.data.length}`;
    case "error":   return `Error: ${state.error.message}`;
  }
}</code></pre>
<p>TypeScript narrows the union to the exact matching variant within each <code>case</code> block.</p>
""",
        "tags": ["typescript", "discriminated-unions", "tagged-unions", "patterns"]
    },

    # --- OPERATORS, ASSERTIONS & SATISFIES ---
    {
        "deck": "Web Tech::TypeScript::Operators & Assertions",
        "topic": "const Assertions",
        "question": "What does the <code>as const</code> assertion do to an array or object in TypeScript?",
        "answer": """
<p>The <code>as const</code> assertion applies 3 key transformations:</p>
<ol>
  <li><b>Prevents Type Widening:</b> Literal types are not widened (e.g. <code>"admin"</code> stays <code>"admin"</code> instead of widening to <code>string</code>).</li>
  <li><b>Readonly Properties:</b> Object properties and array members become deeply <b><code>readonly</code></b>.</li>
  <li><b>Arrays to Tuples:</b> Array literals are inferred as <b>readonly tuples</b> with fixed length and order rather than generic arrays.</li>
</ol>
<pre><code>const colors = ["red", "green", "blue"] as const;
// Inferred as: readonly ["red", "green", "blue"] (not string[])
// colors.push("yellow"); // Error: Property 'push' does not exist on readonly tuple</code></pre>
""",
        "tags": ["typescript", "as-const", "assertions", "immutability"]
    },
    {
        "deck": "Web Tech::TypeScript::Operators & Assertions",
        "topic": "The satisfies Operator",
        "question": "What does the <b><code>satisfies</code></b> operator (TS 4.9+) do, and how does it differ from a type annotation?",
        "answer": """
<p>The <code>satisfies</code> operator validates that an expression matches a type contract <b>WITHOUT widening or erasing its specific inferred literal types</b>.</p>
<pre><code>type Palette = Record&lt;string, string | [r: number, g: number, b: number]&gt;;

// Using type annotation (widens property type to 'string | [number, number, number]'):
const p1: Palette = { primary: "#3b82f6", accent: [244, 63, 94] };
// p1.primary.toUpperCase(); // Error: Property 'toUpperCase' does not exist on array!

// Using 'satisfies' (validates against Palette, but preserves specific string inference):
const p2 = { primary: "#3b82f6", accent: [244, 63, 94] } satisfies Palette;
p2.primary.toUpperCase(); // OK! TypeScript knows primary is specifically a string.</code></pre>
""",
        "tags": ["typescript", "satisfies", "operators", "inference"]
    },

    # --- DECLARATIONS & DTS ---
    {
        "deck": "Web Tech::TypeScript::Declarations & .d.ts",
        "topic": "Declaration Files",
        "question": "What is the purpose of a <code>.d.ts</code> declaration file, and how is it generated?",
        "answer": """
<p>A <code>.d.ts</code> file contains <b>ambient type declarations only</b>; it contains no executable JavaScript runtime code.</p>
<p>It acts as the public typing contract for compiled JavaScript libraries, allowing TypeScript consumers to receive full autocomplete and type safety.</p>
<p><b>Generation:</b> Enable <code>"declaration": true</code> in <code>tsconfig.json</code> and run <code>npx tsc</code>.</p>
""",
        "tags": ["typescript", "dts", "declarations", "compiler"]
    },

    # --- TYPESCRIPT IN REACT ---
    {
        "deck": "Web Tech::TypeScript::React Typing",
        "topic": "React with TypeScript",
        "question": "What is the difference between <code>React.ReactNode</code> and <code>React.ReactElement</code> when typing component children?",
        "answer": """
<ul>
  <li><b><code>React.ReactNode</code>:</b> The most permissive type representing anything that React can physically render (JSX elements, strings, numbers, fragments, booleans, <code>null</code>, <code>undefined</code>, or arrays of these). <i>Best choice for typing <code>children</code> props.</i></li>
  <li><b><code>React.ReactElement</code>:</b> A strict object representation created by <code>React.createElement</code> (a JSX tag like <code>&lt;div /&gt;</code>). It <b>excludes</b> strings, numbers, null, and raw text.</li>
</ul>
""",
        "tags": ["typescript", "react", "react-node", "children"]
    },
    {
        "deck": "Web Tech::TypeScript::React Typing",
        "topic": "React with TypeScript",
        "question": "How do you properly type <code>useRef</code> for accessing a DOM element versus storing a mutable value?",
        "answer": """
<ul>
  <li><b>DOM Element Reference:</b> Pass the specific HTML element interface and initialize with <code>null</code>. The returned ref's <code>.current</code> property is <code>HTMLInputElement | null</code>:
    <pre><code>const inputRef = useRef&lt;HTMLInputElement&gt;(null);
// In JSX: &lt;input ref={inputRef} /&gt;</code></pre>
  </li>
  <li><b>Mutable Value Reference:</b> Pass the initial value directly. The returned ref's <code>.current</code> property is directly mutable:
    <pre><code>const timerIdRef = useRef&lt;number&gt;(0);
timerIdRef.current = window.setInterval(...);</code></pre>
  </li>
</ul>
""",
        "tags": ["typescript", "react", "use-ref", "dom"]
    },
    {
        "deck": "Web Tech::TypeScript::React Typing",
        "topic": "React with TypeScript",
        "question": "How do you type HTML Form and Button Events in React with TypeScript?",
        "answer": """
<pre><code>// Button Click Event:
const handleClick = (e: React.MouseEvent&lt;HTMLButtonElement&gt;) => {
  e.preventDefault();
  console.log("Clicked:", e.clientX);
};

// Input Change Event:
const handleChange = (e: React.ChangeEvent&lt;HTMLInputElement&gt;) => {
  console.log("Value:", e.target.value);
};

// Form Submit Event:
const handleSubmit = (e: React.FormEvent&lt;HTMLFormElement&gt;) => {
  e.preventDefault();
};</code></pre>
""",
        "tags": ["typescript", "react", "events", "forms"]
    },

    # --- ADVANCED TYPESCRIPT EXPANSIONS ---
    {
        "deck": "Web Tech::TypeScript::Advanced Types",
        "topic": "Conditional Types",
        "question": "How do <b>Conditional Types</b> work in TypeScript?",
        "answer": """
<p>Conditional types take the form <code>T extends U ? X : Y</code>.</p>
<p>If the type <code>T</code> is assignable to <code>U</code>, the type resolves to <code>X</code>; otherwise, it resolves to <code>Y</code>.</p>
<pre><code>type IsString&lt;T&gt; = T extends string ? "yes" : "no";

type A = IsString&lt;string&gt;; // "yes"
type B = IsString&lt;number&gt;; // "no"

// Distributive conditional types over unions:
type ToArray&lt;T&gt; = T extends any ? T[] : never;
type C = ToArray&lt;string | number&gt;; // string[] | number[]</code></pre>
""",
        "tags": ["typescript", "conditional-types", "advanced-types"]
    },
    {
        "deck": "Web Tech::TypeScript::Advanced Types",
        "topic": "The infer Keyword",
        "question": "What is the <b><code>infer</code></b> keyword in TypeScript, and how is it used to extract return types?",
        "answer": """
<p>The <code>infer</code> keyword can only be used within the conditional <code>extends</code> clause to declare a type variable whose type is <b>deduced by the compiler from context</b>.</p>
<div class="callout">
  <b>Implementing ReturnType&lt;T&gt; from scratch:</b>
</div>
<pre><code>type MyReturnType&lt;T&gt; = T extends (...args: any[]) =&gt; infer R ? R : never;

function getChaiRecipe() {
  return { spice: "Cardamom", milk: "Oat" };
}

type Recipe = MyReturnType&lt;typeof getChaiRecipe&gt;;
// Inferred as: { spice: string; milk: string; }</code></pre>
""",
        "tags": ["typescript", "infer", "conditional-types", "metaprogramming"]
    },
    {
        "deck": "Web Tech::TypeScript::Advanced Types",
        "topic": "Mapped Types",
        "question": "What are <b>Mapped Types</b> in TypeScript, and how do you remap keys using <code>as</code>?",
        "answer": """
<p>Mapped types build new object types by transforming properties of an existing type using the syntax <code>[P in keyof T]</code>:</p>
<pre><code>// Modifying flags:
type Readonly&lt;T&gt; = { readonly [P in keyof T]: T[P] };
type Optional&lt;T&gt; = { [P in keyof T]?: T[P] };

// Key Remapping via 'as' (TS 4.1+):
type Getters&lt;T&gt; = {
  [K in keyof T as `get${Capitalize&lt;string & K&gt;}`]: () => T[K]
};

interface User { name: string; age: number; }
type UserGetters = Getters&lt;User&gt;;
// Generates: { getName: () => string; getAge: () => number; }</code></pre>
""",
        "tags": ["typescript", "mapped-types", "key-remapping", "utility-types"]
    },
    {
        "deck": "Web Tech::TypeScript::Advanced Types",
        "topic": "Template Literal Types",
        "question": "What are <b>Template Literal Types</b> in TypeScript?",
        "answer": """
<p>Template literal types allow string manipulation and union generation using JS template literal syntax within the type system:</p>
<pre><code>type EventType = "click" | "hover";
type Target = "button" | "card";

// Generates Cartesian product union of all combinations:
type HandlerName = `on${Capitalize&lt;EventType&gt;}${Capitalize&lt;Target&gt;}`;
// Inferred as: "OnClickButton" | "OnClickCard" | "OnHoverButton" | "OnHoverCard"</code></pre>
""",
        "tags": ["typescript", "template-literal-types", "strings"]
    },
    {
        "deck": "Web Tech::TypeScript::Advanced Types",
        "topic": "Utility Types",
        "question": "Explain <code>Awaited&lt;T&gt;</code>, <code>Exclude&lt;T, U&gt;</code>, and <code>Extract&lt;T, U&gt;</code>.",
        "answer": """
<ul>
  <li><b><code>Awaited&lt;T&gt;</code>:</b> Unwraps nested Promises recursively to reveal the underlying resolved type (models <code>await</code>).
    <pre><code>type X = Awaited&lt;Promise&lt;Promise&lt;string&gt;&gt;&gt;; // string</code></pre>
  </li>
  <li><b><code>Exclude&lt;T, U&gt;</code>:</b> Removes types in <code>U</code> from union <code>T</code>.
    <pre><code>type T1 = Exclude&lt;"a" | "b" | "c", "a"&gt;; // "b" | "c"</code></pre>
  </li>
  <li><b><code>Extract&lt;T, U&gt;</code>:</b> Extracts types in union <code>T</code> that are assignable to <code>U</code>.
    <pre><code>type T2 = Extract&lt;string | number | boolean, string | boolean&gt;; // string | boolean</code></pre>
  </li>
</ul>
""",
        "tags": ["typescript", "utility-types", "awaited", "exclude", "extract"]
    },
    {
        "deck": "Web Tech::TypeScript::React Typing",
        "topic": "React with TypeScript",
        "question": "How do you type a <b>Generic React Component</b> in TypeScript?",
        "answer": """
<pre><code>interface ListProps&lt;T&gt; {
  items: T[];
  renderItem: (item: T, index: number) => React.ReactNode;
}

export function List&lt;T&gt;({ items, renderItem }: ListProps&lt;T&gt;) {
  return (
    &lt;ul&gt;
      {items.map((item, index) => (
        &lt;li key={index}&gt;{renderItem(item, index)}&lt;/li&gt;
      ))}
    &lt;/ul&gt;
  );
}

// Consumed with automatic generic inference:
&lt;List
  items={["Masala Chai", "Ginger Tea"]}
  renderItem={(tea) => &lt;b&gt;{tea.toUpperCase()}&lt;/b&gt;}
/&gt;</code></pre>
""",
        "tags": ["typescript", "react", "generics", "components"]
    },
    {
        "deck": "Web Tech::TypeScript::React Typing",
        "topic": "React with TypeScript",
        "question": "How do you strictly type <code>useReducer</code> actions using Discriminated Unions?",
        "answer": """
<pre><code>interface State { count: number; }

type Action =
  | { type: "increment"; amount: number }
  | { type: "decrement"; amount: number }
  | { type: "reset" };

function reducer(state: State, action: Action): State {
  switch (action.type) {
    case "increment": return { count: state.count + action.amount };
    case "decrement": return { count: state.count - action.amount };
    case "reset":     return { count: 0 };
    default:
      const _check: never = action;
      return state;
  }
}

const [state, dispatch] = useReducer(reducer, { count: 0 });
dispatch({ type: "increment", amount: 5 }); // Type-safe dispatch!</code></pre>
""",
        "tags": ["typescript", "react", "useReducer", "discriminated-unions"]
    }
]
