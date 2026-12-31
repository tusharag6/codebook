---
sidebar_label: "01 · Oop mental model"
mdx:
  format: md
---

# Lesson 01 — Objects, Encapsulation & Protecting Invariants

> **Chapter 00** · **Phase 1 (Learn-First Gate)** · **Estimated time**: 20–30 min  
> **Scope**: One core concept — using objects and encapsulation to protect business rules (**invariants**). Interfaces, composition, and Vitest come in Lessons 02 and 03.

---

## 1. PulseShop Incident

On PulseShop's first weekend launch, a bug slipped into checkout. Customers were applying a store-credit voucher worth ₹500 to an order, and somehow three accounts ended up with **negative wallet balances** (e.g., `-₹350`).

Looking at the code, every route directly edited a plain object:

```ts
// Scattered across checkout, refunds, and admin scripts
wallet.balance = wallet.balance - orderTotal;
```

One route checked `if (wallet.balance >= orderTotal)`. Another route forgot the check. A third route passed a negative `refundAmount` by mistake and accidentally subtracted money.

---

## 2. Why This Concept Exists

Without **encapsulation** (keeping data together with the rules allowed to change it):

- Every place that touches a plain object must remember every business rule.
- One forgotten `if` check corrupts data across the entire system.
- When a rule changes (say, adding a minimum balance or a hold amount), you have to hunt through every file in the codebase.

An **invariant** is a rule that must *always* be true for an object to remain valid — for example: *"A PulseShop wallet balance can never be negative."*

---

## 3. Mental Model & Internal Workings

Think of an object like a **bank teller window**, not an open cash drawer:

- **Open cash drawer** (plain object): Anyone can grab cash, drop in fake notes, or leave the drawer negative.
- **Teller window** (encapsulated class): The cash sits behind glass (`private` / `#`). Outsiders cannot change `balance` directly. They must ask through a named operation (`credit`, `debit`), and the teller enforces every rule before updating the cash.

![On the left, checkout, refunds and admin each write the balance directly and it ends at minus 350 rupees. On the right, all three must call debit or credit, which check the rules before touching the private balance.](../figures/00-01-teller.svg "Left: three routes, three chances to forget a rule. Right: one guarded way in, so the rule is written once.")

### Core Definitions

- **Class**: A blueprint describing what data (state) an object holds and what operations (methods) it allows.
- **Instance**: One concrete object created from a class (e.g., `aliceWallet`).
- **Encapsulation**: Hiding internal state so callers can only read or mutate it through controlled methods that enforce invariants.
- **Invariant**: A condition that must stay true before and after every method call (e.g., `balance >= 0`).
- **Boundary validation**: Rejecting invalid inputs (like negative amounts or `NaN`) right at the entry of a method before mutating state.

### TypeScript-Specific Internal Reality (Important!)

Because TypeScript compiles down to JavaScript:

| Mechanism | Syntax | Enforced at | Can runtime JS bypass it? |
| --- | --- | --- | --- |
| TypeScript `private` | `private balance: number` | **Compile time** (type checker) | Yes — erased in JS output |
| JS private field | `#balance: number` | **Runtime** (JS engine) | No — hard engine-level error |
| TypeScript `readonly` | `readonly id: string` | **Compile time** | Yes — erased in JS output |

---

## 4. Diagram & Small Example

```mermaid
flowchart LR
    Caller["Checkout / Refund Route"] -->|"debit(30000)"| Gate["Method Guard\n(amount > 0? amount <= balance?)"]
    Gate -->|"Valid"| State["#balancePaise: 50000 -> 20000"]
    Gate -->|"Invalid"| Err["Throw Error\n(#balancePaise unchanged: 50000)"]
```

A small, self-contained example:

```ts
class StoreWallet {
  #balancePaise: number; // Whole paise: no fractions to round

  constructor(initialPaise: number) {
    if (!Number.isSafeInteger(initialPaise) || initialPaise < 0) {
      throw new Error("Initial balance must be a non-negative safe integer");
    }
    this.#balancePaise = initialPaise;
  }

  get balancePaise(): number {
    return this.#balancePaise;
  }

  debit(amountPaise: number): void {
    if (!Number.isSafeInteger(amountPaise) || amountPaise <= 0) {
      throw new Error("Debit amount must be a positive safe integer");
    }
    if (amountPaise > this.#balancePaise) {
      throw new Error("Insufficient balance");
    }
    this.#balancePaise -= amountPaise;
  }
}
```

Four words in that code:

- `constructor` runs once, when `new StoreWallet(50000)` creates an instance.
- `this` is the instance the method was called on.
- `get` makes a **getter**: a method you read like a field, `wallet.balancePaise`. There is no setter, so callers cannot assign to it.
- `Number.isSafeInteger` accepts only whole numbers that JavaScript stores exactly, up to 9,007,199,254,740,991. Above that, subtracting 1 can change nothing: `2 ** 54 - 1 === 2 ** 54` is `true`. Such a debit would seem to work and take no money.

**Trace** (`wallet = new StoreWallet(50000)`):
1. `wallet.debit(20000)` → positive integer? yes → `20000 <= 50000`? yes → `#balancePaise` becomes `30000`.
2. `wallet.debit(40000)` → positive integer? yes → `40000 <= 30000`? **no** → throws `"Insufficient balance"`; state stays `30000`.
3. `wallet.debit(-100)` → positive integer? **no** → throws; state stays `30000`.

*Note on distributed systems later*: This protects invariants **inside one process**. When two servers debit the same wallet simultaneously in production, in-memory encapsulation alone is *not* enough — we will solve that with database transactions and locks in Module 4 (Chapter 12).

---

## 5. Trade-Offs & Common Misconceptions

- **Misconception 1 — "OOP means making classes for everything."**  
  Pure functions operating on plain data are often simpler and clearer when there is no mutable state or invariant to protect (e.g., calculating a cart subtotal from a list of items).
- **Misconception 2 — "Adding getters and setters for every field is encapsulation."**  
  A blind `setBalance(newVal)` exposes the cash drawer again. Real encapsulation exposes *intent* (`debit`, `credit`, `applyRefund`) that enforces rules, not raw field setters.
- **Misconception 3 — "`private` prevents runtime tampering."**  
  In TypeScript, `private` disappears at runtime. `#field` enforces privacy at runtime, with a minor cost: `JSON.stringify(wallet)` returns `{}` here. The `balancePaise` getter does not help, because it belongs to the class and not to the instance. Read `wallet.balancePaise` yourself, or add a `toJSON()` method.
- **Trade-off**: Slightly more code upfront vs. far fewer "how did this field become impossible?" bugs across a growing codebase.

---

## 6. Knowledge Check (Answer in Your Own Words)

Reply with brief answers (no need to be formal):

1. In your own words, what is an **invariant**? Give one invariant for a PulseShop **shopping cart item** or **product inventory count**.
2. Suppose `StoreWallet` exposes a public method `setBalance(amount: number)` instead of `debit` / `credit`. Why does that break the main benefit of encapsulation?
3. What is the difference between TypeScript's `private balance` and JavaScript's `#balance`?
4. **Predict**: You have an immutable helper function `formatPrice(paise: number): string` with no internal state. Would you wrap it in a class? Why or why not?

---

## 7. Quick Modeling Micro-Exercise (Optional, 5 min — No Code Required)

PulseShop wants to track **product stock** (`sku`, `availableCount`). Write 2–3 bullet points naming:
- One invariant that must always hold.
- Two or three *intent-based* methods (not raw setters) callers should use.
- One invalid input each method must reject.

---

## 8. Feedback & Next Step

Reply with your answers to Section 6 (and Section 7 if you try it), plus **`READY`** when you want to move on.  
I will **assess your answers and clear up any gaps first** before advancing to **Lesson 02 — Interfaces, Contracts & Composition vs. Inheritance**.
