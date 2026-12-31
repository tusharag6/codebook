---
sidebar_label: "06 · When the server has the news"
mdx:
  format: md
---

# Lesson 06 — When the server has the news

> **Chapter 06** · **Phase 1** · **Estimated time**: 40 min

## 1. PulseShop incident

Buyers keep the "Where is my order?" page open. It asks the server for news every 5 seconds. The graph shows 600 requests per second, and nearly every answer is "nothing new". Three engineers propose three cures: WebSockets, server-sent events and "just ask less often". Each of them would work. They differ in what you have to run afterwards.

## 2. Why is asking not enough?

You order a parcel. You could phone the shop every few minutes and ask "has it left?". Or the shop could message you when it does. Both work. They cost different things, and this Lesson is about that choice.

In every request so far the caller spoke first. That fits a checkout, because the buyer decides when it happens. Here the server knows first that a parcel has left. The page can only guess when to ask.

**Theoretical estimate.** Assume 3,000 open pages, each asking every 5 seconds. That gives 3,000 ÷ 5 = 600 requests per second. If each order changes 4 times in 30 minutes, real news arrives at 3,000 × 4 ÷ 1,800 ≈ 6.7 changes per second. About 99 of 100 answers carry nothing.

So ask: who has something to say, how often, and how late may it arrive?

## 3. Four ways to hear news

They are listed from the least to run to the most.

**Polling.** The page asks again after a fixed time. It needs nothing new. News is late by up to one interval, and most requests are wasted.

**Server-sent events**, or SSE. The browser makes one ordinary `GET`. The server keeps the response open and writes a short text event whenever something happens. News flows one way.

```text
id: 7
data: {"status":"packed"}

```

The empty line after `data` tells the browser that the event is complete. In the browser, the `EventSource` object reads this format and reconnects by itself and sends the last identifier it saw in the header `Last-Event-ID`. To replay missed events from that identifier, the server needs enough stored history; section 4 shows another way to recover. The server marks the response `Content-Type: text/event-stream`, and the browser side is short:

```ts
const events = new EventSource("/v1/orders/O42/events");
events.onmessage = (event) => console.log(event.data);
```

**WebSocket.** The connection starts as an HTTP request asking to **upgrade** to a two-way channel (addresses begin `ws://`, or encrypted `wss://`). Either side can send a message at any time. Messages are not paired up for you, so if one answers another you give both an id. Reconnecting and catching up are yours to design too.

**Webhook.** The listener is another server. It gives you an address once, and you send it a `POST` when something happens. No connection stays open. The partner's server may be down, so you must repeat the request, and the partner must recognise a repeat. It also has to check that the message really comes from you.

### What the other two look like

A WebSocket message is whatever your two programs agree on, sent either way at any time:

```text
browser → server   {"type":"typing"}
server → browser   {"type":"reply","text":"Your parcel left today."}
```

A webhook is an ordinary request that **your** server makes to the partner's:

```text
POST https://partner.example/hooks/orders
{"eventId":"evt-8","orderId":"O42","status":"shipped"}
```

The `eventId` lets the partner notice that it has had this one before. A signature header, a value computed from the message using a secret that only PulseShop and that partner share, lets the partner check who sent it and that nothing changed.

A **subscription** is one page saying "tell me about order O42". It is not the same thing as the connection that carries it.

![Four timelines with the same two news items. Polling sends many short requests and most find nothing. Server-sent events keep one response open and send each item as it happens. A WebSocket stays open and both sides send. A webhook opens no connection until there is news, then sends a POST.](../figures/06-06-four-ways.svg "The same two pieces of news, four ways. Orange dots are news. Grey dots are questions with no news in the answer.")

### The four, side by side

| Way | Who connects | Exchange stays open between updates? | Direction |
| --- | --- | --- | --- |
| Polling | Page asks server | No | Request, then answer |
| SSE | Page asks server once | Yes | Server to page |
| WebSocket | Page asks server once | Yes | Both ways |
| Webhook | Your server calls theirs | No | Your server to partner's server |

## 4. Match the news to the listener

| PulseShop need | Who speaks | Reasonable first choice |
| --- | --- | --- |
| Buyer watches order status | Server only | Slower polling, or SSE |
| Support chat with typing indicators | Both, continually | WebSocket |
| Partner is told when an order ships | Server, to another server | Webhook |

**Illustrative trace.** The status page uses SSE, and one connection drops.

```text
t=0 s     GET /v1/orders/O42/events        200, stays open
t=40 s    server: id 7, status "packed"
t=61 s    train enters a tunnel, connection lost
t=75 s    server: id 8, status "shipped"   nobody is listening
t=90 s    browser reconnects               Last-Event-ID: 7
t=90 s    server: id 8, status "shipped"   sent only because history was kept
```

Without stored history, reconnect the stream first, wait until the server confirms it is listening, and only then read the current order with a plain `GET`. In the other order, an update can slip between the two and be lost. Give each update a rising version number, so the page keeps the newest one when answers arrive out of order.

Say the current version is 8. In the wrong order, the `GET` returns 8, version 9 happens while nobody listens, then the stream connects: the page stays on 8. In the right order the stream connects first, 9 arrives on it, and if the `GET` then returns an older 8, the page ignores it because 8 is less than 9. A stream tells you sooner. The order record stays the truth.

**Where the model breaks.** The trace has one server. With several, the page may be connected to one of them while the change happens on another. The news then has to travel between your own servers first. The estimate leaves out that work.

## 5. Trade-offs and misconceptions

- **"Ask less often" is a real option.** Every 30 seconds instead of every 5 cuts 600 requests per second to 100. If buyers accept news 30 seconds late, you need no new part at all.
- **An open connection is state.** 3,000 listening pages means 3,000 live subscriptions, each held in one server's memory. With one connection each that is 3,000 connections; HTTP/2 can carry several subscriptions on one. Restarting one drops all its listeners, and they return together unless you spread their reconnects.
- **Idle connections get cut.** Proxies close quiet connections. Send a small message from time to time and set the proxy's limits deliberately. A proxy that collects a response before forwarding it (**response buffering**) also holds back events.
- **Tabs share connections.** Over HTTP/1.1 a browser opens only about six per site, so a few SSE tabs use them all. HTTP/2 raises the limit considerably.
- **News can be lost or repeated.** None of the four promises that each update is processed exactly once. Give each event an identifier, and make handling it twice harmless.
- **A webhook needs a safety net.** A partner that was down for two days has missed two days. Let it also read the list of changed orders, as in Lesson 03 (cursor pagination).

## 6. Knowledge Check

1. Assume 3,000 pages that poll every 15 seconds, with negligible network delay. How many polling requests per second is that? For SSE, how many subscriptions are there, and how many connections if each page has its own? What could HTTP/2 change, and which would you build first?
2. The status page needs one-way updates today, and someone wants WebSockets "in case we add chat". What would you pay now, and what evidence would change your mind?
3. PulseShop sends a webhook, the partner stores the news, and its answer gets lost. What does PulseShop do next, and what must the partner's code check?

## 7. Micro-exercise

A courier's phone sends its position every 10 seconds, and the buyer's map shows it. Choose a way for each of the two halves. For each, write who speaks first, what happens after 60 seconds without signal, and the simplest alternative you rejected.

## 8. Feedback and correction

Send your two choices and answers with `READY`. The instructor will cut one connection at an awkward moment and ask what the buyer sees next. Correct the design if the buyer keeps looking at an old position without knowing it.
