---
sidebar_label: "01 · Resources and contracts"
mdx:
  format: md
---

# Lesson 01 — What may a caller rely on?

> **Chapter 06** · **Phase 1** · **Estimated time**: 35 min

## 1. PulseShop incident

PulseShop gives a gift partner three web addresses: `/getOrder?id=O42`, `/orderStuff` and `/cancelOrder?id=O42`. All of them answer `GET`. A support agent pastes the cancel address into a chat window. The chat tool fetches the link to draw a preview, and order O42 is cancelled. Nobody pressed a button.

## 2. Why agree on a contract?

A restaurant menu is a good picture. It lists what you may order, what you will get and what it costs. You do not walk into the kitchen. The cooks can change how they work, as long as the menu stays true.

An **API**, an application programming interface, is the set of operations one program offers to another. Its **contract** states what a caller may send, what comes back and what each operation promises to change. The chat tool did nothing wrong. HTTP says `GET` only reads, so software everywhere feels free to repeat it, prefetch it (fetch it before anyone clicks) or store its answer.

![A support agent pastes the cancel link into a chat. The chat tool fetches every link to draw a preview, so it sends GET cancelOrder to PulseShop, and order O42 is cancelled.](../figures/06-01-preview.svg "Every program here followed the rules, except the API that changes something on a GET.")

Once a partner's code depends on a promise, you no longer control when it changes. That makes the contract harder to replace than the code behind it.

## 3. Resources, methods and representations

### The words in one request

```text
GET /v1/orders/O42 HTTP/1.1
│   │
│   └─ the address: which thing (order O42)
└───── the method: what to do with it (read)
```

`/v1/orders` is the **collection** of all orders. `/v1/orders/O42` is one order in it. `v1` is a version label (Lesson 04).

JSON looks like this:

```json
{ "id": "O42", "status": "placed", "items": [{ "sku": "MUG-1", "quantity": 2 }] }
```

Curly braces hold an object of named fields. Square brackets hold a list. An **SKU** is the shop's code for one product.

A **resource** is a thing with an address, such as one order. The address names the thing, and the method says what you want done. The server sends back a **representation**, here a snapshot of the order written as **JSON**, a text format for objects, lists, strings, numbers, booleans and null.

Two properties of a method matter to everyone between the caller and your code. A **safe** method asks for no change. An **idempotent** method has the same intended effect whether the server receives one request or several identical copies of it.

| Method | Usual meaning | Safe | Idempotent |
| --- | --- | --- | --- |
| `GET` | Read a representation | Yes | Yes |
| `PUT` | Create or replace the whole thing at this address | No | Yes |
| `DELETE` | Remove the thing at this address | No | Yes |
| `PATCH` | Change part of it | No | Not promised |
| `POST` | Submit data for the resource to process | No | Not promised |

The table describes what the method promises. Your code must keep that promise. Idempotent also refers to the effect on the server, never to an identical reply. A first `DELETE` can answer 204, meaning success with no body, and a repeat can answer 404, meaning not found. The order is gone in both cases.

`PATCH` deserves care. Setting `giftNote` to "Hi" twice leaves the same note. Adding 1 to a quantity twice does not leave the same quantity.

**Limits of the model.** REST is an architectural style with several constraints. One of them is that responses carry links telling the caller what it can do next. Many public APIs described as REST skip that and offer resources over HTTP with sensible methods. This Chapter teaches that common subset and does not claim the full style.

### Safe and idempotent, in everyday terms

- **Safe:** looking at a shop window. Look as often as you like, nothing changes.
- **Idempotent but not safe:** setting an alarm to 07:00. It changes something, but doing it five times gives the same result as once.
- **Neither:** dropping a coin in a jar. Every time adds another coin.

This matters because networks fail, and software repeats requests. A method that promises to be harmless when repeated will be repeated.

## 4. One order, seven exchanges

**Illustrative trace.** The addresses and identifiers are invented.

```text
1  POST   /v1/orders            {cartId, items}     201  Location: /v1/orders/O42
2  GET    /v1/orders/O42                            200  {id, status:"placed", ...}
3  GET    /v1/orders?limit=20                       200  a page of orders
4  PUT    /v1/orders/O42/address  {whole address}   200  the stored address
5  PUT    /v1/orders/O42/address  same body again   200  no further effect
6  POST   /v1/orders/O42/cancellation               201  the cancellation
7  GET    /v1/orders/O42                            200  status:"cancelled"
```

Row 1 posts to the collection because the server chooses the new identifier. `Location` tells the caller where the result lives. Row 6 models an action as a thing. A cancellation has a time, a reason and perhaps a refund, so it earns an address of its own. A link preview that fetches it now reads a cancellation instead of creating one.

Look at what the request in row 1 leaves out. It carries no prices and no buyer identity in the body. The server obtains both from data it trusts. A field that the server must ignore invites somebody to believe it works.

The three-digit number in each row is the status code (Chapter 02, Lesson 04). `200` means it worked. `201` means it worked and something new exists.

## 5. Trade-offs and misconceptions

- **"Use nouns" is a means, not the goal.** The goal is that a caller can predict the effect. `POST /v1/orders/O42/cancel` is also a common choice and clearer than a vague `PATCH`. The harmful part of the incident was changing state on `GET`.
- **Strict or forgiving input?** Rejecting unknown request fields catches typing mistakes such as `quantitty` at once. It also means an old server refuses a field sent by a newer app. Ignoring them is friendlier to mixed versions and hides mistakes. PulseShop will reject them on writes that create orders. That is a judgment, and it must be written in the contract.
- **Callers should be forgiving when reading.** An app that crashes on an extra response field turns every harmless addition into an outage.
- **Deep addresses age badly.** `/customers/C1/carts/7/items/3/product` repeats relationships that can change. Prefer a short address per thing plus links or identifiers.
- **A valid shape is not permission.** A perfectly formed `GET /v1/orders/O42` from the wrong partner must still be refused. Check ownership on each request.

## 6. Knowledge Check

1. A partner asks for `GET /v1/orders/O42/resend-receipt` because it is easy to test in a browser. Name two pieces of software that could cause an unwanted email, and propose a different exchange.
2. A phone sends `PUT` with address A and gets no reply. The buyer then saves address B on a laptop. The phone now repeats its first `PUT`. The method is idempotent, so what went wrong, and which address is stored?
3. One request sends `{"quantity": 3}` to a cart line. Another sends `{"addToQuantity": 1}`. What can go wrong with each if the caller repeats it after a lost reply?

## 7. Micro-exercise

A buyer can reserve a parcel locker, move the reservation to another locker and release it. Write one row per operation with the method, the address, the success status and whether repeating it is harmless. Then name one field a caller might try to send that the server must decide for itself.

## 8. Feedback and correction

Send your answers and table with `READY`. The instructor will replay each row twice and ask what state remains. Rework any row where the method promises something your described effect does not keep.
