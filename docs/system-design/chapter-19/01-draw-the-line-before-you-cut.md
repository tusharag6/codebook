---
sidebar_label: "01 · Draw the line before you cut"
mdx:
  format: md
---

# Lesson 01 — Does the search team need its own service?

> **Chapter 19** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

PulseShop is one application with one database. Three teams work on it. On Thursday the search team wants to release a new ranking. The release is stopped because the checkout team's tests fail on an unrelated change. Someone writes "microservices" on the whiteboard. Everyone nods, and nobody says which problem that would solve.

To **release** or **deploy** is to put a new version into the running shop. Here all three teams' code goes out together, so a failing test anywhere stops everyone.

## 2. Why ask what forces a split?

A **monolith** is an application that is built and deployed as one unit. **Microservices** are the opposite choice: many small applications, each deployed on its own, that talk over the network.

Splitting has a price that starts on the first day. A function call becomes a network call that can be slow, fail or time out. One database transaction becomes several. Every service needs its own release, monitoring and someone who answers at night. The benefits arrive only if you had the problem they solve. So name the problem first, with a number.

Take "reserve one lamp". Inside one application it is a function call inside one transaction: it happens or it does not. Across two services the request can be lost, the reply can be lost after the lamp was reserved, or the other service can be in the middle of a release. Each case needs code and a decision.

## 3. The option in the middle

A **module** is a part of the code with a clear job and a small public surface. Other parts use the surface and nothing else. A monolith whose modules respect such boundaries is a **modular monolith**.

Think of rooms in one house. Each has walls and one door, and you do not reach through the wall into the next room. Microservices are separate houses: the walls are stronger, and every visit means going outside.

Without a boundary, search reaches into checkout's data:

```ts
import { cartRows } from "../checkout/internal/cart-table.js";
```

With one, it asks a question that checkout promises to answer:

```ts
import { popularProducts } from "../checkout/index.js";
const top = await popularProducts({ days: 7 });
```

In the first line, search reads checkout's table directly, so checkout cannot rename a column without breaking search. In the second, search only knows the name `popularProducts` and what it returns. Checkout may change everything behind it.

A rule in the build can reject the first import. Each module also owns its tables. No other module reads them directly.

The two choices are independent. **Where the boundaries are** is a question about code and data. **How many units you deploy** is a question about operation. Microservices with bad boundaries are still a tangle, now with a network in it.

![Four combinations. One process with tangled modules, one process with clean modules, four processes with tangled links and four processes with clean links.](../figures/19-01-two-choices.svg "Dashed boxes are processes. Going down untangles the lines. Going right only puts a network between them.")

These are real forces that justify a separate deployment:

| Force | What you would measure |
| --- | --- |
| **Release independence.** Teams block each other. | hours a finished change waits for others |
| **Different resources.** One part needs far more memory or other hardware. | cost of copying the whole application for that part |
| **Failure isolation.** One part crashes the shared process. | incidents in checkout caused by that part |
| **Different rules.** One part handles data that few people may see. | an audit or legal requirement |

"The code is messy" is not in the table. A boundary fixes that, and you need the boundary anyway.

## 4. Do the numbers force it?

**Theoretical estimate**, with synthetic numbers. The release pipeline runs one release at a time. It takes 40 min: 30 min of tests and 10 min to deploy. A working day has 8 h, or 480 min. That allows 480 ÷ 40 = 12 releases a day.

A **release pipeline** is the automatic chain of steps that tests and deploys a change. Because it runs one release at a time, the day has room for only a fixed number of them: `working minutes ÷ minutes per release`.

| Situation | Releases wanted per day | Room for 12? |
| --- | --- | --- |
| Three teams today | 9 | yes, but a failed run blocks everybody behind it |
| After the planned hiring | 20 | no, 8 wait until the next day, every day |

The team first tries the cheap fix. With real module boundaries, a change to search runs only the tests of search and of the modules that use it. That takes 8 min instead of 30, so a release takes 18 min. 480 ÷ 18 gives 26 releases a day. The future need fits, with no network involved.

Now look at label printing. The label worker from Chapter 17 still runs inside the web application's process. The courier's library has a memory leak that crashes this process three times a week. A **memory leak** means that the code keeps taking memory and never gives it back, until the process dies. Each crash takes checkout down with it for about 2 min. No module boundary can stop that, because modules share one process. This is a real force. The worker already receives its jobs through a queue, so moving it into its own process is a natural first split.

After that split the leak can still kill the label worker, but it no longer takes checkout with it. Label jobs wait in the queue while the worker restarts, using the backlog ideas of Chapter 17.

One decision was "not yet" and the other "yes". Both came from the same application on the same day.

## 5. Trade-offs and misconceptions

- **"Microservices scale and monoliths do not."** You can run twenty copies of a monolith behind a load balancer. The limit is usually the shared database, and a split does not remove that by itself.
- **"One small part is busy, so split it."** Copies of the whole application cost some extra memory. Compare that cost with the cost of running one more service.
- **A shared database keeps services tied together.** If two services read the same tables, changing a column still needs both teams on the same day.
- **You will get some boundaries wrong at first.** Moving a function between modules takes an afternoon. Moving it between services means changing contracts, data and releases. That is the main argument for starting with one unit.
- **A split needs skills you must already have.** Automatic releases, monitoring and quick setup of servers come first.
- A modular monolith has real limits. One process has one memory, one language version and one crash. Boundaries also decay unless a tool checks them.

## 6. Knowledge Check

1. After the hiring, tests for a typical change grow to 14 min, still with 10 min to deploy. How many releases fit into a day? Is a split forced now, and what would you try first?
2. Two teams use separate services but one shared `orders` table. Which benefit in the table of forces did they get, and which did they not get?
3. The team says that search needs its own service because "its code is hard to understand". What would you ask for before you agree?

## 7. Micro-exercise

Take three parts of PulseShop, for example search, checkout and image resizing. For each, write the public question it answers and the data it owns. Name the strongest force for a split, with a number you would measure. Then decide "stay" or "split".

## 8. Feedback and correction

Send your three decisions and your answers with `READY`. The instructor will ask for the evidence behind each force, check that you separated the boundary from the deployment, and look for data that two parts both write. Change any "split" that a module boundary alone would solve.
