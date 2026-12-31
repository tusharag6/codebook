---
sidebar_label: "01 · Safe retries"
mdx:
  format: md
---

# Lesson 01 — The payment timed out. Did it happen?

> **Chapter 21** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

At PulseShop a payment request takes longer than 250 ms. The screen offers a button labelled “Try again”. Support finds two charges for the same basket. The network team can prove that the first reply never reached the browser. You need to decide what that observation actually permits the application to do.

The **payment provider** is an outside company that moves the money. PulseShop sends it a request over the network and waits for a reply. Either message can be slow or lost on the way.

## 2. Why separate waiting from doing?

A **timeout** limits how long the caller waits for a particular operation. A **deadline** is the last instant at which the caller can still use a result. Neither one tells you that a remote worker stopped. A **retry** is a fresh attempt at the same intended operation. If the first attempt can still change state, the two attempts may overlap.

The two are related in one direction: every timeout should end before the deadline does. A timeout belongs to one call. A deadline belongs to the whole wish of the buyer, however many calls serve it.

Think of hanging up a phone call to a shop after waiting too long on hold. You stopped waiting. That says nothing about whether someone at the shop is still preparing your order.

The buyer needs a truthful status as well as a fast page. An immediate “payment failed” can encourage another purchase while the original payment succeeds. “Checking payment” costs more work for the service, because someone must now resolve the uncertainty. It can be the only honest answer.

"Checking payment" is a real state that the system has to store and later finish. Some part of the program must come back, ask the provider what happened, and then show the buyer a final answer.

## 3. Check time, intent and evidence

Ask three questions before a second attempt.

**1. Is there enough time?** The deadline is 600 ms after the click. You have used 310 ms, and you keep 70 ms for sending the answer. That leaves 220 ms. A new timeout of 250 ms does not fit. Check also what your timer includes. Waiting for a free HTTP connection, looking up the address and setting up encryption all take time. A timer can look generous for months, until a new release has to open many fresh connections.

Written as arithmetic, `600 − 310 − 70 = 220`: the deadline, minus what has passed, minus what is kept back so that an answer can still reach the buyer.

**2. Could a second attempt help?** A **transient failure** may go away soon, for example a short loss of connection. A wrong currency code will be just as wrong the second time. An overloaded service may need quiet more than it needs your repeat.

**3. Is it safe to repeat?** **Idempotent** means that doing the same intended operation twice has the same intended effect as doing it once. Reading is idempotent, even if the second read shows newer data. A plain “create a charge” is not. For such a request, HTTP’s rules let a client repeat it automatically only if it knows that the first one was never applied, or that a repeat is safe by agreement. A proxy must not repeat it automatically at all.

A light switch gives the idea. "Turn the light on" twice leaves it on, so it is idempotent. "Press the switch" twice leaves it off again. "Charge ₹900" is of the second kind: doing it twice takes ₹1,800. A **proxy** is a program that passes requests on between the caller and the server.

## 4. Two explanations for the same blank screen

**Theoretical estimate using synthetic offsets.** Use one teaching clock. The payment call begins 60 ms after the click. Its local timeout expires at 310 ms. The buyer sees identical evidence in both histories.

![Two histories. In A the request is lost before it reaches the provider, and no charge exists. In B the provider commits charge C7 at 180 milliseconds and the reply is lost. In both the caller sees only a timeout at 310.](../figures/21-01-two-histories.svg "Theoretical estimate. Cover the provider side of each picture. What is left for the caller is identical.")

In A, repeating the operation could produce the first charge. In B, an unrelated new request could produce a second charge. A timeout alone cannot select a column. A third history has the provider still working at 310 ms. A status lookup that sees no completed charge at that instant needs to account for work still in progress and delayed copies of data.

So the columns mean different things. "Repeating could produce the first charge" is exactly what you want in A. "A new request could produce a second charge" is the harm in B. The caller cannot choose between them by looking at the timeout, only by asking the provider or by using a repeat that is safe in both.

"Delayed copies of data" means that the lookup may be answered from a copy that has not yet received the newest change, as with the followers of Chapter 14. "Not found" then means "not found in this copy, at this moment".

Suppose instead that the HTTP client can prove connection setup failed before sending any request bytes and that no earlier attempt exists. That removes one source of ambiguity. It still leaves the time and load questions.

Compare a letter that never left your desk with one that you posted and heard nothing about. About the first you know that nobody received it.

## 5. Trade-offs and misconceptions

Think of a numbered claim ticket. You may hand in the same ticket twice, and the counter can see that it has already served that number. **Buyer intent** means the thing the buyer meant to do once, whatever number of requests it takes.

A provider may accept an **idempotency key**, a fixed label for one buyer intent. Both attempts to pay for order O9 carry `pay-O9`. A new purchase gets a new key, even for the same amount. You built the receiving side in Chapter 08. As the caller, check four things about the provider.

| Question | Why it matters |
| --- | --- |
| What happens if two requests with the same key arrive together? | Only one may win the right to charge |
| What happens if the key comes back with another amount? | The provider should compare a **payload fingerprint**, a short value computed from the important fields, and refuse |
| How long is the key remembered? | After that, a late repeat counts as a new charge |
| How can I look up what happened? | Your own database cannot know what happened at the provider. Comparing both records is called **reconciliation** |

In the fingerprint row, imagine that key `pay-O9` first arrives with ₹900 and later with ₹1,900. The key says "same payment" and the contents say otherwise. Refusing is safer than guessing which one the buyer meant.

- **“It timed out, so it failed” is the mistake in this incident.** A timeout is a fact about your patience.
- **A key is not a promise by itself.** Sending `pay-O9` helps only if the provider documents that it checks the key. A provider that ignores the header may charge twice.
- **Safe repeats still cost capacity.** Limit them even for reads, and let one layer decide about them. The next Lesson looks at when that layer should try again.

## 6. Knowledge Check

1. After the timeout, the application spends 35 ms checking status. How much of the 600 ms budget remains for payment work after protecting the return allowance?
2. The HTTP connection breaks after the last request byte leaves the phone. Which histories remain possible and what should support check?
3. Two identical carts belong to two deliberate purchases. Why would a fingerprint alone be a poor purchase identifier?

## 7. Micro-exercise

Sketch a third column in which the first charge finishes at 340 ms. Add a second arrival at 320 ms with the same key. Specify what the buyer can safely be told at both times and what evidence would change your answer.

## 8. Feedback and correction

Submit your timeline and answers with READY. The instructor will check the clock boundary, the provider’s evidence and whether the same intent remains identifiable across concurrent attempts and expiry.
