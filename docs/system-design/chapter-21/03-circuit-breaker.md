---
sidebar_label: "03 · Circuit breaker"
mdx:
  format: md
---

# Lesson 03 — How much evidence earns another call?

> **Chapter 21** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

A delivery quote service has stopped responding. Each PulseShop buyer gets only one attempt, yet every new buyer still waits the full timeout. A minute later the provider fixes the problem. You need a way to stop sending work during the outage and to discover when useful replies return.

A **dependency** is another service that yours needs in order to answer. Each waiting call keeps a connection and some memory busy until the timeout, so many buyers waiting at once is a cost to PulseShop as well as to them.

## 2. Why remember failures across buyers?

A retry limit belongs to one operation. The next buyer arrives with a fresh limit. A **circuit breaker** is a decision shared across calls to a dependency. The rate limiter of Chapter 07 watched the caller. A breaker watches the service being called. It remembers selected failures and can refuse new calls locally while the dependency appears unhealthy. A **local refusal**, an answer given at once without calling the carrier, can free the caller quickly. It also denies a buyer the chance to obtain a quote if the service has already recovered.

A **quote** here is the delivery price and date that the carrier gives for a parcel. A **carrier** is the company that delivers it.

A person does the same with a phone number that has not answered five times in a row: stop calling for a while, then try once to see whether someone picks up.

Choose the scope first. One carrier may have a broken route for overseas parcels while domestic quotes work. Sharing a breaker across both can disable a healthy route. Tracking every buyer separately may produce too little evidence to detect a common problem. Ask which requests genuinely share the same risk.

**Scope** means which calls share one breaker's memory. A sensible starting point is one breaker for each provider and each kind of operation, then narrower only where failures really differ.

## 3. Three states and two kinds of decision

The state names come from an electrical switch. A closed circuit conducts. An open circuit interrupts the path.

| State | Decision on incoming work | Evidence that can change the decision |
| --- | --- | --- |
| **Closed** | Ordinary calls pass. | Enough relevant failures suggest stopping. |
| **Open** | Calls are refused locally during a waiting period. | Time passing permits a trial. |
| **Half-Open** | Only limited trial calls pass. | Trial results decide whether to resume or pause again. |

The words can feel backwards at first. **Closed** is the healthy state, because current flows through a closed circuit. **Open** means that calls are cut off.

**Following one round.** The breaker is closed and calls pass. Failures add up, so it opens and new calls are refused at once. After a while it lets a very small number through. If they work, it closes. In this Lesson's example, one failed trial opens it again.

A **probe** is a trial used to learn whether normal calls can resume. It might be a real quote request. A successful connection to a port is weaker evidence than a successful quote. A **cooldown** is the time the breaker waits before permitting trials. Its expiry says nothing about the current health of the provider.

![A closed breaker opens after enough failures. An open breaker becomes half-open after a pause. A half-open breaker closes when the trials succeed and opens again when a trial fails.](../figures/21-03-states.svg "Only the half-open state asks the service a question. The other two act on an answer they already have.")

Separate **admission**, the decision to let a call start, from **completion**, the later observation of its result. In between, the request is in flight. A caller refused locally produces no new evidence about the remote service. A call admitted earlier might finish after the breaker has already changed states.

**In flight** means sent and not yet answered. Because results arrive later and in any order, a breaker has to remember which round each call belonged to.

Decide which results count. A valid refusal to deliver to an unsupported address can demonstrate a working service. A deadline exceeded while waiting for a supported quote might count against it. The distinction depends on the operation and on whether the caller allowed a reasonable time.

A useful question is whether the failure says something about the carrier's health. "We do not deliver to that address" shows that the carrier is working well. "No reply after a fair wait" does not.

## 4. Follow overlapping recovery calls

**Theoretical estimate with synthetic times.** One process observes one carrier. For this illustration, two consecutive failed completions trigger a 50 ms pause. A trial requires two successful probes to resume, with at most two admitted for the whole trial. Any failed probe ends that trial. These are policy choices.

```text
 0 ms    ordinary calls A, B and C start
10 ms    B fails
12 ms    A fails, pause starts
20 ms    D asks for a quote
25 ms    C succeeds
62 ms    E, F and G ask in that order
68 ms    F fails
71 ms    E succeeds
```

The pause starts at 12 ms because A is the second failure in a row, so it ends at `12 + 50 = 62` ms.

D receives a local refusal. C started under an earlier decision. This example returns C’s success to its own buyer but excludes it from the recovery evidence. E and F start at the exact end of the pause. G cannot join that trial. F’s failure starts another pause lasting until 118 ms. E can still give its own buyer a valid quote. Its late success says nothing conclusive about the new pause.

**Why C's success is ignored.** C started at 0 ms, when the breaker was still closed. It tells you that the carrier worked for a call made before the trouble was noticed. The trials exist to answer a newer question: does it work now?

![The breaker is closed until 12 milliseconds, open until 62, half-open until 68 and open again until 118. Call C ends at 25, while the breaker is already open. The trials E and F run from 62.](../figures/21-03-trace.svg "Theoretical estimate. C’s success arrives inside an orange stretch. It is good news for one buyer and no news for the breaker.")

Notice that E and F both started before either had a result. A policy that measures completed trials alone cannot bound the number already waiting for replies. A policy that ignores a missing reply forever can leave recovery stuck. Give real probes their own timeout.

## 5. Trade-offs and misconceptions

- **The pause has no perfect length.** A short one sends many trials into a long outage. A long one turns buyers away after the provider has recovered. On a quiet night the first trial comes later still, because nobody asks.
- **“Consecutive failures” is simple and can be fooled.** One success among many failures starts the count again. A failure share over the last minutes notices that, but it needs enough calls to mean something. Try both on realistic traffic.
- **A limit per process multiplies.** Two trials in each of twenty processes can be forty trials at once. Shared state would reduce that. It would also be one more thing that can fail.
- **Decide what the buyer sees.** A refusal by the breaker is not "delivery unavailable to your address". Say that the price cannot be fetched just now, and let the rest of the page work.
- **A breaker does not free what is already in use.** Calls that have started keep their places until they end. The next Lesson limits that.

## 6. Knowledge Check

1. Suppose C instead fails at 60 ms. What would go wrong if that failure started a fresh pause?
2. If three processes each observe the trace, how many calls can reach the carrier at 62 ms?
3. A graph shows no provider errors for five minutes after a trip. Give two explanations and a count that would separate them.

## 7. Micro-exercise

Replay the trace with F succeeding at 68 ms and E failing at 71 ms. Add a request at 69 ms. Mark which buyers obtain a quote and the earliest time another trial may begin under the stated policy.

## 8. Feedback and correction

Submit the trace and answers with READY. The instructor will check which calls were admitted, which results belong to a trial and whether a late success can change an unrelated recovery decision.
