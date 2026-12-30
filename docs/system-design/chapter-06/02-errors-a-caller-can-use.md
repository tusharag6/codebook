---
mdx:
  format: md
---

# Lesson 02 — An error the caller can act on

> **Chapter 06** · **Phase 1** · **Estimated time**: 20 min

## 1. PulseShop incident

The mobile app shows "Order placed!" to 212 buyers who have no order. The figure is synthetic. The API had answered status 200 with the body `{"error":"out of stock"}`. The app checked the status and never looked further. Monitoring counted 212 successes too.

## 2. Why standardise failure?

Success has one shape per operation. Failure can come from the network, the proxy, your validation, a business rule or a crash. If each one looks different, every caller writes fragile guesses. A caller needs to answer three questions quickly. Did anything happen? Should I try again? What do I tell the person in front of me?

## 3. Two layers, one story

The **status code** is the layer that generic software understands. Proxies, caches, HTTP libraries and dashboards read it without knowing your business. Codes in the 400s say the request cannot be served as sent. Codes in the 500s say the server failed or could not cope.

The body is the layer your callers' code reads. An **envelope** is one agreed wrapper used for every failure. RFC 9457 defines one called **problem details**, sent with the content type `application/problem+json`. Its standard members include `type`, an address that identifies the kind of problem, `title`, a short summary, and `status`. You may add members, and callers must ignore any they do not recognise.

Keep three audiences apart.

- **Code** branches on `type`, which never changes once published.
- **People** read `title`, which you may reword or translate. Never make a caller search the text.
- **Your support team** uses a request identifier that also appears in your logs.

Field errors need a location as well as a reason. **JSON Pointer** writes a path through a document, so `/items/1/quantity` means the quantity of the second item. Positions start at zero. Report every invalid field at once where you can. A form that reveals one mistake per attempt costs a round trip each time.

**The order of checks is part of the contract.** You cannot judge a field before you have parsed the body, and there is no point parsing a body for an address that does not exist.

![Checks in order: address known, else 404. Method allowed, else 405. Format accepted, else 415. Body parses, else 400. Fields valid, else 422. Rule satisfied, else 409.](../figures/06-02-check-order.svg "A request leaves at the first check it fails, so a caller never gets a 422 for a body that did not parse.")

This is PulseShop's order for one unauthenticated example. Real services also check identity, permission and rate, usually early. Some teams answer 400 for invalid fields instead of 422. Either can be defended. Mixing them cannot.

## 4. Reading four failures

**Illustrative trace.** A partner sends four versions of the same order.

```text
A  {"cartId":"C7","items":[     cut off      400  /problems/malformed-json
B  quantity: 0                               422  /problems/invalid-fields
                                                  errors: [{pointer:"/items/0/quantity", code:"range"}]
C  valid, but the cart changed               409  /problems/cart-changed
D  valid, server overloaded                  503  /problems/overloaded   Retry-After: 2
```

`range` means that the type is right and the value is outside its limits. Here is the complete envelope for B:

```text
422   content-type: application/problem+json
{ "type": "/problems/invalid-fields",
  "title": "Some fields are invalid",
  "status": 422,
  "requestId": "r-17",
  "errors": [{ "pointer": "/items/0/quantity", "code": "range" }] }
```

| | Did an order get created? | Sensible next step |
| --- | --- | --- |
| A, B | No, it was refused before any work | Fix the request. Repeating it unchanged cannot help. |
| C | No | Read the cart again, show the buyer, then decide. |
| D | No, if your contract promises that refusal happens before work starts | Wait at least the stated 2 seconds, then retry. |
| 500, or no reply at all | **Unknown** | Do not assume. Chapter 08 makes this case safe. |

`Retry-After` carries a whole number of seconds, zero or more, or an HTTP date. The last row is the one that costs money. A 500 may come from code that failed after the order was stored. The status tells you the server had a problem, and says nothing about how far it got.

## 5. Trade-offs and misconceptions

- **"200 plus an error field" can be a deliberate design.** Some APIs do it for every call and document it clearly. The price is that generic tools see only success, so each caller and dashboard must open the body.
- **Batches break the simple picture.** If 98 of 100 products update, neither 200 nor 422 tells the whole truth. Return a result per item and say so in the contract. An empty result for a search is a success, too.
- **Helpful is not the same as revealing.** A database message can expose table names, addresses or customer data. For a failure you did not anticipate, return a fixed title and the request identifier. Put the detail in the log.
- **404 may hide a refusal on purpose.** HTTP allows it when you do not want to disclose that something exists.
- **Errors can be stored.** A cache may keep some error responses, 404 among them. Mark failures `no-store` when a stale one would mislead.

## 6. Knowledge Check

1. A batch update answers 200, and 3 of its 100 items failed. Your alarm counts status codes only. What does it miss, and what would you count instead?
2. A partner's HTTP library repeats every failed request three times, at once and unchanged. For which rows of the trace is that useless? For which row does it hurt other callers, and what in the response should have stopped it?
3. An order request returns 500. What may the app truthfully tell the buyer, and which single piece of information should it display?

## 7. Micro-exercise

A partner uploads a delivery window that ends before it starts, for an order that has already shipped. Write the full error response for PulseShop's first refusal, including status, type, title, request identifier and the JSON Pointer of each wrong field. Then explain why you check that condition before the other one.

## 8. Feedback and correction

Send the response and answers with `READY`. The instructor will act as a program that may read only `type` and `status`, then as a tired support agent holding a request identifier. Revise anything that leaves one of them guessing.
