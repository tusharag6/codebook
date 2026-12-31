---
sidebar_label: "03 · One key per intent"
mdx:
  format: md
---

# Lesson 03 — One key for one intention

> **Chapter 08** · **Phase 1** · **Estimated time**: 35 min

## 1. PulseShop incident

After the double charge, PulseShop adds a check. The app sends a random number with each order, and the server looks it up before charging. In testing it works every time. On sale day 14 buyers are charged twice again. In each case the two requests reached different servers within 30 milliseconds.

## 2. Why must the caller say "this is the same one"?

A coat check gives you a numbered ticket. Ask twice with ticket 57 and the clerk knows it is the same coat. Two people with identical black coats hold different tickets. The ticket names the intention, not the contents.

Two equal orders may be one purchase sent twice or two purchases. Only the buyer's side knows. So the caller has to attach a name to the intention: this tap on "Pay", however many times you hear about it. The server then has something to recognise.

That solves half of the problem. The server still has to act on it when two copies arrive at almost the same moment.

## 3. The idempotency key

An **idempotency key** is a value the caller creates for one intended action and sends again with every retry of that action.

```text
POST /v1/orders
Idempotency-Key: 7c1e0f7a-55d4-4d0b-9f0e-2b7a1c6d9e10

{"cartId":"C7", ...}
```

Three rules make it work.

- **Create it before the first attempt, and store it.** If the app creates a new key for each attempt, every retry looks like a new purchase. If the app restarts, it must find the old key again.
- **New intention, new key.** A buyer who really wants a second mug gets a new key.
- **Scope it to the caller.** Two partners may both send `order-1`. The server must treat the pair of partner and key as the name. Otherwise one partner could receive the other's response. Take the caller from the verified login and not from the message.

Use a random value that is long enough not to collide or be guessed. A time stamp is a poor choice, since two taps can share it.

## 4. Look up, then act: the gap

**Illustrative trace.** Two copies of one request reach servers A and B. The server's rule is "if the key is unknown, charge and then save the key".

| Time (ms) | Server A | Server B | Saved keys | Charges |
| ---: | --- | --- | --- | ---: |
| 0 | looks up K: unknown | | none | 0 |
| 12 | charges ₹4,990 | | none | 1 |
| 20 | | looks up K: unknown | none | 1 |
| 32 | | charges ₹4,990 | none | **2** |
| 40 | saves K | | K | 2 |
| 60 | | saves K | K | 2 |

Each server followed the rule. The rule has a gap between looking and saving, and the charge happens inside it. Under light load the gap is almost never hit, and so the tests passed.

![Server A asks whether key K is known at 0 milliseconds and hears no. It charges at 12. Server B asks at 20, also hears no, and charges at 32. A saves the key at 40 and B at 60.](../figures/08-03-gap.svg "B asks after A has charged and before A has saved. That interval is the gap.")

Saving the key before the charge makes the gap smaller. It is not enough if looking and saving remain two steps, because B can still look between them.

What you need is one **atomic** step (one that happens as a single piece, with no other request in the middle) that asks and claims at once: "create this record, and tell me whether I was the one who created it". Exactly one server hears yes. That is an **atomic claim**. Databases offer it, for instance as an insert into a table that permits each key only once.

![Server A sends create K if absent and hears created, so A may do the work. Server B sends the same and hears already there, so B must not.](../figures/08-03-claim.svg "Asking and claiming are now one step. However close the two requests are, exactly one server hears “created”.")

A second kind of atomic step changes a record that already exists: *replace it only if it still says what I read*. Two clerks both read "locker 5: free". The first clerk's change to "Asha" succeeds. The second clerk's change is refused, because the record no longer says "free". That clerk has to read again.

**Where the model breaks.** The store has to be shared by all servers, and it must give all of them the same answer. A map inside one server protects only that server. A shared cache can protect several servers, but if it throws away a live key to free memory, a later retry looks new.

Why did tests pass? A test usually sends one request, waits, then sends the next. The second look-up happens long after the first save, so the gap is never tried. Bugs that need two things at the same moment need a test that sends two things at the same moment.

## 5. Trade-offs and misconceptions

The claim costs one more write before the real work, and checkout now depends on the store that holds the keys. If that store is unavailable, you can refuse the order or risk a double charge. For payments, refusing is usually the cheaper mistake.

- **The key does not identify the buyer or prove anything.** It names one intended action across all of its attempts. Permission is checked separately.
- **A key made from the content is a trap.** If the key is a fingerprint of cart and amount, a buyer who orders the same thing next week is told that it already happened.
- **A lock around the check is only as wide as the lock.** One that lives in a single process does nothing for the second server.
- **B still needs an answer.** B may not do the work, but its caller is waiting. What B should say depends on what the record contains. That is the next Lesson.
- **`GET` needs no key.** Repeating a read changes nothing.

## 6. Knowledge Check

1. A buyer changes the delivery address after the first purchase got no reply. Before sending another purchase, what must the app find out about the first? Explain the risk of sending changed data with the old key, and of making a new key at once.
2. Server A creates the record and then loses power before charging. What does B hear when it tries to claim, and what is wrong with the result?
3. A test sends the same request twice, one after the other, and sees one charge. Why does this not prove that the incident is fixed? Describe a test that would.

## 7. Micro-exercise

Write down the life of one key in the mobile app: when it is created, where it is stored, when it is sent again and when it is thrown away. Go through a lost answer, a closed app and a buyer who changes the cart. Mark the step at which a mistake would cause a double charge.

## 8. Feedback and correction

Send your steps and answers with `READY`. The instructor will close your app at the worst moment and ask which key the next tap sends. Correct the steps if the key exists only in the memory of the running app.
