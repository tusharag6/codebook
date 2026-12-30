---
mdx:
  format: md
---

# Lesson 04 — Why did a recommendation failure stop checkout?

> **Chapter 21** · **Phase 1** · **Estimated time**: 20 min

## 1. PulseShop incident

A PulseShop recommendation provider becomes slow. The cart still contains the correct items and the order database responds normally. Buyers cannot submit orders. The application team discovers that every available place for outbound work is occupied by a request for suggested products. A teammate proposes querying the main database whenever recommendations time out.

## 2. Why trace a resource that looks unrelated?

A **cascading failure** occurs when trouble in one part of a system causes failures elsewhere. In Chapter 19 one slow supplier service filled all 50 places and stopped checkout. This Lesson shows how to protect those places. Again, a slower reply lengthens the time a caller holds a scarce resource. More callers then wait. Some give up and repeat their requests, adding work to an already busy system. That loop can continue even after the initial slowdown ends.

Look for the first resource that two paths share. It might be a pool of connections, a limited number of workers or memory needed to retain unfinished requests. Spare capacity on the order database cannot help a checkout that never gets far enough to contact it.

## 3. Choose what to omit and what to isolate

A **fallback** is an alternative behaviour when the normal operation cannot produce a useful result. The page might omit a recommendation panel. It might serve an older public list with a visible date. Each option changes what the product promises. A page that guesses whether a payment succeeded can cause a much more serious failure.

Check the fallback’s cost at full load. A cache failure can send every read to a database that normally sees only a few. Include retries.

A **bulkhead** isolates resources so that one class of work cannot consume them all. For example, set separate limits on simultaneous calls for suggestions and checkout. A **concurrency limit** bounds how many calls are unfinished at one instant. A **rate limit** bounds starts over time. A modest start rate can still occupy many places if each call lasts long enough.

At capacity, callers might refuse work, queue it briefly or return a cheaper response. Giving up on a call may leave its resources occupied. The trace tests isolation alone. Then we’ll check the cost of a fallback.

## 4. Account for every occupied place

**Theoretical estimate.** Assume one process has twelve identical places for outbound calls. Each admitted operation holds one place until it finishes. There is no waiting room. At 0 ms twelve suggestion calls arrive together, each lasting 800 ms. At 10 ms four checkout calls arrive, each needing 30 ms. No other work arrives.

| Policy | Suggestions started at 0 ms | Checkouts started at 10 ms | Checkouts finished at 40 ms |
| --- | ---: | ---: | ---: |
| One shared limit of twelve | 12 | 0 | 0 |
| Eight suggestion places and four checkout places | 8 | 4 | 4 |

In the second row four suggestion calls are refused immediately. Assume those pages can omit the panel. At 40 ms four places are available for checkout again. Those places will stay idle even if more suggestions arrive. This is a cost of strict separation.

![Twelve places for outbound calls. With one shared limit all twelve are taken by suggestions and no checkout can start. With separate limits suggestions have eight places and checkout has four.](../figures/21-04-places.svg "Theoretical estimate at 10 ms. Orange is a slow suggestion, blue is a checkout. The wall costs four suggestions and saves four orders.")

Now imagine that a refused suggestion instead triggers five database reads. Four refusals generate twenty extra reads. The table still describes outbound admission, but its checkout durations may no longer be credible if the extra queries compete with orders. Follow the alternative all the way to its last dependency.

## 5. Trade-offs and misconceptions

- **Limit and breaker do different jobs.** A breaker has to see results first. In the first 100 ms of this incident there are none. A limit works at once. A limit alone, however, keeps sending new calls to a service that has been broken for an hour.
- **The wall has an outside.** Separate connection pools still share one processor and one network. And a limit in each of ten processes is ten times that limit at the provider.
- **Fast graphs can hide lost buyers.** A refused call takes almost no time. Show the number of refusals for each kind of work next to the response times.
- **Practise it.** Switch the optional service off under realistic load. Can buyers still order? Does the replacement show anything false, cause extra work or create a new shared weak point?

## 6. Knowledge Check

1. What evidence would distinguish waiting for outbound capacity from a slow order query?
2. If a caller stops waiting at 100 ms while an underlying call runs to 800 ms, when is its resource free under the example rules?
3. With no checkout calls and twelve simultaneous suggestions, how many places sit idle under each policy?

## 7. Micro-exercise

Change the burst to ten suggestions at 0 ms and six checkouts at 10 ms. Compare the same two policies. Give counts for admitted and refused work by class and choose one fallback you would permit for each class, including explicit refusal if needed.

## 8. Feedback and correction

Send your table and answers with READY. The instructor will challenge the proposed alternative under full load and check that the protection has a clear scope.
