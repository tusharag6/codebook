---
sidebar_label: "04 · Spare capacity"
mdx:
  format: md
---

# Lesson 04 — Who takes over, and is there room?

> **Chapter 05** · **Phase 1** · **Estimated time**: 35 min

## 1. The failover worked, then everything slowed down

One of PulseShop's two catalog servers lost power. The proxy noticed and stopped using it within seconds. That was the plan. Ten minutes later the remaining server was taking eight seconds to answer, and shoppers were reloading the page. Nothing else had broken. A week later the proxy itself went down, and both healthy servers sat idle.

## 2. Why removing a bad peer is only half the job

Lesson 03 covered the decision to stop sending work to a failed peer. The work does not disappear. It moves to whatever is left. Two questions decide whether customers notice. Is there enough room on the survivors? And is there anything whose loss has no survivor at all?

## 3. Two ways to keep a spare

A **replica** here is another instance running the same application.

Think of a shop with two cashiers. You can have both serving, or one serving while the other waits in the back. Either way, ask: if one goes home, can the other cope with the whole queue?

With **active-active**, all replicas serve traffic in normal times. With **active-passive**, one waits, ready to take over.

| | Active-passive | Active-active |
| --- | --- | --- |
| Normal use of capacity | The standby sits mostly idle | All peers do useful work |
| After losing one | A takeover delay, then similar capacity | Less capacity immediately |
| Typical trap | The standby was never tested | The peers ran too full to absorb the loss |

### The proxy needs a spare too

One proxy in front of two replicas is a **single point of failure**, a part whose loss stops everything. A common answer is an active-passive pair of proxies. They share a **virtual IP**, an address that can move between machines, so clients keep using the same destination. The active proxy regularly sends an “I am alive” message called a **heartbeat**. When the passive proxy stops hearing it, it takes over the address.

![Before the failure the client reaches the virtual IP, which points to Proxy 1, and Proxy 1 forwards to replicas A and B. Proxy 2 only listens for the heartbeat. After Proxy 1 fails, the same virtual IP points to Proxy 2, which forwards to the same replicas.](../figures/05-04-virtual-ip.svg "The client keeps using the same address. Only the machine behind it changes.")

The takeover, in order:

1. Proxy 1 sends a heartbeat at a steady interval. Proxy 2 listens.
2. Proxy 1 loses power. The heartbeats stop.
3. Proxy 2 waits for a few missed ones, so that a single lost message does not cause a switch.
4. Proxy 2 takes the virtual IP.
5. New connections reach Proxy 2. Connections that were open on Proxy 1 are lost and must be made again.

Waiting longer at step 3 means fewer false alarms and a longer outage when the failure is real.

This is a generic design. Products differ in who sends messages and how takeover is decided. Moving a DNS answer to the second proxy also works, but cached answers from Chapter 02 delay it.

Silence has two explanations. Proxy 1 may be dead, or only the heartbeat path may be broken. In the second case both proxies can act as the active one, which is called **split brain**. For proxies that keep no data, this mainly disrupts connections. For two databases that both accept writes, it can create conflicting data. A later Module returns to that.

## 4. Work out whether the survivor has room

### Two different speeds

A server has two separate limits, and people often mix them up.

- The rate at which it still answers **fast enough**.
- The rate at which it can finish requests **at all**.

Below the first, all is well. Between the two, answers are slow. Above the second, unfinished work piles up. A **queue** (a waiting line) keeps growing if the overload continues and nothing caps the line, refuses work or gives up.

**Theoretical estimate.** Two replicas share 90 requests per second. Each meets its **latency target**, the response time you promised, at up to 60 per second.

In normal times each handles 45, comfortably inside the target. After one fails, the survivor is offered 90. That is 30 per second above the rate at which it meets its target. So far, this tells you only that responses will be slower than promised. It does not tell you that a queue will grow.

![Bar chart. Before the failure each replica handles 45 requests per second, below the target rate of 60. After the failure the survivor is offered 90, well above it.](../figures/05-04-survivor.svg "The dashed line is the most one replica can serve while keeping its promised response time.")

To say more, you need the most it can finish at any speed. Assume a steady 90 arrivals a second, a survivor that is already fully busy and completes exactly 60 a second, an empty waiting line at the start, and nobody refused or giving up.

```text
offered                90 per second
completed at most      60 per second
added to the queue     30 per second
after 60 seconds       1,800 requests waiting
```

Under that assumption the queue keeps growing until something intervenes. If it could sustain 100 per second instead, it would have room to catch up: bursts could still form a queue, but it would not grow without end. The two numbers, the target rate and the maximum rate, must be measured separately.

Retries raise the offered load further. If shoppers reload after a slow page, 90 per second can become far more, just when capacity is lowest.

## 5. Trade-offs and common failures

- **Running at 80% looks efficient.** With two equal replicas, losing one doubles the load on the other. Each must normally stay at or below half of what one can handle. With more replicas, each needs less spare room, because the lost share is divided among more survivors.
- **Copies can fail together.** Two replicas on one machine share its power supply. Two replicas with the same bad release share the bug. Counting replicas overstates your safety unless their failures are independent.
- **A standby is a guess until it has carried traffic.** It may have an old configuration, an expired certificate or an empty cache. Rehearse the switch.
- **Adding a component adds a way to fail.** A heartbeat link and a takeover rule need their own monitoring. For a small internal tool, one proxy and a documented manual restart may be the better choice.

## 6. Knowledge Check

1. In the example with a hard maximum of 60 per second, how many requests are waiting after five seconds if none is rejected? Which part of your answer changes if the maximum is 100?
2. Three equal replicas share 120 requests per second, and each meets its target at up to 60. Can the target survive the loss of one? What about the loss of two?
3. The passive proxy stops hearing heartbeats. Name two different causes, and one extra observation that would help it choose the right action.
4. A team runs two replicas on the same machine and calls the service redundant. Name one failure this covers and one it does not.

## 7. Micro-exercise

A clinic's booking site has two equal servers. Each meets its latency target at up to 40 requests per second and finishes at most 50. Normal load is 60 in total. Predict what a patient experiences in the first minute after one server fails. Then propose one change that protects patients who are already booking, and say what it costs.

## 8. Feedback and correction

Submit your numbers and proposal. Before READY, separate three things in your answer: load above the latency target, load above the maximum completion rate, and the limit you chose for the queue. If your proposal adds a component, name what happens when that component fails.
