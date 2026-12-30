---
mdx:
  format: md
---

# Lesson 01 — Did the order go through?

> **Chapter 03** · **Phase 1** · **Estimated time**: 15 min

## 1. PulseShop incident

A buyer taps **Buy** once. The page spins, then says “Timed out.” Support can see an order. Both reports can be accurate. Your job is to locate the point where the buyer and the store can disagree.

## 2. Why trace one request?

A **trace** follows one operation through its steps. Each timed step is a **span**. Give a request a unique tracking label, such as `r17`, and carry it into the server logs. A support engineer can then ask which steps occurred for this particular attempt instead of comparing unrelated averages. Spans can nest. The server's span for `r17` includes the time spent in its database span.

The label alone cannot prevent a duplicate. A second tap can produce a new request label for the same intended purchase.

## 3. Follow ownership across the boundary

Assume one application process, one database and an HTTPS connection using TCP. The database may be on the same machine. Payment and shipping are outside this example. A **transaction** groups database changes into a unit. A successful **commit** makes those changes take effect together. A **rollback** discards pending changes.

1. The browser turns the click into `POST /orders`. `POST` is the HTTP method for submitting data to be processed, here a request to create an order. It prepares a cart reference and proof of the signed-in session. The server must still check ownership and quantities and obtain prices from trusted data.
2. On a cold connection, the browser finds an address through DNS, connects using TCP and negotiates TLS to protect the exchange. A usable existing connection can skip those setup steps. DNS is a lookup, never a relay for the checkout body. The browser then sends the prepared request on the protected connection.
3. The app reads the request and checks the buyer. For this example it borrows a database connection, verifies the cart, records the order and updates stock in one transaction. It waits for the database's confirmation before declaring success. Concurrency rules for the stock check belong to Chapter 12.
4. The app returns the usable connection, then sends `201 Created`, the status for a newly created resource, with the order ID. An HTTP response can still be lost after the commit.
5. The browser receives and parses the body. Its interface displays the confirmation. A rendering error here can hide a successfully received response.

TCP delivers an ordered stream of bytes or the connection can fail. A TCP acknowledgement reports transport progress. It cannot tell you whether the application even read the bytes. Likewise, a server finishing a write to its local socket cannot tell you that the buyer saw the receipt.

## 4. Trace one successful write with a missing reply

**Theoretical example.** These are offsets on one teaching timeline. Real machines may disagree about wall time. Use durations measured by one clock and linked request records before inferring a gap between hosts.

| Offset | Evidence for r17 |
| --- | --- |
| 0 ms | Browser sends the order on a reused connection. |
| 12 ms | App receives the request. |
| 17 ms | App asks for a database connection. |
| 57 ms | Connection granted. |
| 65 ms | Database confirms commit of order O42. |
| 67 ms | App returns the connection and starts the reply. |
| 68 ms | Network connection breaks. |
| 100 ms | Browser gives up waiting. |

The app spent **40 ms acquiring** the connection and held it for **10 ms**. The borrower's clock runs from grant to return. Charging all 50 ms to database execution would send an engineer searching for a slow query that the trace has yet to establish.

![The browser sends the order at 0 milliseconds. The app waits from 17 to 57 for a database connection. The database confirms order O42 at 65. The app starts its reply at 67, but the connection breaks at 68 before the reply arrives. The browser gives up at 100.](../figures/03-01-lost-reply.svg "The order exists and the buyer sees an error. Both are true, because only the reply was lost.")

## 5. Trade-offs and misconceptions

- **“Reply first, save later” is fast and dishonest.** The page says “order placed”, and then the database refuses. Waiting for the commit costs time and makes the message true.
- **“Timed out” means unknown.** It does not mean failed. If the confirmation never arrives, the buyer needs a status such as “checking your order”, and a way to look that order up.
- **A new connection does not make a repeat safe.** An operation is **idempotent** when doing it again has the same intended effect as doing it once. A plain “create an order” is not. Send it twice and you may get two orders. Chapter 08 shows how to make retries safe.
- **“I looked and found nothing” is weak evidence.** The place you looked may be a copy of the database that is a little behind.

## 6. Knowledge Check

1. If the trace stops after the browser sends bytes and receives a TCP acknowledgement, which two application outcomes are still possible?
2. In r17, what would change if the app's database connection broke after commit but before the database confirmation reached the app? Explain what the app could safely report.
3. A developer adds the database span to the full server duration. What might they count twice, and which timestamps would you ask for?

## 7. Micro-exercise

Draw three rows labelled browser, app and database. Place the eight r17 observations on them. Mark the earliest point at which each participant has evidence of a successful order, or mark it unknown. Then draw the alternative where the phone loses connectivity before the request reaches the server.

## 8. Feedback and correction

Send your timeline and answers with `READY`. The instructor will check that each claim is supported by evidence visible to that participant. If a claim depends on a missing event, revise it before moving to connection reuse.
