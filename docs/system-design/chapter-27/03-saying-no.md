---
sidebar_label: "03 · Saying no"
mdx:
  format: md
---

# Lesson 03 — The queue that nobody survives

> **Chapter 27** · **Phase 1** · **Estimated time**: 40 min

## 1. PulseShop incident

A sale starts at 20:00. The model server can finish 5 explanations per second and 12 arrive every second. Nothing crashes and no error is logged. At 20:10 a shopper asks a question and the answer arrives at 20:24.

## 2. Why not keep every request?

A queue (Chapter 17) stores work that arrives faster than it can be done. It helps with a **short burst**: the line grows for a moment and then drains. It cannot help when the overload **lasts**, because the line grows for as long as the overload does.

```text
growth per second     12 arrive − 5 finished = 7

time      waiting
0 min           0
1 min         420     7 × 60
2 min         840
5 min       2,100
10 min      4,200     7 × 600
```

The request that joins at 10 minutes has 4,200 ahead of it.

```text
its wait = 4,200 ÷ 5 per second = 840 s = 14 minutes
```

That shopper is long gone. The server still spends its time on their answer, so later shoppers wait behind work that nobody will read.

## 3. Decide at the door

**Admission control** means deciding, when a request **arrives**, whether to take it. A restaurant that says "we cannot seat you tonight" at the door is kinder than one that seats you and serves at midnight. A model server has three reasons to say no.

- **Too large**: it can never fit in memory (Lesson 02). Refuse at once; waiting cannot help.
- **Line full**: the wait would be longer than a shopper stays.
- **Over an allowance**: one caller would take the capacity of others (Chapter 07).

### How long may the line be?

Work backwards from patience. If shoppers stay 6 seconds and you finish 5 requests per second:

```text
line limit = finish rate × patience = 5 × 6 = 30 requests
```

Request number 30 in line waits about 6 seconds. Number 31 would wait longer than anyone stays.

The limit is only as good as the finish rate. During the sale prompts get longer and the server manages 2 per second. The same line of 30 then means `30 ÷ 2 = 15 s`. Measure the real wait and adjust the limit, or set it from the waiting time itself.

![Waiting requests over ten minutes. Without a limit the line rises to 4,200. With a limit of 30 it stays flat at 30 and the extra requests are refused at once.](../figures/27-03-queue.svg "A bounded line turns a slow failure for everyone into a fast no for some.")

With the limit, `12 − 5 = 7` requests per second are refused **at once**, and the others are served in seconds.

### Say something useful

A refusal is a product decision. In order of preference:

1. Show a stored comparison, or the two specification tables side by side.
2. Use a smaller, cheaper model, if you have **tested** that it is good enough.
3. Say that the explanation is busy, and keep the rest of the page working.

A service that refuses tells the caller with **HTTP status 429**, "Too Many Requests". It may add a `retry-after` header: the number of seconds to wait before trying again. The Claude API, for example, limits requests and tokens per minute and answers this way. Chapter 21 showed how to retry without making a storm.

## 4. Order of service

The line is first come, first served. Suppose a request at the front needs 20,000 tokens of memory and only 8,000 are free. Small requests behind it would fit, and they wait anyway. This is **head-of-line blocking**, the same effect as one full trolley at a single supermarket till.

| Rule | Good | Bad |
| --- | --- | --- |
| Strict order | every request gets its turn | free memory sits unused |
| Small ones may pass | more work done | the large one may wait forever (**starvation**) |

Choose, and write down which. This Chapter's Task uses strict order.

### Stop unwanted work

If the shopper closes the page, their answer is still being written and their memory is still held. The cancellation has to travel the whole way: browser, then your app server, then the model server, which stops generating and frees the memory. A timeout in the browser alone frees nothing.

**Assumptions and limits.** The line formula assumes a steady completion rate. Real rates move with prompt and answer lengths.

### Counting tokens at the door

A limit on requests alone treats a 500-token call and a 20,000-token call as equal. Add a limit on tokens. Assume an allowance of 600,000 input tokens per minute:

```text
calls of  3,500 tokens   600,000 ÷  3,500 = about 171 calls a minute
calls of 20,000 tokens   600,000 ÷ 20,000 =         30 calls a minute
```

The **token bucket** of Chapter 07 works here unchanged, except that one request takes as many units as it has tokens. The output length is not known yet at the door, so count the maximum the request is allowed to write, or correct the count when it finishes.

### A deadline on each waiting request

A line limit is checked on arrival. Conditions can change after that. Give each request a **deadline**, the latest moment at which starting it is still useful. When the server picks the next request from the line, it drops those past their deadline.

```text
patience 6 s, writing the first words takes about 1 s
a request is worth starting only if it has waited less than 5 s
```

This stops the server from spending memory on answers nobody will read.

### What to watch

Four numbers show whether the door is set correctly: the **line length**, the **time spent waiting**, the **share of requests refused**, and the share **cancelled** by shoppers who left. A rising cancel share with no refusals means the line is too long: people are being admitted and then giving up.

## 5. Trade-offs and misconceptions

- **"Refusing loses customers."** The unbounded line loses more of them, later.
- **"Autoscaling fixes it."** **Autoscaling** adds machines automatically when load rises. A new model server may take minutes to load its weights. The line must survive those minutes.
- **"One limit per second is enough."** Ten huge prompts differ from ten small ones. Limit tokens as well as requests.
- **"A longer line is safer."** It hides the problem and lengthens every wait.

## 6. Knowledge Check

1. A server finishes 20 requests per second and shoppers stay 4 seconds. How long may the line be?
2. 50 requests arrive per second for 30 seconds at that server, with no limit. How long is the line at the end, and how long does the last one wait?
3. The line holds 40 and a request arrives that needs more memory than the machine has. What should it be told, and why not queue it?
4. Your fallback is a smaller model. Which evidence do you need before you may use it?

## 7. Micro-exercise

A coffee shop serves one cup every 40 seconds and customers give up after 5 minutes; choose a line limit, then decide whether a customer wanting 20 cups may join, and defend both.

## 8. Feedback and correction

Send your answers and decision with `READY`. The instructor will double the arrivals and ask which of your choices still holds.
