---
sidebar_label: "02 · When limits multiply"
mdx:
  format: md
---

# Lesson 02 — What multiplies when parts wait for each other?

> **Chapter 25** · **Phase 1** · **Estimated time**: 35 min

## 1. PulseShop incident

PulseShop checks delivery addresses with an outside service. It slowed down for two minutes and then recovered. PulseShop stayed broken for another twenty. Each team had a sensible rule: the page tries three times, the app tries three times, and the service queues what it cannot do at once. Every rule had passed its own review.

## 2. Why are sensible limits not enough?

A **timeout** is how long a caller waits before it gives up. A **retry** is another try after a failure. A **queue** holds work until someone is free. You tested each of them alone in earlier Chapters.

Each of them is sensible: a timeout stops endless waiting, a retry repairs a passing fault and a queue smooths a burst.

Put one behind the other and their numbers stop being separate. Tries multiply across layers. Waiting adds up along the path. A caller that gives up does not stop the work behind it. So limits must be chosen for the whole path, not part by part.

A restaurant shows it. A waiter who asks again whenever a dish is late gives the kitchen two orders for one meal. The kitchen gets slower, so more dishes are late, so more orders are repeated.

## 3. Three calculations for any chain

A **layer** is one step in the path of a request. In a chain where a page calls an app and the app calls a service, each of the three is a layer.

**1. Worst time of a layer.** Tries × timeout, plus the pauses between tries. Compare it with the patience of the layer in front. A layer that can outlast its caller will do work nobody is waiting for.

**2. Amplification.** The largest number of calls that one click can cause at the last layer. Multiply the tries of every layer on the way. A single try counts as 1.

**3. Age of the work.** Items waiting ÷ items finished per second. This tells you how old an item is when its turn comes. If that age is above the caller's patience, the service is busy with answers that arrive too late.

With invented numbers: a layer with 3 tries of 1.5 s can take 4.5 s. Two such layers, 3 tries each, give `3 × 3 = 9` calls. With 1,000 items waiting and 500 finished a second, an item that joins now waits about 2 s.

The third one needs a name. **Throughput** counts finished work. **Goodput** counts finished work that someone still wanted. An overloaded service can show full throughput and zero goodput. Its own dashboard then looks healthy.

Picture a kitchen that cooks flat out for tables whose guests have already left. The cooks are busy, the plates come out, and nobody is fed.

These are upper bounds and averages. They assume every try uses its full timeout, no layer cancels work behind it, and finishing speed is constant. Real traffic is usually milder than the bound. It reaches the bound at the worst time, because failures make all callers retry together.

## 4. Worked example: the address check

All figures are invented inputs. The results are **theoretical estimates**.

| Layer | Rule |
| --- | --- |
| Page | 2 s timeout per try, 3 tries, no pause |
| App | 1.5 s timeout per call, 3 tries, no pause |
| Address service | Finishes 500 calls/s and queues the rest |

Follow one click while the service answers nobody in time.

![The page tries at 0, 2 and 4 seconds and gives up at 6. Each try starts an app run of three calls of 1.5 seconds. The runs end at 4.5, 6.5 and 8.5 seconds, after the page has left the try that started them.](../figures/25-02-outlive.svg "Theoretical estimate. Orange calls end after their page try is over. One click has produced nine calls.")

- Worst time in the app is 3 × 1.5 = 4.5 s. The page waits 2 s. The app's second call has only 0.5 s left to help the try that caused it. The third call can never help it.
- Amplification is 3 × 3 = 9 calls for one click.
- Between second 4 and 4.5, three app runs work for one person.

For the first try alone, the app calls the service at 0, 1.5 and 3.0 s. The page stops listening at 2 s, so most of that work serves nobody.

Now the crowd. At 200 clicks per second a healthy service sees 200 calls/s, well below 500. While it is slow, one click can cause up to 9 calls, so demand approaches 1,800 calls/s. The queue grows by up to 1,300 every second.

The 1,300 is what arrives minus what is finished: `1,800 − 500 = 1,300`, the same subtraction you used for a backlog in Chapter 17.

After three seconds at that rate, 3,900 calls wait. At 500 per second the newest one is 7.8 s old when it is served. Its app call gave up after 1.5 s. The service works flat out and every answer goes to someone who has left. Those callers retry, which keeps the queue full. The first cause has gone, and the overload feeds itself. That is why twenty minutes followed two.

The two calculations are `1,300 × 3 = 3,900` calls and `3,900 ÷ 500 = 7.8` seconds.

A failure that continues after its trigger has gone is called **metastable**. Restarting one part rarely helps. The load has to fall below what the slowest part can finish, and stay there until the old work has cleared.

**What a budget looks like.** Start from the person. Decide how long they should wait, then hand each layer a share and a maximum number of tries. Write the total amplification beside it. A chain is ready when no layer can outlast the one in front of it, and when the worst demand still fits the last layer or is refused early.

The time budget is like a household budget: the shares must not add up to more than the total. Tries are different, because they multiply across layers.

## 5. Trade-offs and misconceptions

- **"More tries mean more success."** That holds while failures are rare and unrelated. When the cause is overload, each try adds to it.
- **"Longer timeouts are kinder."** They hold a connection and memory for longer. The caller in front may already have left.
- **"The queue absorbs it."** A queue absorbs a burst. It cannot absorb a rate that stays above the finishing speed. It only turns errors into old work.
- **"Refusing people is a failure."** A fast "try later" costs little and keeps the promises already made. The price is real, so decide who gets refused.
- **"Our slowest part sets our capacity."** It sets normal capacity. In a bad minute the capacity is lower, because part of the work is wasted.

One more warning. Removing all retries is also a choice with a cost. A single lost packet would then lose a sale. The question is which layer retries, and how that layer knows it is allowed.

## 6. Knowledge Check

1. The page keeps its three tries. The app changes to one try with a 1.8 s timeout. Recalculate the worst app time, the amplification and the largest demand at 200 clicks per second. Is the service safe, and what risk remains?
2. The service's own dashboard shows 500 finished calls per second and no errors during the outage. Which two measurements would show that customers get nothing?
3. The service becomes fast again while 6,000 calls wait. Under which condition does the queue empty by itself, and under which does it not?

## 7. Micro-exercise

Take the payment figures from the packet in DESIGN.md. Calculate how long the last of 4,000 payments waits when the gateway is normal, and again when it is slow. Compare both results with every other time limit in the packet. Mark each limit that would be broken.

## 8. Feedback and correction

Submit the three calculations with units and your answers with `READY`. The instructor will check that patience is compared between neighbouring layers and that you name your assumptions. Correct any limit that was chosen for one part alone. Then write the proposal in Milestone 1 before you open Lesson 03.
