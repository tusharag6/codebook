---
sidebar_label: "01 · Tokens and waiting"
mdx:
  format: md
---

# Lesson 01 — Twelve seconds of blank box

> **Chapter 27** · **Phase 1** · **Estimated time**: 40 min

## 1. PulseShop incident

PulseShop adds "Explain the difference" to compare two laptops. The box stays blank for about 10 seconds, then 400 words appear at once. Most shoppers have left by the fourth second.

## 2. Why is it so slow?

A database lookup finds an answer that somebody stored. Here nothing is stored. The answer is written on the spot.

A **large language model (LLM)** is a program that has learned, from a very large amount of text, to guess what comes next. Your phone keyboard does a small version of this when it suggests the next word. **Training** is the learning step, done once by the model's maker. Using the finished model to get output is **inference**.

The model works with **tokens**: small pieces of text, often a word, part of a word or a punctuation mark. A program called a **tokenizer** cuts text into them. For example, `unbelievable!` might become `un`, `believ`, `able`, `!`. The exact split depends on the model.

The text you send in is the **prompt**. For PulseShop it holds the instructions, the two product descriptions and the shopper's question.

## 3. One token at a time

The model does not write the answer in one piece. It repeats one step.

```text
read:   "Which is lighter? Laptop A 1.2 kg, Laptop B 1.6 kg."
step 1  ->  "Laptop"
step 2  ->  reads prompt + "Laptop"       ->  " A"
step 3  ->  reads prompt + "Laptop A"     ->  " is"
...until it produces a special "end" token or reaches a length limit
```

So a 500-token answer takes 500 steps, one after the other. The first phase, reading the whole prompt, is often called **prefill**. The second, producing tokens one by one, is called **decode**.

Prefill is fast per token because all prompt tokens are already known and the chip can process many of them **at the same time**. Decode cannot do that within one answer: token 2 does not exist until token 1 has been chosen.

## 4. Two clocks and one bill

That gives two separate waits.

- **Time to first token (TTFT)**: waiting in line, if any, plus reading the prompt.
- **Generation time**: the number of output tokens multiplied by the time per token.

A **theoretical example**: a prompt of 3,000 tokens read at 6,000 tokens per second, and 500 output tokens written at 50 tokens per second.

```text
TTFT        = 3,000 ÷ 6,000 = 0.5 s
generation  =   500 ÷    50 = 10 s
total       = 0.5 + 10      = 10.5 s
```

**Streaming** sends each token to the browser as soon as it exists, instead of holding the answer until the end. The total stays 10.5 s. The blank box lasts 0.5 s.

![Two time lines for the same answer. Without streaming the shopper sees nothing for ten and a half seconds. With streaming the first words appear after half a second and the rest follows.](../figures/27-01-stream.svg "Streaming changes when the shopper sees something, not when the answer is complete.")

### The bill

A **hosted** model runs on a provider's machines and you call it over the network. It is usually billed per token, with separate prices for input and output. Assume ₹200 per million input tokens and ₹1,000 per million output tokens.

```text
input     3,000 × 200   ÷ 1,000,000 = ₹0.60
output      500 × 1,000 ÷ 1,000,000 = ₹0.50
one call                              ₹1.10
```

Some calls fail or give an unusable answer. Suppose that of every 10 calls you pay for, 9 give a usable answer.

```text
cost per successful answer = 10 × ₹1.10 ÷ 9 = ₹1.22
```

That is the number to budget.

### How big is a token, and how much fits

A rough rule for English is about 4 characters per token, so 3,000 tokens is around 12,000 characters, or a few pages. Other languages and product codes often need more tokens for the same meaning. It is a **rule of thumb**; count with the provider's tool before you budget.

A model can only read a limited number of tokens in one call, including what it writes. This limit is the **context window**. What does not fit is not read at all, so your code must choose what to send.

### A conversation costs more each turn

The model keeps nothing between calls. To continue a chat, your code sends the earlier turns again. Assume the shopper adds 50 tokens per follow-up and every answer is 500 tokens.

```text
turn     input sent                      output
1        3,000                             500
2        3,000 + 500 + 50 = 3,550          500
3        3,550 + 500 + 50 = 4,100          500
total    10,650                          1,500

input    10,650 × 200   ÷ 1,000,000 = ₹2.13
output    1,500 × 1,000 ÷ 1,000,000 = ₹1.50
conversation                          ₹3.63
```

Three turns cost more than three first turns (`3 × ₹1.10 = ₹3.30`), and the gap widens with length. Shortening or summarising old turns saves money and can drop a detail the shopper mentioned once.

### From one call to a month

```text
10,000 successful answers a day × ₹1.22 = ₹12,200 a day
× 30 days                               = ₹366,000 a month
```

A change that removes 1,000 input tokens from each call saves `1,000 × 200 ÷ 1,000,000 = ₹0.20`, about ₹2,200 a day at this volume, counting the failed calls. Do this arithmetic before choosing what to optimise.

## 5. Trade-offs and misconceptions

The other choice is to run a model on your own server.

| | Hosted model | Your own server |
| --- | --- | --- |
| You pay for | tokens used | the machine, busy or idle |
| Limits | the provider's **rate limits** (a cap on requests or tokens per minute) | your memory and speed |
| Data | leaves your network | stays |
| Work | handle errors and limits | run, secure and update the model server |

Your own server needs a **graphics processing unit (GPU)**, a chip that does very many calculations in parallel. Assume it costs ₹250 per hour.

```text
per day     24 h × ₹250       = ₹6,000
break-even  ₹6,000 ÷ ₹1.22    ≈ 4,900 successful answers per day
```

Below that, hosted is cheaper. Above it, your own machine pays off **only if** it can produce that many answers in time. Traffic that comes in an evening peak needs more machines than the daily average suggests.

- **"Streaming makes it faster."** It makes progress visible. The total time and the price are unchanged.
- **"One token is one word."** Often less. Count with the provider's tool.
- **"A shorter prompt gives the same answer."** Removing the product facts saves money and produces confident guesses.
- **"Streamed text is safe to show."** You cannot take back words the shopper already read. A check of the whole answer must happen before you show it, or be designed to work on pieces.

**Assumptions and limits.** Real reading and writing speeds change with load, model and prompt length. The numbers here are chosen for arithmetic, not measured.

## 6. Knowledge Check

1. A prompt has 8,000 tokens, read at 4,000 per second, and the answer has 200 tokens at 40 per second. Compute TTFT and total time.
2. Which change helps the total more for that call: halving the prompt or halving the answer?
3. Using the prices above, compute the cost of a call with 10,000 input and 100 output tokens. Which half of the bill would you attack?
4. A product page needs the whole explanation checked for wrong prices before display. What happens to the benefit of streaming?

## 7. Micro-exercise

Open any chat assistant, ask for a long story and then a one-word answer, time both first words and both finishes with a clock, and say which of the two waits changed.

## 8. Feedback and correction

Send your answers and four measured times with `READY`. The instructor will give you a shorter deadline and ask which lever you pull first.
