---
sidebar_label: "04 · Load that does not wait"
mdx:
  format: md
---

# Lesson 04 — Did your load test wait politely?

> **Chapter 25** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

Before the last sale a load test reported that 99% of answers came within 100 ms. During the sale the shop froze for five seconds at a time and shoppers left. Afterwards the team repeated the test and got the same good number, although two people watching the screen saw it freeze. The tool had measured something true and answered the wrong question.

A **load test** is a program that sends many requests to your own system, to see how it behaves before real people arrive.

## 2. Why can a correct tool mislead?

A load test has to decide when to send the next request. There are two basic answers.

- **Closed loop.** A fixed number of senders. Each sends a request, waits for the answer, then sends the next. A till with one queue of ten colleagues behaves like this.
- **Open loop.** Requests arrive on a schedule, whether or not earlier ones are finished. A crowd at noon behaves like this. Nobody waits for a stranger's answer before clicking.

When the shop slows down, a closed loop slows down with it. The test becomes gentler exactly when the shop is in trouble.

With 10 senders and a shop that answers in 0.1 s, the test sends 100 requests per second. If answers slow to 1 s, the same test sends only 10 per second, without anyone having chosen that.

## 3. What gets lost

A **percentile** such as p99 is the value that 99% of the samples stay below. It can only describe samples that exist. When senders are stuck waiting, the requests that *would* have been sent during the freeze never happen, so their long waits are never recorded. This gap is called **coordinated omission**: the tool and the slow system together leave out the bad samples.

A **sample** is one measured request. If you have 100 samples in order from fastest to slowest, p99 is near the 99th of them. If the slow requests were never sent, they are not among the 100.

An open schedule fixes the count. It also needs a clear start time. If a request was due at second 5.0 and could only be sent at second 7.0, the person behind it has waited from 5.0. Measuring from 7.0 hides two seconds.

It is like a train that was due at 5:00 and left at 7:00. A passenger who arrived at 5:00 waited two hours, whatever the timetable of the second departure says.

Both models are simplifications. A crowd arriving at a sale is close to open. One shopper who reads a page, then clicks, then pays is closed, because each step needs the one before it. A realistic test lets *shoppers* arrive on a schedule and lets each of them take steps in order.

## 4. Worked example: one freeze, two reports

**Theoretical estimate** with invented inputs. The shop answers in 100 ms. A test lasts 20 s. In the middle the shop answers nothing for 5 s, then serves all waiting requests at once.

| | Closed loop, 40 senders | Open loop, 400 per second |
| --- | --- | --- |
| Requests in the 15 good seconds | 40 ÷ 0.1 s × 15 = 6,000 | 400 × 15 = 6,000 |
| Requests during the freeze | 40, one per stuck sender | 400 × 5 = 2,000 |
| Their waiting time | About 5 s each | From 5 s down to 0 s |
| Share of slow samples | 40 ÷ 6,040 = 0.7% | 2,000 ÷ 8,000 = 25% |
| Reported p99 | 100 ms | About 4.8 s |

**The arithmetic behind the table.** Forty senders that each need 0.1 s per request send `40 ÷ 0.1 = 400` requests per second, so both tests offer the same load while the shop is healthy. The 80 samples of the open test are 1% of 8,000. At 400 arrivals per second they span `80 ÷ 400 = 0.2` s.

The closed test had 0.7% slow samples, so its p99 falls on a fast one. The open test has 80 samples in its worst 1%. Those are the first 80 arrivals of the freeze, which came within 0.2 s and waited about 4.8 s.

**Why p99 lands where it does.** p99 ignores the slowest 1% of samples. When only 0.7% are slow, all of them fall inside the ignored part. When 25% are slow, they cannot all be ignored.

Same shop, same freeze. Both reports have the same median of 100 ms. The model is kind to the shop in one way: a real shop would need time to work off 2,000 waiting requests, so the true picture is worse.

![Waiting time by time of arrival. With an open schedule, requests keep arriving in the freeze and wait from 5 seconds down to 0. The closed test records only the 40 requests that were sent at the start of the freeze.](../figures/25-04-omitted.svg "Theoretical estimate, with the freeze drawn from 7.5 to 12.5 s. The closed test sees only the orange dot. The rest of the blue slope never enters its report.")

**The tool in this Chapter.** autocannon is a small program that sends HTTP requests from Node.js. By default it is a closed loop with a fixed number of connections. Its `overallRate` option gives each connection a number of requests per second. The connection sends them one after the other at the start of the second and then pauses. It still waits for every answer. So the tool stands between the two models and can miss bad samples.

A **connection** here is one open line to the server. As autocannon uses it by default, it carries one request at a time, so ten connections behave like ten senders.

autocannon can add calculated samples for the missing ones. In version 9 that calculation uses a wrong unit and makes the shop look faster. The verifier therefore turns it off and prints the raw waiting times of successful answers. Two rules for reading its report:

- Compare the offered rate with the completed rate before you look at any percentile. If they differ, the report describes an overloaded test.
- Read the p99 as the best case for a real crowd.

Sender and shop also share your computer. A busy sender looks like a slow shop. Note what else was running, and treat the result as a comparison between two versions on one machine.

So a slow result has two possible causes, the shop or the sender. Running the same test against an endpoint that does almost nothing shows how fast the sender alone can go.

## 5. Trade-offs and misconceptions

- **"Closed is wrong."** It is right when the users wait for you, for example ten colleagues in a warehouse tool. Choose the model that matches who sends.
- **"Open is always better."** An open test above capacity never settles. Its queue and its waiting times grow until you stop it, so the result depends on how long you ran it. It shows how the system overloads, not a stable speed.
- **"More connections make it open."** They only move the point where the senders are all stuck.
- **"The average is fine."** An average mixes the freeze into thousands of quick answers. Report the median, a high percentile, the maximum and the error count together.
- **"Passed at 400 per second."** Passed with this mix, these keys, this data and an empty shop. One popular product and a thousand products are different tests at the same rate.
- **"Fast answers are good answers."** An error page is very fast. Count the status codes, and count what customers got.

## 6. Knowledge Check

1. In the worked example the freeze lasts 1 s instead of 5 s. Recalculate the share of slow samples in both columns. Which report changes more, and why?
2. A tool offers 400 requests per second and reports 240 completed with a p50 of 90 ms. Which conclusion can you draw, and which not?
3. You test the Buy button with 40 connections and one buyer name. Give two reasons why the result says little about a sale with 40,000 shoppers.

## 7. Micro-exercise

Describe a load test for the sale in your proposal on half a page. Say who arrives on a schedule and which steps wait for each other. Give the mix of reads and purchases. List the numbers you will print. End with one result that would make you call off the sale.

## 8. Feedback and correction

Submit the description and answers with `READY`. The instructor will ask what your test does while the shop freezes and what it would then report. Correct any plan whose sender becomes gentler when the shop gets slower, or say why that is right for your users.
