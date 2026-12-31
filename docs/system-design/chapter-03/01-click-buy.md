---
sidebar_label: "01 · Click buy"
mdx:
  format: md
---

# Lesson 01 — Did the order go through?

> **Chapter 03** · **Phase 1** · **Estimated time**: 35 min

## 1. PulseShop incident

A buyer taps **Buy** once. The page spins, then says “Timed out.” Support can see an order. Both reports can be accurate. Your job is to locate the point where the buyer and the store can disagree.

## 2. Why trace one request?

### Who is involved

Three separate programs take part when someone buys.

| Participant | What it is | What it can see |
| --- | --- | --- |
| Browser | The program on the buyer's device | What it sent, and any reply that arrived |
| App | PulseShop's server program, which holds the shop's rules | The request, and what the database told it |
| Database | The program that stores orders and stock safely | The changes it was asked to make |

Each one knows only what has reached it. No participant sees everything. Keep that in mind: it is the whole Lesson.

### Following one attempt

Thousands of buyers use the shop at once, so the server's records (its **logs**, lines of text a program writes about what it did) are mixed together. To follow one buyer, give the request a unique label, such as `r17`, and write it on every log line about that request.

A **trace** is the story of one operation through all its steps. Each timed step in it is a **span**, with a start and an end. Spans can nest: the server's span for `r17` contains its database span, the way an hour-long meeting contains a ten-minute agenda item.

The label lets support ask what happened to **this** attempt, instead of looking at averages.

The label alone cannot prevent a duplicate. A second tap can produce a new request label for the same intended purchase.

## 3. Follow ownership across the boundary

### Words for database changes

Placing an order changes more than one thing: the order is recorded and the stock goes down. If only one of the two happened, the shop's data would be wrong.

- A **transaction** groups database changes into one unit.
- A **commit** makes all of them take effect together.
- A **rollback** throws all the pending ones away.

So there is no in-between state that others can rely on: both changes happen, or neither does.

### The path of one click

Assume one app program, one database, and an HTTPS connection over TCP. Payment and shipping are left out.

1. **Browser.** The click becomes `POST /orders`. `POST` is the HTTP method for handing data to the server to process, here "create an order". It carries a reference to the cart and proof of who is signed in.
2. **Network.** If there is no open connection, the browser finds the address with DNS, connects with TCP and secures it with TLS (Chapter 02). An open connection skips all three. DNS only answers "what is the address"; the order itself never passes through it.
3. **App.** It reads the request and checks the buyer. The server checks ownership and quantities itself and takes prices from its own data. A browser can be made to send anything, so its prices are not trusted.
4. **Database.** The app borrows a **database connection** (a line to the database, more in Lesson 04), checks the cart, records the order and updates stock in one transaction. It waits for the database to confirm the commit before it claims success.
5. **Reply.** The app returns the connection and sends `201 Created`, the status for "a new thing now exists", with the order ID.
6. **Browser again.** It receives and reads the reply, then draws the confirmation. An error while drawing can hide a reply that arrived fine.

Checking stock correctly when many people buy at once is Chapter 12's topic.

### What the network does not tell you

TCP delivers bytes in order, or the connection fails. A TCP acknowledgement only says "the other computer's TCP got these bytes". It cannot say whether the app read them.

In the other direction, the app handing its reply to the network does not show that the buyer saw the receipt.

## 4. Trace one successful write with a missing reply

A **write** is an operation that changes stored data. The times below are invented, as offsets from the click on one teaching timeline.

| Offset | Evidence for r17 |
| --- | --- |
| 0 ms | Browser sends the order on an already-open connection. |
| 12 ms | App receives the request. |
| 17 ms | App asks for a database connection. |
| 57 ms | Connection granted. |
| 65 ms | Database confirms commit of order O42. |
| 67 ms | App returns the connection and starts the reply. |
| 68 ms | Network connection breaks. |
| 100 ms | Browser gives up waiting. |

### Read the table in order

- **0 → 12 ms:** the order travels to the server.
- **12 → 17 ms:** the app checks the request.
- **17 → 57 ms:** the app is **waiting** for a free database connection. No query is running yet. `57 − 17 = 40 ms`.
- **57 → 67 ms:** the app **holds** the connection. `67 − 57 = 10 ms`.
- **65 ms:** the order now exists, permanently.
- **68 ms:** the line breaks. The reply is lost on the way.
- **100 ms:** the browser gives up. It never learned about 65 ms.

The borrower's clock runs from grant to return. If someone charged all `40 + 10 = 50 ms` to "the database is slow", they would hunt for a slow query that this trace does not show. The real delay was waiting in line.

![The browser sends the order at 0 milliseconds. The app waits from 17 to 57 for a database connection. The database confirms order O42 at 65. The app starts its reply at 67, but the connection breaks at 68 before the reply arrives. The browser gives up at 100.](../figures/03-01-lost-reply.svg "The order exists and the buyer sees an error. Both are true, because only the reply was lost.")

A caution about real systems: the browser, app and database have separate clocks that may disagree. Trust a duration measured on **one** clock. Link the records by the label before you conclude anything about the gap between two machines.

## 5. Trade-offs and misconceptions

- **“Reply first, save later” is fast and dishonest.** The page says “order placed”, and then the database refuses. Waiting for the commit costs time and makes the message true.
- **“Timed out” means unknown.** It does not mean failed. The buyer needs a status such as “checking your order”, and a way to look that order up.
- **A new connection does not make a repeat safe.** An operation is **idempotent** when doing it twice has the same intended effect as doing it once. "Set the quantity to 2" is idempotent. A plain “create an order” is not: send it twice and you may get two orders. Chapter 08 shows how to make retries safe.
- **“I looked and found nothing” is weak evidence.** The place you looked may be a copy of the database that is a little behind.

## 6. Knowledge Check

1. If the trace stops after the browser sends bytes and receives a TCP acknowledgement, which two application outcomes are still possible?
2. In r17, what would change if the app's database connection broke after commit but before the database confirmation reached the app? Explain what the app could safely report.
3. A developer adds the database span to the full server duration. What might they count twice, and which timestamps would you ask for?

## 7. Micro-exercise

Draw three rows labelled browser, app and database, place the eight r17 observations on them, mark the earliest point at which each participant has evidence of a successful order (or mark it unknown), then draw the alternative where the phone loses connectivity before the request reaches the server.

## 8. Feedback and correction

Send your timeline and answers with `READY`; the instructor will check that each claim is supported by evidence visible to that participant, so if a claim depends on a missing event, revise it before moving to connection reuse.
