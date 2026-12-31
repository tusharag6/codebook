---
sidebar_label: "02 · Shared failures"
mdx:
  format: md
---

# Lesson 02 — Can a second server buy another nine?

> **Chapter 20** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

Two PulseShop receipt servers each report 99.9% availability. A proposal promises 99.9999% once both serve traffic. On Friday one faulty release takes down both copies at exactly the same time. You have to explain how the same two uptime figures could support very different buyer experiences.

A **release** puts a new version of the program onto the servers. The large number of nines in the proposal assumes that the two servers never fail for the same reason, and a shared release is exactly such a reason.

## 2. Why state the time unit first?

**Availability** here means the fraction of time a representative request could succeed. Every instant counts equally. The service is either usable or unusable.

A **representative request** is an ordinary one, of the kind that real users send. A service that answers a tiny health check while every checkout fails is not available in this sense.

So 99.9% availability means that if you pick a random moment, the chance of finding the service usable is 999 in 1,000. The **allowed bad fraction** is the rest, `1 − 0.999 = 0.001`.

**Theoretical estimate.** Thirty days contain 30 × 24 × 60 = 43,200 minutes.

| Target | Allowed bad fraction | Downtime in 30 days |
| --- | ---: | ---: |
| Three nines (99.9%) | 0.001 | 43,200 × 0.001 = 43.2 min |
| Four nines (99.99%) | 0.0001 | 43,200 × 0.0001 = 4.32 min |

One more nine cuts the allowance tenfold. Use the actual length of your window.

**In everyday terms.** 43.2 minutes a month is one long coffee break. 4.32 minutes is about the time a person needs to notice an alert, open a laptop and read it. A target with four nines therefore usually needs repair that happens without a person.

This clock model treats a quiet overnight minute and the busiest sale minute equally. A request-based objective gives them weight according to the eligible traffic. You cannot turn one into the other without assumptions about demand and how much traffic each failure affects.

For example, ten minutes of outage at 4 a.m. and ten minutes at the start of a sale cost the same in the clock model. Counted by requests, the second one may be hundreds of times worse.

## 3. Ask which components must work together

Pick one instant uniformly at random from the interval. Write A and B for the chances that the two components work at that instant. Use fractions between zero and one.

A **component** is one part that can work or fail on its own, such as a server or a database. Think of two doors in a row that must both open (series) and two doors side by side into one room, where either will do (parallel).

![In series the buyer needs the app and the store, one after the other. In parallel the buyer needs copy A or copy B.](../figures/20-02-series-parallel.svg "Follow a path from left to right. In series one broken box closes it. In parallel both boxes must break.")

In **series**, success requires both components. The exact chance is the chance the first works multiplied by the chance the second works given that the first works. **Independence** means learning the first outcome gives you no new information about the second. Only under that assumption can you replace the second chance with its ordinary value and use A × B.

Picture 1,000,000 instants. The app works in 999,000 of them. If the store's failures have nothing to do with the app's, the store also works in 999 of every 1,000 of *those* instants, which is 998,001. That is what multiplying does.

In **parallel**, either component suffices. Count the case where both fail, then take what remains. For independent failures the success fraction is 1 − (1 − A) × (1 − B). You also assume the caller can reach a working copy in time, that one copy can handle the load and that both can give the correct answer. The diagram leaves the routing mechanism outside the calculation.

In the same picture, A is broken in 1,000 of the 1,000,000 instants. B is broken in one thousandth of those, which is 1 instant. Only that instant loses the buyer, leaving 999,999.

With A = B = 0.999 the independent series estimate is 0.998001, or 99.8001%. The independent parallel estimate is 0.999999, or 99.9999%. Keep the digits until you have compared against the target.

Notice the direction, for independent failures and parts that are neither perfect nor always down. Every extra part in series lowers the result below the weakest part. Every extra spare in parallel raises it above the best part, if routing and capacity allow. A long chain of very good parts can therefore be worse than you expect: ten parts at 99.9% in series give about 99.0%, if their failures are independent.

## 4. Keep both server percentages fixed

Use a synthetic interval of 1,000,000 seconds. Each component is unavailable for 1,000 seconds. **Overlap** means seconds in which both are down. Compare three schedules under perfect routing.

| Overlap | Seconds lost when both are required | Seconds lost when either suffices |
| ---: | ---: | ---: |
| 0 s | 2,000 | 0 |
| 1 s | 1,999 | 1 |
| 1,000 s | 1,000 | 1,000 |

In the first row the outages never coincide. In the last row they coincide completely. In series, adding both outage durations counts the shared seconds twice, so remove one copy. In parallel only the shared seconds hurt. The middle row matches the independent estimate for this interval. One matching historical total cannot establish future independence.

**Check row two by hand.** Each part is down for 1,000 s, and 1 s is shared. In series the buyer loses `1,000 + 1,000 − 1 = 1,999` s. In parallel the buyer loses only the shared 1 s.

![Two components with one outage each. When the outages do not overlap, a pair in series loses 2,000 seconds and a pair in parallel loses none. When they overlap completely, both arrangements lose 1,000 seconds.](../figures/20-02-overlap.svg "Orange is an outage of 1,000 s, not to scale. The two servers have the same percentage in both pictures. Only the timing differs.")

**Correlated failures** occur when failures coincide more or less often than independence predicts. For example, a shared power cut can take both copies offline for the very same 1,000 seconds. Positive overlap beyond the independent estimate hurts the parallel pair. It can actually reduce the total lost time for a series pair with the same individual figures. Always say which arrangement you mean.

Two umbrellas in the same bag are a spare against a tear in one, and no spare at all against leaving the bag on the train.

## 5. Trade-offs and misconceptions

- **Two copies still share things.** The power supply, the database, DNS and the configuration can be common to both. So can a broken release that goes out everywhere, even to separate buildings.
- **Do not count one risk twice.** If the figure for each copy already includes failures of the shared database, multiplying by the database’s own figure counts it again.
- **Coarse monitoring invents overlap.** If a monitor reports only “bad minutes”, two failures in the same minute may have been in different seconds. If you do not know the overlap, give a range.
- **Correct answers count too.** A copy that replies quickly with old or wrong data is "up" for a health check and useless to the buyer. The arithmetic above only holds for a working copy in the sense of your own definition.
- **A spare has to be ready in time.** If it needs 20 seconds to start, it does not help a buyer who waits two. If the survivor gets twice the load it was tested with, it may fail as well. Test the switch under load before you promise the calculated number.

## 6. Knowledge Check

1. How many seconds does four-nines availability allow over exactly seven days? Show the units.
2. In the last row, why does changing the arrangement leave the same downtime?
3. Two independent servers can each handle 60 reads/s. What assumption fails if 90 reads/s continue after one server fails?

## 7. Micro-exercise

Draw two 100-second timelines. A is down for 8 seconds and B for 5 seconds. Arrange exactly 3 seconds of overlap. Mark which seconds a buyer loses under each arrangement and identify one shared cause consistent with your drawing.

## 8. Feedback and correction

Send both timelines and your answers with READY. The instructor will check the overlap against both individual totals and ask which assumptions about timing, routing and capacity made your counts possible.
