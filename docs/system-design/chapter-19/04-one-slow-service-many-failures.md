---
sidebar_label: "04 · One slow service many failures"
mdx:
  format: md
---

# Lesson 04 — How one slow service stopped checkout

> **Chapter 19** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

The split went ahead. Checkout now calls orders, orders calls stock, and stock calls suppliers. On Friday the supplier service becomes slow. Within three minutes checkout is down, although suppliers matter for only one order in fifty. The orders service has every one of its open calls in use, and its processor is almost idle.

An **open call** is a request that has been sent and not yet answered. A program allows only so many at once. Waiting for an answer needs almost no processor time, which is why the processor looks idle.

## 2. Why did splitting make it worse?

Inside one process, a call to another module almost always gets an answer. Over a network, each call can fail by itself. If every call must succeed, the failures add up.

Two effects make it worse than adding up. Waiting callers hold their own memory and connections, so slowness travels **up** the chain. Retries multiply, so load grows on the way **down**. When a small fault grows as it passes through a system, that is **failure amplification**.

## 3. How a small fault grows

**Every link must hold.** **Theoretical estimate.** Suppose each of the four services answers 99.9% of requests successfully, and suppose their failures are independent. A request that needs all four succeeds 0.999 × 0.999 × 0.999 × 0.999 = 99.6% of the time. That is four failed requests in a thousand instead of one. The independence is an assumption. A bad network or a shared database hits all of them at once, and then this multiplication tells you nothing.

**Slowness fills the callers.** The orders service can have 50 calls to stock open at the same time. Think of them as 50 places. Normally a call takes 20 ms, so 50 places can carry 50 ÷ 0.02 = 2,500 calls/s. Now stock needs 5 s. The same 50 places carry 10 calls/s.

Think of a car park with 50 spaces. How many cars it serves in an hour depends on how long each one stays. In the same way, `places in use = calls arriving each second × seconds each call takes`. With 200 calls/s of 0.02 s each, only 4 places are in use.

**Retries multiply.** Each caller makes up to three attempts in total, meaning the first try and two retries. Follow one click when the last service fails every time:

```text
checkout  --3 attempts-->  orders  --3 each-->  stock  --3 each-->  suppliers
   1 click                   3                    9                    27
```

You met this multiplication in Chapter 08, inside one checkout. Now each layer belongs to another team, so nobody sees the whole product. One click becomes 27 calls to the service that is already in trouble. Every layer behaved sensibly on its own. If only one layer retried, it would be 3.

This needs failures that come back quickly, or callers that stop waiting and try again. In the Friday trace below nobody gives up, so the calls fill the places instead.

## 4. Friday, second by second

**Theoretical trace**, with synthetic numbers. Orders receives 200 requests/s. Each needs one call to stock, which normally takes 20 ms in total. Only 2% of them really depend on a supplier, but stock asks suppliers every time. No place is stuck at the start.

| Time | Suppliers | Places in use at orders | What the buyer sees |
| --- | --- | --- | --- |
| before 0 s | answers in 10 ms | about 4 | normal |
| 0 s | starts to need 5 s | about 4 | normal |
| 0.25 s | slow | 50, all taken | new requests have no place |
| 1 s | slow | 50 | new requests wait or fail, because no slow call has finished yet |
| 10 s | slow | 50 | only about 10 of 200 requests/s get through, and buyers press the button again |

It took a quarter of a second to fill the places: 50 ÷ 200 = 0.25 s. Memory and processor of orders look idle the whole time. The graph that shows the problem is the number of calls in progress.

Once the places are full, one becomes free only when a slow call ends. A new request then has to wait for that, or be refused.

![Fifty places for open calls. Before the fault about 4 are in use. A quarter of a second after suppliers became slow all 50 are taken.](../figures/19-04-places.svg "Each square is one call that orders has open to stock. Processor and memory look idle in both pictures.")

Look at the 98% of requests that needed no supplier information. They failed because they shared the same 50 places with the others.

There are three separate ways to cut this chain. Each one has a cost.

Each attacks a different number. A time limit changes how long a place is held. Separate places change which requests can be harmed. Removing the wait changes whether a place is needed for suppliers at all.

- **A short time limit** on the call to suppliers, for example 200 ms. A place is free again after 0.2 s instead of 5 s. Some calls that would have succeeded are given up.
- **Separate places** for calls that need suppliers, while all other requests skip the supplier call. When those places are full, the others still work. Some places are then empty when you could use them.
- **Do not wait at all.** Stock answers from its own data and learns supplier changes from events. The answer may be a little old.

Chapter 21 builds tools for the first two. The third is a change of design, and it is the only one that also shortens the chain.

## 5. Trade-offs and misconceptions

- **"More services mean fewer outages."** One service failing alone affects less, but only if the others can work without it. That must be designed and tested.
- **"More places solve it."** With 5 s per call and 200 calls/s you would need 1,000 places. They would then press on the slow service with 1,000 open calls.
- **"It is only slow, not down."** For its callers, slow is often worse. A refused call frees its place at once. A slow one keeps it.
- **A stale answer can be better than none.** "In stock, checked 2 minutes ago" may be right for a product page. It is wrong for selling the last item.
- **"Use events everywhere, then nothing waits."** The buyer still needs a true answer. Events move the delay to where it can be tolerated, and they bring repeats, order and lag with them.
- **Test it.** Switch one service off in a test environment and write down what still works. A diagram shows only what you hope for.

## 6. Knowledge Check

1. Checkout has five attempts in total, orders two and stock two. How many calls can one click cause at suppliers? Which layer would you allow to retry, and why that one?
2. Stock now answers in 400 ms instead of 20 ms, and orders still receives 200 requests/s with 50 places. Does orders keep up? Show the calculation, and give the longest answer time at which it would.
3. Give each call from orders to stock a time limit of 200 ms in the Friday trace. How many calls/s can the 50 places now carry in the worst case, and is that enough for all 200 requests/s?

## 7. Micro-exercise

Draw the calls behind PulseShop's "Buy" button as you know them so far. Mark each as "buyer must wait" or "may follow later". Count the longest chain of waiting calls and the worst number of attempts at its end. Then remove one waiting call and say what the buyer sees instead.

## 8. Feedback and correction

Send your drawing, counts and answers with `READY`. The instructor will make one box in your drawing slow and ask what fills up first, check that you count attempts and not retries, and ask which failures are not independent. Rework any chain in which an optional part can stop the buyer.
