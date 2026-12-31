---
sidebar_label: "04 · HTTP versions"
mdx:
  format: md
---

# Lesson 04 — Why an image can delay a stylesheet

> **Chapter 02** · **Phase 1 (Learn-First Gate)** · **Estimated time**: 45 min

## 1. PulseShop incident

The sale page needs a small stylesheet and a large product image. Over a slow link, work on the image appears to stall the stylesheet. A teammate suggests a blanket switch to HTTP/3. What would that change?

A **stylesheet** is the file that says how a page looks: colours, sizes, layout. Without it the browser may not show the page properly, so a small file can hold up everything.

## 2. Separate the request from its transport

### Where you are now

| Step | Lesson | Result |
| --- | --- | --- |
| DNS | 01 | An IP address |
| TCP | 02 | A connection that moves bytes in order |
| TLS | 03 | That connection is private and the server is verified |
| HTTP | This one | The actual question and answer |

**HTTP** says how a client asks for a **resource** (a thing with a URL) and how the server reports the result.

### A request

```http
GET /p/7?size=M HTTP/1.1
Host: shop.example.com
Accept: text/html
```

| Line or part | Meaning |
| --- | --- |
| `GET` | The **method**: what you intend. `GET` asks to read. `POST` hands data to the server to process, such as placing an order. |
| `/p/7?size=M` | The **target**: path and query from the URL |
| `HTTP/1.1` | The version |
| `Host:` | Which site, since one server may hold many |
| `Accept:` | The format the client would like |

The lines after the first are **headers**: extra facts about the message, written as `Name: value`.

### A response

```http
HTTP/1.1 200 OK
Content-Type: text/html

<h1>Product 7</h1>
```

`Content-Type: text/html` tells the browser that the body is a web page. The first line carries a **status code**, a three-digit summary. After the headers and an empty line comes the **body**: the content itself. What you receive is a **representation**, one particular form of the resource, such as English HTML.

| Code | First digit means | Example |
| --- | --- | --- |
| `200 OK` | 2: it worked | The product page |
| `404 Not Found` | 4: a problem with the request | No such product |
| `503 Service Unavailable` | 5: a problem on the serving side | The service cannot handle it now |

A useful clue: if one of these arrives over the network over HTTPS, a secure connection reached something that speaks HTTP. That may be an in-between server, such as a cache or proxy, rather than the shop itself. The response alone does not say whether DNS was looked up this time, or whether TCP or QUIC (section 3) carried it.

## 3. Which work shares a queue?

**Head-of-line blocking** means an unfinished item at the front holds up the items behind it. Like one slow customer at a single checkout counter.

There are two places a queue can form: in HTTP (order of responses) and in the transport (order of bytes). Keep them separate.

### HTTP/1.1: one at a time

The connection can stay open and be reused. But responses come back in the order the requests were sent, so a slow first response holds up the next. Sending a second request before the first reply arrives is called **pipelining**. Browsers generally avoid pipelining and open several connections instead.

```text
one connection:  [ image............................ ][ css ]
```

### HTTP/2: share one connection

HTTP/2 cuts messages into small chunks called **frames**. Each request and its response travel on a **stream**, one exchange with its own number. Frames carrying that exchange are labelled with the number. A few control frames apply to the whole connection. Frames from different streams can be mixed on the wire. This is **multiplexing**.

```text
one connection:  [img][css][img][css][img][img][img]
```

The stylesheet no longer waits for the whole image.

One queue remains. All frames travel inside a single TCP stream. TCP does not know about HTTP streams. It sees one line of bytes, and Lesson 02 showed what a hole does: everything after it waits.

### HTTP/3: separate streams all the way down

HTTP/3 replaces TCP with **QUIC**, a transport built on top of UDP. QUIC adds back what UDP lacks (resending, ordering, congestion control) and has TLS 1.3 built in. The key difference: QUIC **knows** about streams and keeps order **within each stream**, not across all of them.

So a lost piece of the image holds up the image. Other streams may carry on. They still share bandwidth and congestion limits, and may depend on each other.

| Version | Transport | Waiting behind a slow response? | Waiting behind a lost packet? |
| --- | --- | --- | --- |
| HTTP/1.1 | TCP | Yes, on that connection | Yes, on that connection |
| HTTP/2 | TCP | No, streams are mixed | Yes, all streams on it |
| HTTP/3 | QUIC over UDP | No | Mainly the streams that lost data |

All three keep the same meaning: methods, status codes and headers. They differ in how those are packed and sent. The readable text format above is specific to HTTP/1.1.

## 4. Compare two paths

### Add up a first visit

**Theoretical estimate** for a new HTTPS connection over TCP using HTTP/2. **Time to first byte** means: from the start until the first byte of the response arrives. Assumptions:

- DNS takes 18 ms in total, one RTT is 40 ms and the server works for 7 ms.
- Nothing is lost, nothing queues and no two steps overlap. The HTML already exists.
- HTTP/2's small setup messages are ignored in size and are not counted as the response. The client can send its request right after its own setup message.

| Step | Why it takes that long | Time | Running total |
| --- | --- | --- | --- |
| DNS lookup | Given | 18 ms | 18 ms |
| TCP handshake | One RTT: `SYN` out, reply back | 40 ms | 58 ms |
| TLS 1.3 handshake | One RTT: ClientHello out, server's messages back | 40 ms | 98 ms |
| Request and response | One RTT out and back | 40 ms | 138 ms |
| Server work | Given | 7 ms | 145 ms |

```text
18 + 40 + 40 + 40 + 7 = 145 ms
```

The third TCP message can travel with the first TLS data, so it adds no wait. The browser's TLS Finished and its request also go together.

![Timeline to the first byte. DNS takes 0 to 18 milliseconds, TCP 18 to 58, full TLS 1.3 58 to 98, and the request with 7 milliseconds of server work 98 to 145. On an open connection only the last 47 milliseconds remain.](../figures/02-04-first-byte.svg "The narrow box at the end is the server’s 7 ms. On a new visit, setting up takes longer than the request itself.")

Now the second request on the same open connection. No name lookup, no TCP handshake, no TLS handshake:

```text
40 + 7 = 47 ms
```

So of the 145 ms, the server's own work is 7 ms. Making the server twice as fast saves 3.5 ms. Reusing a connection saves 98 ms. Neither number includes downloading the rest of the page or drawing it.

You can measure real values: run `curl.exe -s -o NUL -w "dns=%{time_namelookup} tcp=%{time_connect} tls=%{time_appconnect} firstbyte=%{time_starttransfer}\n" https://example.com`. The numbers are in **seconds**, and each is counted from the start, so subtract neighbours to get one step. Yours will differ from the model, and this command may use HTTP/1.1.

### One lost packet

Now lose one packet carrying **only** image data. The stylesheet bytes arrive intact afterwards.

- On HTTP/2, the receiver's TCP stream has a hole. The stylesheet bytes are on the machine but cannot be handed over until the image piece is resent.
- On HTTP/3, the stylesheet is its own stream, so it can be delivered now.

![The server sends image-1, image-2 and style-1. The packet with image-2 is lost. On HTTP/2 over TCP, style-1 arrives but is held behind the gap. On HTTP/3 over QUIC, style-1 is delivered to the browser at once. The image waits for the resend in both cases.](../figures/02-04-lost-packet.svg "Same loss, same arrival order. TCP sees one line of bytes, while QUIC knows that the stylesheet is a separate stream.")

One packet can hold pieces of both files. Losing that one delays both, even on HTTP/3.

## 5. What should drive a version choice?

**Misconception: "HTTP/3 is newer, so it is always faster."** It helps most with lost packets and new connections. On a clean network with a reused connection you may see little difference.

Things to weigh:

- **How the browser finds out.** A browser may learn a site offers HTTP/3 from a response header called `Alt-Svc` (for example `Alt-Svc: h3=":443"`) on an earlier response. So a first visit may use TCP.
- **Blocked UDP.** Some networks block it. Keep a TCP-based HTTPS path available, and remember a failed attempt costs time.
- **Setup is merged.** QUIC sets up transport and security together. Do not add a separate TCP handshake to an HTTP/3 estimate.
- **Other factors.** Loss rate, existing connections, device cost and server time can change the outcome.

To decide, first find where the time goes: waiting for the server, setting up connections, or recovering lost data. Each has a different fix.

## 6. Knowledge Check

1. A rich product page stalls behind a slow response on one HTTP/1.1 connection with no packet loss. Which limitation could HTTP/2 remove?
2. How can HTTP/2 still stall unrelated streams after a lost packet? Under what conditions could the same happen on HTTP/3?
3. In the example, DNS is cached but the old TCP connection has closed. Recalculate the first-byte estimate for a full TLS handshake and explain every term.

## 7. Micro-exercise

Draw one HTTPS visit to a product URL from memory, annotate the name lookup, transport, identity check, protocol negotiation and response, then cross out only the steps you can skip when a second request reuses the same connection.

## 8. Feedback and correction

Share the trace, your answers and `READY`; resolve any missing step, double-counted trip or unsupported speed claim with your instructor before opening the Type C Lab. Evidence for this Lesson
