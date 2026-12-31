---
sidebar_label: "01 · No reply is not no"
mdx:
  format: md
---

# Lesson 01 — No reply is not a "no"

> **Chapter 08** · **Phase 1** · **Estimated time**: 35 min

## 1. PulseShop incident

A buyer pays ₹4,990 on a train. The app shows a spinner, then "Something went wrong. Try again?" They tap the button. Two days later the bank statement shows two payments, and PulseShop has two orders. The app, the server and the payment company all did what they were told.

## 2. Why can't the app just know?

You post a letter with a cheque and hear nothing back. Did the letter get lost, or only the reply? Sending a second cheque is a bad idea until you know. Software is in the same position.

The app sent a request and heard nothing before its time limit. That is all it knows. Chapter 03 said it in one line: "timed out" means unknown. A **timeout** describes the app's patience. It says nothing about the server. The request may never have arrived, or the server may have finished everything and only its answer got lost.

So there are three outcomes and not two: it worked, it failed, and **unknown**. Code that treats unknown as failed charges people twice. Code that treats it as success ships nothing and says thank you.

## 3. Four places to lose a message

![The phone sends an order to PulseShop. PulseShop asks the payment company to charge 4,990. The payment company answers that it has charged. PulseShop answers the phone with order O42.](../figures/08-01-four-arrows.svg "Lose a grey arrow and nothing was paid. Lose an orange one and the money is gone. The phone sees the same silence.")

The connection can break at any arrow.

| Lost | Buyer charged? | Order stored? | What the phone sees |
| --- | --- | --- | --- |
| Arrow 1 | No | No | Nothing |
| Arrow 2 | No | No | Nothing, or an error from PulseShop |
| Arrow 3 | **Yes** | Not yet, and never if PulseShop crashes now | Nothing, or an error from PulseShop |
| Arrow 4 | **Yes** | Yes | Nothing |

The last column is the problem. Four different situations look the same from the phone. More careful code in the phone cannot separate them, because the missing fact is on the other machine.

Walk through arrow 3 as each side sees it. The payment company has a record: "charged 4,990". PulseShop sent a request and has not heard back. The phone is waiting. Support, searching PulseShop's orders, finds nothing, while the buyer's bank shows the money gone.

A 500 response belongs here too. The server says that it had a problem. It does not say how far it got.

Read the table as a game: you are the phone, and you only see the last column. In all four rows you see the same silence or the same vague error. There is no rule you could write in the phone that picks the right row.

## 4. A retry, traced

**Illustrative trace.** Arrow 4 is lost, and the buyer taps again. Amounts and identifiers are invented.

| Time (s) | Event | Payments | Orders |
| ---: | --- | ---: | ---: |
| 0.0 | Phone sends the order | 0 | 0 |
| 0.4 | PulseShop charges ₹4,990 | 1 | 0 |
| 0.5 | PulseShop stores O42 | 1 | 1 |
| 0.6 | The answer is sent, the train enters a tunnel | 1 | 1 |
| 10.0 | The phone gives up waiting | 1 | 1 |
| 14.0 | The buyer taps "Try again" | 1 | 1 |
| 14.5 | PulseShop charges and stores O43 | **2** | **2** |

At 14 seconds the server receives a request that looks exactly like a second purchase of the same mug. Some buyers really do buy the same thing twice. Nothing in the message says which case this is.

**Would asking first help?** The app could request the buyer's latest orders before trying again. Finding the matching order can settle the question. An empty list cannot prove that the buyer was never charged, even after the first attempt has stopped. If it is still running, the list is empty, the app sends a second order and both complete. A check narrows the gap and does not close it.

**Where the model breaks.** The table assumes that a lost message is lost for good. Networks can also deliver a request late. A first attempt may reach the server after the buyer has given up, or even after the second one.

## 5. Trade-offs and misconceptions

You can choose what happens after "unknown", and each choice has a cost.

| Policy | Result | Suits |
| --- | --- | --- |
| Never try again | Done at most once. Sometimes not at all. | A log line you can afford to lose |
| Try again until an answer comes | May happen zero, one or several times. Success needs a reachable service and a request that can succeed. | Work that is harmless to repeat |
| Try again, and let the receiver recognise a repeat | At most one successful effect while the receiver remembers. A permanent failure can still leave none. | Payments and orders |

The first policy makes at most one attempt, often called **at-most-once**. The second keeps trying to get an answer; with suitable recovery it can give **at-least-once** delivery, which still does not promise that the work succeeds.

The third row is the subject of this Chapter. Note the wording. The message may still arrive several times. What happens once is the **effect**. No network setting can give you that. The receiver has to do it.

- **"POST timed out, so it failed" is the original mistake.** Write "unknown" in your code and in your logs.
- **A longer timeout does not remove the problem.** It makes the unknown case rarer and the buyer wait longer.
- **Disabling the button is polite, not safe.** It stops double taps. It does not stop a lost answer, a restarted app or an automatic retry in an HTTP library.
- **Some requests are already safe to repeat.** Setting an address to the same value twice changes nothing more. Adding a payment does.

## 6. Knowledge Check

1. PulseShop answers 503 before it looks at the body, and 500 when its code fails anywhere. After which one may the app safely try again without further help? What would you have to promise about 503?
2. A colleague proposes: "Refuse a second order from the same buyer with the same items within 60 seconds." Name one honest buyer it hurts and one double charge it misses.
3. In the trace, the app checks for existing orders at 0.45 seconds instead of trying again at 14. What does it see, and what would it wrongly conclude?

## 7. Micro-exercise

Take three PulseShop operations: changing the delivery address, applying a one-time voucher and sending a receipt by email. For each, write what goes wrong if it runs twice and what goes wrong if it never runs. Then decide which policy from the table you would choose today, before knowing the rest of this Chapter.

## 8. Feedback and correction

Send your list and answers with `READY`. The instructor will cut one arrow in each of your operations and ask what the caller knows. Correct any answer that uses information only the other machine has.
