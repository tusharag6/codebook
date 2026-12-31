---
sidebar_label: "03 · The reply that never came"
mdx:
  format: md
---

# Lesson 03 — One return or two?

> **Chapter 29** · **Phase 1** · **Estimated time**: 40 min

## 1. PulseShop incident

A shopper confirms a return. The return service takes 8 seconds and the assistant gives up after 5. It tries again. On Thursday two couriers arrive for one kettle.

## 2. Why can you not know?

A timeout (Chapter 21) says that no reply came. It does not say that nothing happened. The request may have been lost on the way, may still be running, or may have succeeded with the reply lost. An agent makes this worse: a model that sees "error" often simply calls again, with slightly different arguments.

Think of posting a form and hearing nothing back. Posting a second copy is only safe if the office can tell it is the **same** application.

## 3. One key for one intention

Chapter 08 gave the repair. An **idempotency key** is a name for one intention, sent with every attempt. The service does the work once per key and returns the first result for every repeat.

The key must be created by **your code**, when the shopper's action is set up, and saved **before** the call. A key that the model invents on each attempt is a new intention every time.

```text
confirm c7  ->  create(key c7)  ->  service makes return r1  ->  reply lost
assistant:      "I could not confirm it yet."
retry:          create(key c7)  ->  service finds c7         ->  returns r1
```

![A sequence: the first create reaches the service and makes a return, the reply is lost, the second create with the same key gets the same return number back.](../figures/29-03-lost-reply.svg "The same key turns a second attempt into a question about the first.")

A safe design has four parts.

| Part | What it means | Without it |
| --- | --- | --- |
| Atomic claim | "record this key if absent" in one step (Chapter 08) | two servers both act |
| Fingerprint | store the order number and amount with the key, and refuse a repeat that differs | key reused for another order gets the old answer |
| In-progress state, saved first | the record says "calling" before the call starts | after a crash nobody knows a call was made |
| Expiry | how long keys are kept | a late retry counts as new work |

Stripe, for example, compares the new parameters with the first ones, and removes keys after at least 24 hours in its first API version.

### Two clicks at once

JavaScript runs one piece of code at a time, but at every `await` it pauses and lets other code run (Chapter 24).

```text
click 1: not running? yes  ->  await service.create ...  (paused)
click 2: not running? ?
```

If click 1 only notes "running" **after** the `await`, click 2 sees nothing and calls again. The note must be written **before** the first `await`; click 2 then waits for the same result. That works inside one process. With two servers you need the atomic claim in a shared database.

## 4. Say unknown

There are three outcomes, not two.

| Outcome | What to tell the shopper |
| --- | --- |
| **created** | "Your return number is r1." |
| **denied** | "This order cannot be returned, because …" |
| **unknown** | "We could not confirm it yet. Do not send a second request. We are checking." |

"Failed, please try again" invites a second intention, perhaps by phone.

While an outcome is unknown, block other attempts on the same order. Otherwise a second confirmation gets a second key, and the service cannot know that both mean one kettle.

A confirmation is permission for one action shown on one screen. Bind it to the shopper and give it a lifetime. A button clicked two days later acts on a world that may have changed.

After a restart, memory is empty. A real system stores confirmations and keys in the database, and a background job asks the service about old unknown ones. If nobody can find out, a person gets the case.

**Assumptions and limits.** All this needs a service that honours the key, for longer than you keep retrying.

### Where can it be lost

Walk one call and break it at each place.

```text
you --(a)--> service --(b) does the work --(c)--> you
```

| Lost at | Did the return happen? | What you see |
| --- | --- | --- |
| (a) request never arrives | no | timeout |
| (b) service stops midway | unknown, depends on the service | timeout or error |
| (c) reply is lost | yes | timeout |

Three different truths look almost the same from where you stand. No amount of care on your side can tell them apart without asking the service. That is why **unknown** is a state of its own, and not a kind of failure.

### The life of one attempt

```text
ready      confirmation shown, key created and saved
calling    saved BEFORE the call leaves
created    the service answered with a return number
denied     the service answered that it is not allowed
unknown    no usable answer
```

`created` and `denied` are final: later clicks simply read them out again. `unknown` is not final. It can move to `created` or `denied` once somebody asks again with the same key, or looks the order up. If your program restarts and finds a record still in `calling`, it must treat it as `unknown`, because the call may have left.

### How long to keep asking

Space the repeated checks further apart each time, as in Chapter 21: after 2 seconds, then 4, 8, 16 and so on. Stop well before the service forgets the key, and hand the case to a person with the key, the order number and the times of the attempts. Also tell the shopper when they will hear back. "We are checking and will email you by tomorrow" discourages second attempts.

### A worked timeline

```text
10:00:00  shopper clicks Confirm            state: ready  -> calling (saved)
10:00:05  no reply, timeout                 state: unknown
10:00:07  check with the same key: no reply state: unknown
10:00:11  check with the same key: "r1"     state: created
```

At 10:00:02 an impatient second click found the state `calling` and started nothing. At 10:00:08 it would have found `unknown` and been told to wait. The service did the work once, during the very first call, and your side only learned of it eleven seconds later.

## 5. Trade-offs and misconceptions

- **"Retry only on errors."** A timeout is not an error report. It is silence.
- **"Longer timeouts fix it."** They make it rarer and the wait longer.
- **"The model can track what it did."** Its memory is a text history that can be cut or wrong. State belongs in your store.
- **"Exactly once is available."** You get at least one attempt plus a service that ignores repeats.

## 6. Knowledge Check

1. A call times out after the key `k9` was sent. Which key does the retry use, and what can the reply be?
2. A second browser tab makes a new confirmation for the same order while the first is unknown. What must happen, and why?
3. The service keeps keys for 24 hours and your job retries an unknown return after 30 hours. What can go wrong?
4. An agent receives "timeout" from a `sendCoupon` tool and calls it again. Which part of the design stops a second coupon?

## 7. Micro-exercise

Draw the states of one confirmed return as a small diagram, from proposed to its end states. Add a state for a shopper who cancels, and mark from which states cancelling is no longer safe to promise.

## 8. Feedback and correction

Send your answers and diagram with `READY`. The instructor will restart the server between two arrows and ask what your diagram needs to survive it.
