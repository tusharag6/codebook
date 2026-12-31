---
sidebar_label: "02 · One front door"
mdx:
  format: md
---

# Lesson 02 — The app that knew too many addresses

> **Chapter 19** · **Phase 1** · **Estimated time**: 25 min

## 1. PulseShop incident

PulseShop now has four services: orders, catalog, labels and reviews. The phone app calls each one at its own address. When reviews moves to a new address, old versions of the app break, and thousands of customers never update them. Then a security check finds that three services verify logins correctly. Reviews does not.

To verify a login is to check that a request really comes from the customer it claims to come from.

## 2. Why put something in front?

Two problems are mixed here. The app knows how the inside is divided, so every change inside becomes a change for customers. And each service repeats the same entrance checks, so one of them will be wrong.

An **API gateway** is a server that receives every request from outside and passes it to the right service. The outside sees one address and one set of paths. The inside can be divided and moved without telling anyone.

A **route** is a rule such as "requests whose path (the part of the address after the server name) starts with `/reviews` go to the reviews service". The gateway holds a list of such routes. Changing where a service lives means changing one line of that list, on a machine you control, and not an app on a customer's phone.

It works like the reception desk of an office building. Visitors use one entrance, show a pass once, and are sent to the right floor. The offices can swap floors without telling any visitor.

It is a close relative of the reverse proxy from Chapter 05. The proxy chose between identical copies. A gateway chooses between **different** services by path, and applies rules that belong to the entrance.

![The phone and the web app call one gateway. It checks login and limits, and routes each request to orders, catalog or reviews.](../figures/19-02-gateway.svg "The left side knows one address. Anything to the right of the gateway can move without the phone noticing.")

## 3. What belongs at the door?

Put a job at the gateway when it is the same for every service and needs no business knowledge.

**Terms in the table.** **HTTPS** is the encrypted form of web traffic, and a **certificate** is the file that proves the server's name. A **path** looks like `/orders/57`. A **login token** is a value the app sends with each request to show who is logged in.

| Job | At the gateway? | Reason |
| --- | --- | --- |
| End the HTTPS connection | yes | one place for certificates |
| Choose the service by path | yes | this is its main job |
| Check that the login token is genuine | yes | the same check for all |
| Limit requests per customer | yes | stops abuse before it costs anything inside |
| Add a request number for tracing (following one request through the services) | yes | everything inside can record the same number |
| Decide whether **this** user may see **order 58** | no | only the orders service knows who owns it |
| Calculate a discount | no | a business rule with an owner elsewhere |

The sixth row matters most. The gateway can prove who is asking. It cannot prove that the answer belongs to them. If the orders service trusts the door, any logged-in customer can read order 58 by changing the number in the address. Services must also refuse calls that did not come through the gateway, or check them as strictly.

There are two different questions. "Who are you?" is **authentication**. "May you do this?" is **authorization**. The gateway can answer the first for every service. The second often depends on data: whether this order is yours is known only to the service that holds the order.

## 4. Five requests at the door

A **synthetic example**. Customer A is logged in and has order 57. Order 58 belongs to customer B.

| Request | What the gateway does | What the service does |
| --- | --- | --- |
| order 57, without a login | refuses it | never sees it |
| order 57, from A | checks the login, picks the orders service | finds A as the owner and answers |
| order 58, from A | checks the login, picks the orders service | finds B as the owner and refuses |
| A's 200th search in a minute, with a limit of 100 | refuses it | never sees it |
| a product's reviews, after the reviews service moved | sends it to the new address | answers as before |

In the third row the gateway did its whole job, and the request was still wrong. Only the service with the data could know that. The last row repairs the broken app. One route changed at the gateway, and no customer had to update anything.

This is a common real fault, because it passes every test that uses one customer. To catch it, test with two customers and have one ask for the other's data.

### Optional: one call instead of three

About 10 minutes, and no later work needs it. Some gateways also **aggregate**. They call several services for one request and return one combined answer.

**Theoretical estimate**, with synthetic numbers. A phone needs 120 ms for one round trip (there and back) to the data center. Inside, a round trip takes 1 ms. The order screen needs three steps, and each needs the answer of the one before: the order (30 ms of work), then its products (20 ms), then the reviews of those products (40 ms).

| Path | Calculation | Total |
| --- | --- | --- |
| The phone calls three services in turn | (120 + 30) + (120 + 20) + (120 + 40) | 450 ms |
| The phone calls the gateway once | 120 + (1 + 30) + (1 + 20) + (1 + 40) | 213 ms |

**Reading the sums.** Each bracket is one step: travel time plus work time. From the phone, every step pays the long 120 ms trip. Through the gateway the long trip is paid once, and each step pays only the 1 ms trip inside the data center.

Two long trips disappear, because the steps depend on each other. If all three calls could start together, the phone would wait 120 + 40 = 160 ms with no aggregation at all.

If reviews fails, the gateway must decide. Failing the whole screen makes orders as unreliable as reviews. An answer with `"unavailable": ["reviews"]` tells the app what is missing.

To practise, write the combined answer for a "my account" screen that needs profile, open orders and reward points. Say which parts are required, which calls run at the same time, and the time limit for each within 400 ms, measured at the gateway.

## 5. Trade-offs and misconceptions

- **Everything passes through it.** If the gateway stops, all services are unreachable, even though they are healthy. Run several copies and count it in every availability estimate.
- **It attracts code.** After twenty "small" pricing rules at the gateway, no team can release without the gateway team. Then you have moved the monolith to the front door.
- **"Inside the gateway is safe."** One wrong setting or one taken-over service removes that assumption. Keep checking inside.
- **A slow service can block the door.** Give each inner call a time limit. Without one, slow reviews hold the gateway's connections until it cannot answer anyone.
- **One gateway for all, or one for each app?** A **backend for frontend**, or **BFF**, is a small gateway for one kind of app, owned by the team that builds it. A shared one avoids repeating entrance checks. Separate ones let teams move alone. Repeated login checks in many BFFs are how checks start to differ again, so keep those in shared code or in a common outer layer.
- With one application, a reverse proxy already gives you one address, HTTPS and limits. A gateway earns its place with several services or rules that differ by path.

## 6. Knowledge Check

1. The reviews service is only reachable through the gateway, and the gateway checks every login. Name one request that is still wrong to answer, and say which service must refuse it.
2. A colleague suggests checking at the gateway that a customer owns the order, by letting the gateway read the orders table. What works at first, and what gets worse over the next year?
3. The gateway waits up to 30 s for reviews. Describe, step by step, how customers who only want to see orders are affected when reviews becomes slow.

## 7. Micro-exercise

Sort these six jobs into "gateway" or "service": block a caller after 100 requests a minute, hide a review that its author deleted, renew the HTTPS certificate, refuse a refund after 30 days, add a request number, check that a cart belongs to the caller. For each, give the fact that decided it.

## 8. Feedback and correction

Send your six decisions and your answers with `READY`. The instructor will check that each decision names a fact and that the service with the data checks ownership, and ask what a caller inside the network could do without passing the door. Move any business rule you left at the gateway.
