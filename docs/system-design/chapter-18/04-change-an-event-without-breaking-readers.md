---
sidebar_label: "04 · Change an event without breaking readers"
mdx:
  format: md
---

# Lesson 04 — A renamed field emptied every receipt

> **Chapter 18** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

The order team renames `total` to `totalCents` in the `order.paid` event. Their tests pass and they release at 11:00. From 11:01 every receipt says "You paid undefined". The receipt service was not changed. The order team did not know that it read that field.

A **field** is one named value inside the event, such as `total`. `undefined` is what JavaScript gives when you read a field that is not there.

## 2. Why is an event harder to change than a function?

In TypeScript, when you rename a required field of a type that a function takes, the compiler shows you the callers that share that type and still use the old name. An event has no such list. Its readers live in other services, run by other people and released on other days.

A **compiler** is the tool that checks and translates the code before it runs. It can only check code that it is given, and the other services are built separately.

Time makes it harder. For a while, old and new versions of a service run side by side. Events wait in queues, sit in a dead-letter queue, or are kept for weeks. A reader released today may receive an event written last month. A publisher released today may reach a reader that is updated next month.

So an event is a contract between a writer and readers of **different ages**. The agreed fields, their types and meanings are its **schema**. Changing a schema over time without breaking either side is **schema evolution**.

## 3. Two directions to check

For every change, ask two separate questions.

- **Can a new reader handle an old event?** If yes, the change is **backward compatible**. You need this when old events are still waiting or stored.
- **Can an old reader handle a new event?** If yes, the change is **forward compatible**. You need this when the publisher is released before its readers.

Two habits of a careful reader make most changes safe. It **ignores fields it does not know**, and it **uses a default when an optional field is missing**.

**Reading the two directions.** "Backward" looks back in time: today's reader meets yesterday's event. "Forward" looks ahead: yesterday's reader meets today's event. A change that passes both can be released in any order, which is what independent teams need.

```ts
type OrderPaid = { orderId: string; total: number; currency?: string };
const currency = event.currency ?? "EUR"; // events before March have no currency
```

The `?` after `currency` says that the field may be absent. `??` means "if the value on the left is missing, use the one on the right". The words **old** and **new** in the table below say when the event was written or the reader released.

With such readers:

| Change | New reader, old event | Old reader, new event |
| --- | --- | --- |
| Add an optional field with a default | works, uses the default | works, ignores it |
| Add a field the new reader requires | **fails** | works, ignores it |
| Remove a field that old readers require | works | **fails** |
| Rename a field | **fails** | **fails** |
| Change `total` from euros to cents | **wrong number** | **wrong number** |

The last row is the worst one. Nothing fails. The type is still a number, every check passes, and customers see 100 times the price. No tool can see a change of meaning. A new meaning needs a new name.

For an order of 49.90 euros, the old event says `"total": 49.9` and a changed one says `"total": 4990`. Both are valid numbers. A reader that expects euros prints 4990 euros.

## 4. Renaming in five safe steps

The order team still wants `totalCents`. Never replace a field in one step. Add the new one, move the readers, then remove the old one.

| Step | Event contains | Receipt reads | Safe to stop here? |
| --- | --- | --- | --- |
| 1. Start | `total` | `total` | yes |
| 2. Publisher sends both | `total`, `totalCents` | `total` | yes |
| 3. Readers prefer the new field and accept the old | both | `totalCents`, or else `total` × 100, rounded | yes |
| 4. Wait until no old event can still arrive | both | the same | yes |
| 5. Publisher stops sending `total` | `totalCents` | `totalCents` | yes |

**Why the steps overlap.** Between steps 2 and 4 every event carries the amount twice, `"total": 49.9` and `"totalCents": 4990`. Old readers find the field they know, and new readers find the new one, so neither team has to release at the same moment as the other.

Step 4 has a length you can calculate. **Theoretical estimate**, with synthetic numbers. The topic keeps events for 7 days (its **retention**), and staff may replay a dead-lettered event for up to 14 days after that. An old event can therefore appear up to 21 days after the last publisher that sends only `total` has stopped. The fallback in the reader must stay at least that long.

![Five steps. The field total is sent in steps 1 to 4, totalCents in steps 2 to 5. The receipt service reads total until step 2 and prefers totalCents from step 3.](../figures/18-04-rename.svg "In every column the receipt finds a field it can read. That is why each step is a safe place to stop.")

Step 5 also needs proof that nobody reads `total` any more. Ask the owners, or record which reader versions are running. "Nobody complained" is not evidence.

The waiting time starts when step 2 has reached every publisher, because older publishers send only `total`. Once their last events have expired, and any replayed ones have been handled, no reader can meet one again. Staff replays count, because a replayed event keeps the shape it had when it was written.

## 5. Trade-offs and misconceptions

- **"JSON is flexible, so we have no schema."** You have one. It is spread over every reader's code, and nobody checks it.
- **A schema registry helps with structure.** It is a service that stores each version of a schema and rejects a change that breaks the chosen rule. Formats such as Avro and Protocol Buffers are often used with one. It cannot judge meaning.
- **A version number in the event is not a plan by itself.** With `"schemaVersion": 2`, every reader still needs to know what to do with 1, 2 and an unknown 3. Prefer changes that need no new version.
- **Sometimes a clean break is right.** Publish `order.paid.v2` next to the old topic, move readers one at a time, then close the old one. That costs double publishing and a period with two truths.
- **Publish less.** Every field you add is a promise. Putting your whole internal order record into the event turns each internal change into a public one.
- Optional fields collect over the years. Plan their removal as carefully as their addition.

## 6. Knowledge Check

1. The order team wants to add `giftMessage`. Old receipts must still print, and a new receipt service must cope with last week's events. State what each side must do, in both directions.
2. The status "paid" is split into "paid" and "partly paid" in the same field, with the same type. Which readers break, and would a check on structure find it?
3. A teammate says "we release all services together on Sunday night, so we can rename in one step". Give two sources of old events that this plan forgets.

## 7. Micro-exercise

Plan the change from one `address` text to separate `street`, `city` and `postcode` fields. Make a table with the steps, the event's content and what each reader does. Add a waiting time, and calculate it from a retention of 3 days and a replay window of 10 days.

## 8. Feedback and correction

Send your migration table and answers with `READY`. The instructor will pick a random step, stop there, and ask whether an old reader and an old event both still work. Rework any step that needs two teams to release at the same moment. Then you can attempt the Task.
