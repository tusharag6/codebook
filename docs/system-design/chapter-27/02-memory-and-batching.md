---
sidebar_label: "02 · Memory and batching"
mdx:
  format: md
---

# Lesson 02 — The GPU is busy and the queue is long

> **Chapter 27** · **Phase 1** · **Estimated time**: 40 min

## 1. PulseShop incident

PulseShop runs its own model. At the evening peak requests wait 40 seconds. The graph shows that for long stretches the GPU is writing an answer for only one shopper, while others wait.

## 2. Why not one request after another?

A GPU is fast at doing the same step for many requests **at once**. A single request uses only a small part of the chip. Think of a bus: driving it with one passenger costs nearly as much as with forty.

So the server forms a **batch**, a group of requests processed together. In one **step** the chip produces one new token for **each** member.

The total number of tokens the server produces per second, over all requests, is its **throughput**. The speed one shopper sees is different, and the two pull against each other.

The simple method, **static batching**, starts a group and waits until every member has finished before starting the next. A request for 20 tokens that shares a group with one for 500 is done early, and its place stays empty for 480 steps.

## 3. Join and leave at every step

**Continuous batching** decides again after **every** step. Finished requests leave and waiting requests join. It is a taxi rank rather than a tour bus: a free seat is filled at once. Anyscale measured large throughput gains from this in 2023 on their setup; the gain depends on how much the answer lengths differ.

A trace with two places. A needs 2 steps, B needs 6, C needs 2.

```text
step            0-2      2-4      4-6      6-8
static     1    A        empty    empty    C
           2    B        B        B        -
continuous 1    A        C        -        -
           2    B        B        B        -
```

With static batching C finishes at step 8. With continuous batching it finishes at step 4.

![Two schedules with two places each. In the static one, the short request finishes and its place stays empty until the long one ends. In the continuous one, the next request takes the free place at once.](../figures/27-02-batching.svg "The same two places finish three requests sooner when a place is refilled at once.")

## 4. Memory sets the number of places

To write the next token, the model looks back at every earlier token of that request. To avoid recomputing everything each step, it stores some numbers for every token it has handled. This store is the **KV cache**. KV stands for key-value: for each token it keeps a "key" used to find what is relevant and a "value" holding what that token contributes. For this course you only need to know that **every token of every active request takes memory, until that request ends**.

One request's cache grows as it goes:

```text
after reading a 3,500-token prompt    3,500 tokens stored
after writing 100 tokens              3,600 tokens stored
after writing all 500                 4,000 tokens stored, then freed
```

The cache lives in the GPU's own memory, which is small and fixed. The model itself must fit there too: its learned numbers are the **model weights**. Suppose 16 GB remain after the weights, and one token needs 0.5 MB. (The real figure depends on the model's size and on how precisely numbers are stored. This page uses 1 GB = 1,000 MB to keep the arithmetic simple; GPU tools often count 1,024.)

```text
capacity              16 GB = 16,000 MB
tokens that fit       16,000 MB ÷ 0.5 MB        = 32,000 tokens
request 3,500 + 500   4,000 tokens   32,000 ÷ 4,000 =  8 at once
request   700 + 100     800 tokens   32,000 ÷   800 = 40 at once
```

So prompt length decides how many shoppers you serve at once.

**Reserve or hand out as needed?** A server can set aside the whole maximum size when a request starts. It never runs out, but much of the reserved space sits empty, because an answer often ends early. Or it can hand out memory in small blocks as the answer grows, which fits more requests. That is the idea of the PagedAttention paper behind a model server called vLLM.

The second way can run out in the middle of answers. Then the server has two choices: **preempt** a request (drop its cache, and recompute it later when there is room), or **swap** its cache out to the computer's slower main memory and bring it back later. Either way that shopper waits longer. vLLM's documentation describes preemption with recomputation.

### From places to answers per second

Memory gives the number of **places**. How many shoppers that serves also depends on how long each one stays.

```text
finished per second = places ÷ seconds each request stays

8 places, 10 s each   ->  8 ÷ 10 = 0.8 per second  =  48 per minute
8 places,  5 s each   ->  8 ÷  5 = 1.6 per second  =  96 per minute
```

Halving the time each request stays doubles the answers, with no new hardware. A shorter answer does both things at once: it leaves its place sooner and it fills less memory while it is there. The formula is a **theoretical** average that assumes all places are kept busy, which needs a steady supply of waiting requests.

### The same prompt many times

Every PulseShop request starts with the same instructions, say 1,500 tokens. Storing them once per request repeats the same work and the same memory. Many servers can keep one copy of a shared beginning and let all requests use it. This is **prefix caching**.

```text
without sharing   8 requests × 1,500 = 12,000 tokens of instructions
with sharing                            1,500 tokens
```

It works only while the beginnings are **exactly** the same. Put the fixed text first and the changing text (the shopper's question, today's date, their name) after it. One changed character near the start means nothing after it can be shared. Never share a beginning that contains one shopper's private data with another shopper's request.

## 5. Trade-offs and misconceptions

A bigger batch gives more total throughput and usually less speed per request.

```text
 8 requests at 40 tokens/s each  =  320 tokens/s in total
32 requests at 15 tokens/s each  =  480 tokens/s in total
```

Four times the requests give only 1.5 times the work, because the chip and its memory links are shared. A 300-token answer takes `300 ÷ 40 = 7.5 s` in the first case and `300 ÷ 15 = 20 s` in the second. The speeds here are **theoretical**.

- **"High utilisation is good."** It can mean long waits. Chapter 01 showed that a queue keeps growing when work arrives faster than it is finished.
- **"Average length is enough."** A few very long prompts can fill the memory that many short ones needed.
- **"Buy a second GPU."** First check what a shorter prompt or a capped answer gives back.
- **"Batching changes the answer."** Its purpose is timing. Why words can differ between runs is a Chapter 30 topic.

**Assumptions and limits.** Real servers read long prompts in pieces so that writing does not stall. This picture treats reading and writing alike.

## 6. Knowledge Check

1. Memory holds 24,000 tokens. How many requests of 5,000 input and 1,000 output tokens fit, if each reserves its whole size?
2. In the trace, give C 4 steps instead of 2. When does it finish under each method?
3. You cap answers at 200 tokens instead of 1,000 with a 1,800 token prompt. By what factor does the number of places change?
4. A server hands memory out as answers grow and runs out. Name the two things it could do and what each costs the shopper.

## 7. Micro-exercise

Draw the step schedule for three places and five requests of lengths 3, 8, 2, 5 and 1 with continuous batching, and say which request waited longest.

## 8. Feedback and correction

Send your answers and schedule with `READY`. The instructor will put a very long request at the head of your line and ask what happens behind it.
