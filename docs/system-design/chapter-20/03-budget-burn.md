---
mdx:
  format: md
---

# Lesson 03 — How fast are we spending the error budget?

> **Chapter 20** · **Phase 1** · **Estimated time**: 20 min

## 1. PulseShop incident

At noon the release manager wants to turn on a new receipt layout. Yesterday’s reliability report was above target. During the last minute, forty buyers saw no receipt. You need to decide whether the current problem deserves an immediate response and what evidence would make another release reasonable.

## 2. Why measure both damage and speed?

An **error budget** is the amount of bad service compatible with a stated objective over its window. It gives product and operations teams a common way to discuss risk. The allowance is a limit on acceptable harm. Spending every last unit brings no benefit by itself.

A brief burst can be serious even if most of the allowance remains. An old incident can leave almost no allowance while current service is healthy. Use a long view to judge the accumulated harm and a recent view to ask whether the problem continues. Neither alone answers both questions.

## 3. Put the allowance and the burn rate in their own units

**The allowance.** A campaign has exactly 200,000 qualifying journeys and needs at least 99.9% good ones. The allowed bad fraction is 1 − 0.999 = 0.001. That is 200 bad journeys. If 150 have failed, 50 remain. With 200 failures the target is just met. With 201 it is missed. Show by how much it is missed, so that 201 and 900 do not look the same.

Do not round the allowance up. An allowance of 2.7 journeys does not cover a third bad one. If you count time instead, a fraction of a second can make sense. Keep one unit through the whole calculation.

**The speed.** The **burn rate** compares what is happening now with what the target allows.

```text
burn rate = recent bad fraction / allowed bad fraction
```

- 1 means that you use up the allowance exactly at the planned pace.
- 5 means five times as fast. It does not mean five failures or five percent.

Two cases have no burn rate. With no recent journeys there is no fraction. Find out whether the traffic stopped or only the reports. With a target of 100%, the allowed fraction is zero and you would divide by zero. Report the failures themselves instead.

## 4. Compare a quiet minute with a sale minute

**Theoretical estimate with synthetic traffic.** Consider two alternative next minutes starting from the same 150 failures above. Keep the final campaign size fixed. The rows describe separate possibilities.

| Minute | Eligible journeys | Bad journeys | Bad fraction | Burn rate |
| --- | ---: | ---: | ---: | ---: |
| Quiet | 100 | 1 | 1% | 10 |
| Sale | 4,000 | 40 | 1% | 10 |

The quiet minute uses 1 / 200 = 0.5% of the original budget. The sale minute uses 40 / 200 = 20%. After the sale minute only ten failures remain. At a continuing forty failures per minute, those ten would last about fifteen seconds if failures arrived evenly and enough journeys remained. That is a projection under stated assumptions. A burst could consume them immediately.

![Three grids of 200 squares, one for each allowed failure. Now 150 are used and 50 remain. After a quiet minute 49 remain. After a sale minute 10 remain.](../figures/20-03-budget.svg "Theoretical estimate. Grey is already spent, orange is this minute, blue remains. Both minutes have burn rate 10.")

Now replace the fixed campaign with the latest 28 days, a **rolling window** that advances as time passes. Old events leave while new events arrive. Both the number of eligible journeys and the number of failures can change. A forecast that keeps the denominator fixed no longer follows automatically. An improvement can even come from an old outage leaving the window.

## 5. Trade-offs and misconceptions

- **A number needs an agreement.** A **budget policy** says what happens when the allowance is used up. For example: normal releases stop, reviewed emergency repairs are allowed, and normal releases start again when the target is met and the release owner has checked the cause. Decide in advance who may approve an exception. “It was the supplier” does not change what buyers experienced.
- **Use two windows for an urgent alert.** Ask for a high burn rate over a longer period and also over the last few minutes. The long one ignores tiny spikes. The short one avoids waking someone for a problem that is over. A slow, steady loss can wait for working hours.
- **Small samples jump.** One failure in two attempts is 50%. It says little about the next thousand. Look at the counts as well.
- **Some failures need no budget.** A leaked address or a double charge needs a reaction at once, however much allowance is left.

## 6. Knowledge Check

1. A 99.5% objective covers 750 attempts. How many whole failures are compatible with it?
2. How can a service have zero recent burn and still miss its rolling objective?
3. With the same ten remaining failures, what happens to the forecast if the next minute brings 2,000 journeys at 1% bad, evenly spaced?

## 7. Micro-exercise

Write a release decision for the noon incident using the sale row. Give a trigger for immediate action, one exception and a review time. Revisit your decision if the forty failures were recorded late and no recent requests have failed.

## 8. Feedback and correction

Submit the decision and calculations with READY. The instructor will check the window, units and distinction between accumulated loss and current pace.
