---
sidebar_label: "05 · Name a thing or call a function"
mdx:
  format: md
---

# Lesson 05 — Name a thing or call a function

> **Chapter 06** · **Phase 1** · **Estimated time**: 35 min

## 1. PulseShop incident

Checkout asks the stock service to set two mugs aside. One team owns both programs. Each side wrote its own JSON code by hand. On Tuesday a developer renames `count` to `quantity` in the stock service and forgets checkout. Every reservation fails for ten minutes, and both programs had passed their tests.

## 2. Why is there more than one way to ask?

Two ways to get a coffee. At a shelf, you take the thing called "coffee" and pay. At a counter, you say "make me a coffee with milk". The first is organised around things, the second around actions.

So far you have designed an API for strangers. Forty companies call it from code you will never see. Checkout and stock are different. One team can read, change and deploy both.

In both cases the caller asks and the server answers. What differs is **how much the two programs may share**. Strangers can share a document. One team can also share a file that builds code for both sides, so that a forgotten rename shows up before anybody deploys.

## 3. Two styles for the same request

A **resource API** names a thing and applies a method to it, as in Lesson 01. **RPC**, a remote procedure call, names an operation and passes values, as if you called a function.

```text
resource API   POST /v1/reservations  {"sku":"MUG-1","count":2}    201, /v1/reservations/R7
RPC            ReserveStock(sku: "MUG-1", count: 2)                reservation R7
```

**gRPC** is a widely used RPC framework. Both programs share one definition, usually written in the **Protocol Buffers** format:

```text
message StockRequest { string sku = 1; int32 count = 2; }
```

A **compiler** turns source code into a runnable program and reports mistakes before it runs. A **typed language**, such as TypeScript, checks field names at that step. **Binary** data is packed into compact bytes instead of readable text.

A tool turns this file into code for each program's language. If checkout uses a field that the definition does not have, the compiler complains in a typed language. That would have caught the rename.

The numbers matter. The binary data that travels between the programs contains 1 and 2 instead of `sku` and `count`. This makes messages small, and a renamed field changes nothing for programs already running.

gRPC also defines **deadlines** (Chapter 03, Lesson 05). A call can carry the time by which the answer must arrive. It runs over HTTP/2. Code in a web page cannot control HTTP/2 closely enough for it, so browsers need a variant called gRPC-Web and usually a proxy that translates.

**What the function call hides.** `ReserveStock(...)` looks local. It can still be slow, fail or finish without telling you. After a passed deadline the reservation may exist or not.

### How the definition catches mistakes

1. The team writes the definition file.
2. A tool reads it and generates a `StockRequest` type in each program's language.
3. Checkout's code uses that type.
4. A developer renames `count` to `quantity` in the definition and regenerates.
5. When checkout regenerates its types and runs the type check, lines that still say `count` fail before release.

This protects only code that is regenerated and checked again. A program already running still holds its old definition. Hand-written JSON has no automatic step 5, so it needs a test that runs both programs together.

## 4. A number is used twice

**Illustrative trace.** The team removes `count` and gives its number to a new field. The stock service still runs last week's code.

```text
last week    string sku = 1;   int32 count = 2;
today        string sku = 1;   int32 warehouse = 2;

checkout, new code     sends   1: "MUG-1", 2: 7        meaning warehouse 7
stock, old code        reads   1: "MUG-1", 2: 7        reserves 7 mugs
```

Nothing fails. This is the worst row from Lesson 04 again: same shape, other meaning. Never reuse a retired number. Protocol Buffers lets you mark it as reserved, and the tool then refuses it.

![New checkout code sends field 2 with the value 7, meaning warehouse 7. The message contains only the numbers. The old stock code reads field 2 as a count and reserves 7 mugs.](../figures/06-05-number-reuse.svg "The message carries no names, only numbers. Each side looks up 2 in its own copy of the definition.")

So a shared definition does not remove the rules for changing a contract. It moves them. Keeping a field's number, type and meaning keeps the binary messages compatible across a rename, although generated source code and any JSON form of the message still use names. A number, once retired, must stay retired.

How do you choose?

| Question | Points to a resource API | Points to RPC |
| --- | --- | --- |
| Who controls both programs? | Strangers, each on their own schedule | One team, or teams that share a definition |
| Who calls? | Browsers, scripts, partners | Your own services |
| Should caches and proxies understand it? | Yes, a `GET` can be stored | Rarely matters |
| What do you share? | Addresses, methods and a document | A definition file and generated code |

**Where the model breaks.** The two sides of the table are tendencies. Some companies offer gRPC to outside customers, together with ready-made libraries. Others generate code from a description of a resource API. Ask the first question before all others.

## 5. Trade-offs and misconceptions

- **RPC is not a protocol.** JSON over HTTP with addresses like `/reserveStock` is RPC, too. gRPC is one framework that adds a definition, a format and deadlines.
- **"gRPC is faster" needs a measurement.** Binary messages are often smaller and cheaper to read. If the call waits 80 ms on a database, saving 1 ms of reading changes little.
- **A generated function invites too many calls.** Fetching 50 products with 50 calls costs 50 round trips. It looks like an ordinary loop. Offer one call for a list.
- **Binary data is harder to look at.** With a resource API a clerk can test a request with a common command-line tool. With gRPC you need the definition and a special tool.
- **Safe and idempotent still matter.** A `GET` promises that repeating it is harmless. An operation name promises nothing, so its documentation has to say so.
- **Two styles cost two sets of habits.** A small team may be better off with one style everywhere, even where the other would fit slightly better.

## 6. Knowledge Check

1. An engineer calls `ReserveStock` as if it were a local function and does nothing when the deadline passes. Which outcomes is the code ignoring?
2. A partner asks for your definition file so that it can call `ReserveStock` directly. What would you gain, and which promise from Lesson 04 becomes harder to keep?
3. The team renames `count` to `quantity` again, first with hand-written JSON and then in the shared definition with the same number. The stock service is updated a day before checkout. What happens during that day in each case?

## 7. Micro-exercise

Choose a style for the partner order API, for checkout calling the stock service, and for a nightly script that a warehouse clerk runs. For each, give the fact that decided it and one fact that would reverse the decision. Then write the request for one of them in both styles.

## 8. Feedback and correction

Send your three choices and answers with `READY`. The instructor will change who owns one of the two programs and ask whether your choice still stands. Correct any choice that rests only on speed.
