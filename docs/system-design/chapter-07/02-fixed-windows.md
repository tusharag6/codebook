---
sidebar_label: "02 · Fixed windows"
mdx:
  format: md
---

# Lesson 02 — Counting in fixed windows

> **Chapter 07** · **Phase 1** · **Estimated time**: 35 min

## 1. PulseShop incident

PulseShop now sells its partner API with a promise: 100 requests per minute. The database is sized for that. At 12:01 it slows down anyway. The log shows that one partner sent 200 requests within two seconds, and the limiter allowed every one. The limiter has no bug.

## 2. Why does "100 per minute" need a definition?

Think of a bus pass that allows 10 rides "per day". Does the day restart at midnight, or 24 hours after your first ride? Both are reasonable. They give different answers to the same rider, so the rule has to say which.

"Per minute" sounds clear until you write code for it. Which minute? The one that started on the clock, or the 60 seconds before this request? The simplest answer costs almost no memory. It also has a surprising consequence, which you should be able to explain before you choose it.

## 3. One count per piece of time

A **fixed window** limiter cuts time into equal pieces, such as one minute each. It keeps one count per key for the current piece. A request passes while the count is below the limit. When a new piece starts, counting begins again from zero.

**Illustrative trace.** The limit is 3 per 10 seconds. Windows start at 0, 10 and 20 seconds.

| Time (s) | Window | Allowed before this request | Decision | Wait until |
| ---: | --- | ---: | --- | --- |
| 2 | 0 to 10 | 0 | allowed | |
| 4 | 0 to 10 | 1 | allowed | |
| 5 | 0 to 10 | 2 | allowed | |
| 7 | 0 to 10 | 3 | refused | 10, so 3 seconds |
| 9 | 0 to 10 | 3 | refused | 10, so 1 second |
| 10 | 10 to 20 | 0 | allowed | |

Three details need a decision. A request at exactly 10 seconds belongs to the new window here. Refused requests do not use up allowance in this version. And the windows follow the clock, so they do not start with a caller's first request.

That last choice makes the promise easy to state: "your quota renews on the full minute". It also means that everybody's quota renews at the same moment.

### How to find a request's window

With windows of 10 seconds that start at 0, divide the time by 10 and drop the decimal part (round down).

```text
time 7 s    7 ÷ 10 = 0.7    window 0, which covers 0 up to (not including) 10
time 10 s  10 ÷ 10 = 1.0    window 1, which covers 10 up to 20
time 23 s  23 ÷ 10 = 2.3    window 2, which covers 20 up to 30
```

The wait after a refusal is the start of the next window minus the time now.

## 4. What the boundary lets through

**Illustrative trace.** Now the limit from the incident, 100 per minute.

```text
window 12:00                     | window 12:01
                 12:00:59        | 12:01:00
                 100 allowed     | 100 allowed
count            100 of 100      | 100 of 100
                 <-- 200 requests in about 2 seconds -->
```

Both windows obeyed the rule. The database saw 200 requests in two seconds.

![Two one-minute windows side by side. 100 requests arrive in the last second of the first window and 100 in the first second of the second. Each window counts exactly 100, but the database sees 200 requests in about two seconds.](../figures/07-02-boundary.svg "The limiter looks at each grey box separately. The database feels the two orange boxes together. Orange boxes are drawn wider than they really are.")

**How bad can it get?** Take any stretch of time as long as one window. In this Chapter a stretch includes its start and not its end, just like a window. It touches at most two windows. It can therefore contain up to **twice the limit**, and never more. This follows from the rule itself, so it is arithmetic and not a measurement.

There is a second effect. Suppose 300 callers have used up their allowance and all of them wait for 12:01:00. They return together. The limiter has turned steady pressure into a wave on every full minute. A small random delay in each caller spreads it. So do windows that start at a different moment for each key.

**Where the model breaks.** The trace has one server, one clock and one place for the count. A clock can also be corrected backwards while the server runs. Then a request may seem to belong to a window that has already ended, and the limiter needs a rule for it.

The reason the burst gets through is that the limiter has no memory across the line. At 12:01:00 it throws the old count away and forgets that 100 requests arrived one second earlier.

## 5. Trade-offs and misconceptions

A fixed window stores one small count per active key. It suits quotas, where the total matters more than the shape. It is a weak guard for a database that cannot take a double burst. You can set the limit to half of what the database survives. Then callers who spread their requests evenly get only half of what was possible.

The length of the window matters as much as the ratio.

| Rule | Average | One caller may send at once |
| --- | --- | ---: |
| 1 per second | 60 per minute | 1 |
| 60 per minute | 60 per minute | 60 |
| 3,600 per hour | 60 per minute | 3,600 |

All three sell the same average. A person who opens a page that needs four requests fails under the first. A database may not survive the third.

- **"The limit is the most you will see" is wrong.** It is the most per window. Size what stands behind it for twice that.
- **A shorter window does not remove the boundary.** It makes each burst smaller, and it refuses more normal, uneven traffic.
- **Old counts need to go.** A key that never returns still occupies memory until something deletes it.
- **Counting refusals changes the rule.** If refused requests also counted, a caller that keeps knocking would be treated more strictly in some designs. Decide it and write it down.

## 6. Knowledge Check

1. The limit is 40 per 10 seconds, and the database behind it survives 60 requests in any 10 seconds. Is it safe for a single caller? Give the arrival times that decide it.
2. A partner sends exactly one request every 6 seconds, and the rule is 10 per minute. Does it ever get refused? What if its clock drifts and it sends one every 5.9 seconds?
3. PulseShop starts each partner's window at that partner's first request instead of on the full minute. Which of the two problems in section 4 does this ease, and which remains?

## 7. Micro-exercise

Continue the first table. Requests arrive at 11, 12, 13, 19 and 20 seconds. Write the window, the count before the request, the decision and the wait for each. Then find a stretch from some second up to, but not including, ten seconds later that has the most allowed requests. Several may tie.

## 8. Feedback and correction

Send your table and answers with `READY`. The instructor will move one arrival by a second and ask which rows change. Redo the table if you counted from the first request instead of from the window's start.
