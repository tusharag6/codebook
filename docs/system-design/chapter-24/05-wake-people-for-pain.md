---
sidebar_label: "05 · Wake people for pain"
mdx:
  format: md
---

# Lesson 05 — Wake people for pain

> **Chapter 24** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

An alert on processor load woke the engineer on duty fourteen times last week. Every time the shop was fine. On Saturday one payment provider refused every card for three hours. No alert fired, because no processor was busy. The first report came from a buyer.

## 2. Why alert on what buyers feel?

An **alert** tells a person that something needs attention. A **page** is an alert that interrupts them now, even at night. That interruption is expensive, and it wears out. After thirteen false pages the fourteenth is read slowly.

This meaning of **page** comes from the pagers that staff once carried. It is not a web page.

You cannot list every cause in advance. Disks fill, certificates expire, providers fail. There are far fewer ways for a buyer to be hurt. The page does not load, it is too slow or the result is wrong. A few alerts on those cover causes that nobody has thought of yet.

A car's dashboard works like this. The driver gets a few lights for harm that matters now. The mechanic has the detailed measurements for finding why.

## 3. Symptoms call, causes explain

A **symptom** is harm that a user can notice. A **cause** is one reason for it. The same fact can be either. For the database team, a slow query is a symptom that its own users feel. For PulseShop's buyers, it is one possible cause.

A fever is a symptom. An infection is one possible cause. The patient calls a doctor about the fever, and the doctor then looks for the cause.

| Signal | Kind for buyers | Sensible use |
| --- | --- | --- |
| 3% of checkouts fail | Symptom | Page |
| Processor at 95% | Possible cause | Chart to open during an incident |
| Disk full in 5 days at this rate | Harm with a known date | Ticket for working hours |
| No checkout data at all | Unknown | Page, after a short wait |

Chapter 20 defined the **burn rate** as the recent bad fraction divided by the fraction the objective allows. It turns "how bad" into "how soon". At a burn rate of 1, a 30-day allowance lasts 30 days. At 10 it lasts 3. In general it lasts 30 days divided by the burn rate, if the rate stays the same.

An alert must also choose a **window**, the stretch of recent time it looks at. A short window reacts quickly and also reacts to one unlucky minute. A long window is calm, and it keeps firing long after the repair because the bad hour is still inside it. A common answer is to require both. The long window shows that the harm is serious. The short one shows that it is still happening.

**Firing** means that the alert's condition is true and it is sending its message.

**Assumptions and limits.** This works when there are enough requests. At four requests per hour, one failure is 25%. It also assumes that the measurement reflects the buyer. If the request never reaches your server, your server counts no failure.

## 4. One threshold, three moments

**Theoretical example with synthetic data.** The objective is 99.9% good checkouts over 30 days, so 0.1% may be bad. Page when the burn rate is above 14.4 in both the last hour and the last 5 minutes. Where does 14.4 come from? Thirty days have 720 hours. An hour at 14.4 uses 14.4 / 720 = 2% of the month's allowance, assuming steady traffic.

| Moment | Bad in last hour | Burn | Bad in last 5 min | Burn | Page? |
| --- | ---: | ---: | ---: | ---: | --- |
| 14:05, provider has just failed | 1,500 of 60,000 = 2.5% | 25 | 1,500 of 5,000 = 30% | 300 | Yes |
| 14:40, one short hiccup at 14:20 | 240 of 60,000 = 0.4% | 4 | 5 of 5,000 = 0.1% | 1 | No |
| 15:10, repaired at 14:58 | 3,000 of 60,000 = 5% | 50 | 0 of 5,000 | 0 | No |

**Reading a cell.** In the first row, 1,500 of 60,000 is 2.5% bad. The objective allows 0.1%, and `2.5% ÷ 0.1% = 25`. The last five minutes hold the same 1,500 bad checkouts among only 5,000, which gives 30% and a burn of 300.

The rows are separate situations, not one afternoon. In the last row the hour still looks terrible, and the short window correctly keeps quiet. A rule with only the long window would have paged for something that was already repaired.

**Why the middle row stays quiet.** The hiccup happened 20 minutes before 14:40. It still counts in the hour, at a burn of 4, which is below 14.4 in any case. The last five minutes are normal.

![The bad minutes end at 14:58. At 15:10 the window of the last hour still contains them. The window of the last five minutes contains none.](../figures/24-05-two-windows.svg "Theoretical example, the third row of the table, with the bad checkouts drawn as one ten-minute block. A page needs orange in both windows.")

The rule says nothing about payment providers. It would have caught Saturday, and it will also catch the next cause that nobody listed. After the page arrives, the engineer opens the charts of causes and follows the loop from Lesson 04.

Every page should name the harm, link to the chart and suggest a first step. "Checkout: 30% failing for 5 minutes. Compare payment providers first" is ready to act on. "Processor busy on app-7" is not.

A useful test for any page: what would the person do at 3 a.m. after reading it? If the answer is "wait and see", it should not have woken them.

## 5. Trade-offs and misconceptions

- **"More alerts make us safer."** Each one that needs no action teaches people to ignore the next. Delete it, or turn it into a ticket or chart.
- **A small group can suffer unseen.** If 0.05% of buyers use one bank and all of them fail, the overall rule stays silent. Watch important groups separately, with a short list as in Lesson 02.
- **Monitoring fails together with the system.** If both share a network, your charts vanish when you need them. Check from outside and treat missing data as a signal.
- **Some causes deserve an alert.** A certificate that ends in 7 days has caused no harm yet, and its date is certain. That is a ticket, not a page.
- **The numbers are a policy.** Google's workbook suggests 14.4 for a one-hour window. A small shop with little traffic needs other values, or longer windows.

## 6. Knowledge Check

1. Last hour has 60,000 checkouts with 1,200 bad, last 5 minutes has 5,000 with 50 bad. Apply the rule. Then say what these numbers suggest about the direction of the incident.
2. An alert fires when the queue of label jobs is longer than 1,000. Rewrite it so that it describes harm, and name the extra measurement you need.
3. At night PulseShop has 20 checkouts per hour. Calculate the burn rate after one failure and propose a rule that would not page for it. What do you give up?
4. The checkout chart drops to zero at 03:00. List two explanations and one check from outside that separates them.

## 7. Micro-exercise

Take three notifications your phone sent you this week, classify each as page, ticket or chart, and rewrite one so that it names the harm and a first step.

## 8. Feedback and correction

Send your classification and answers with `READY`. The instructor will name a failure that your rules would miss and ask what evidence would have revealed it.
