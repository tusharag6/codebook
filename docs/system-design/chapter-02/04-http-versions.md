---
mdx:
  format: md
---

# Lesson 04 — Why an image can delay a stylesheet

> **Chapter 02** · **Phase 1 (Learn-First Gate)** · **Estimated time**: 20 min

## 1. PulseShop incident

The sale page needs a small stylesheet and a large product image. Over a slow link, work on the image appears to stall the stylesheet. A teammate suggests a blanket switch to HTTP/3. What would that change?

## 2. Separate the request from its transport

**HTTP** defines how a client asks for a resource and how a server reports an outcome. A **method** expresses intent, such as `GET` to retrieve a representation. A **representation** is a particular form of the resource, such as English HTML. **Headers** carry metadata. A **body** carries content when present. The response **status code** summarizes the outcome.

```http
GET /p/7?size=M HTTP/1.1
Host: shop.example.com
Accept: text/html
```

A `200 OK` can contain the product page. A `404 Not Found` can mean no matching product. A `503 Service Unavailable` signals a service problem. Receiving one of those HTTP responses over HTTPS means the client got past transport and TLS to an HTTP speaker, which might be an intermediary such as a cache or proxy standing in front of the service.

## 3. Which work shares a queue?

**Head-of-line blocking** means earlier unfinished work holds up later work. Separate application ordering from transport ordering.

| Version | What happens on one connection | Delay to look for |
| --- | --- | --- |
| HTTP/1.1 | TCP can stay open for several exchanges. Even if the client sends requests ahead of replies, responses arrive in request order. Browsers often use several connections instead. | A slow first response can delay the next one on that connection. |
| HTTP/2 | The endpoints label chunks called frames by stream. A stream carries one exchange. Interleaving streams is **multiplexing**. | Independent replies can make progress, but a missing part of the shared TCP stream can withhold later bytes from every stream. |
| HTTP/3 | HTTP uses QUIC, a secure transport over UDP that incorporates TLS 1.3 negotiation, congestion control and reliable ordered streams. | Loss delays data on affected streams. Other streams may progress, though they still share bandwidth, congestion limits and sometimes dependencies. |

HTTP/2 and HTTP/3 preserve the meaning of a request while changing how messages are represented on the wire. The text example above is specific to HTTP/1.1.

## 4. Compare two paths

**Theoretical estimate** for an ordinary new HTTPS connection over TCP using HTTP/2. These are the assumptions:

- DNS takes 18 ms in total, one RTT is 40 ms and the server works for 7 ms.
- Nothing is lost, nothing queues and no two steps overlap. The HTML already exists.
- We count until the first byte of the requested response arrives.
- Each side also sends small HTTP/2 setup messages. Ignore their size, and do not count them as the response. The client can send its request right after its own setup message, without waiting for the server's.

![Timeline to the first byte. DNS takes 0 to 18 milliseconds, TCP 18 to 58, full TLS 1.3 58 to 98, and the request with 7 milliseconds of server work 98 to 145. On an open connection only the last 47 milliseconds remain.](../figures/02-04-first-byte.svg "The narrow box at the end is the server’s 7 ms. On a new visit, setting up takes longer than the request itself.")

The last TCP ACK can travel with the first TLS data. The client's TLS Finished and HTTP data can follow one another without waiting another RTT. On an already-open eligible connection the model needs just the final 47 ms. Neither estimate includes transfer of the whole page or rendering.

Now consider losing one packet carrying **only** image data, with the stylesheet bytes arriving intact later. On HTTP/2, the receiver's TCP stream has a gap. On HTTP/3, separate streams let the stylesheet advance if its own dependencies are available. A packet containing parts of both streams can still delay both.

![The server sends image-1, image-2 and style-1. The packet with image-2 is lost. On HTTP/2 over TCP, style-1 arrives but is held behind the gap. On HTTP/3 over QUIC, style-1 is delivered to the browser at once. The image waits for the resend in both cases.](../figures/02-04-lost-packet.svg "Same loss, same arrival order. TCP sees one line of bytes, while QUIC knows that the stylesheet is a separate stream.")

## 5. What should drive a version choice?

A browser may learn HTTP/3 availability from an earlier response advertising an alternative service (`Alt-Svc`). A network may block UDP. Keep a TCP-based HTTPS path available and consider the cost of an unsuccessful attempt. QUIC integrates secure setup with transport establishment, so adding a separate TCP handshake to its budget double-counts work. Loss rate, existing connections, device cost and server time can change the outcome.

## 6. Knowledge Check

1. A rich product page stalls behind a slow response on one HTTP/1.1 connection with no packet loss. Which limitation could HTTP/2 remove?
2. How can HTTP/2 still stall unrelated streams after a lost packet? Under what conditions could the same happen on HTTP/3?
3. In the example, DNS is cached but the old TCP connection has closed. Recalculate the first-byte estimate for a full TLS handshake and explain every term.

## 7. Micro-exercise

Draw one HTTPS visit to a product URL from memory. Annotate the name lookup, transport, identity check, protocol negotiation and response. Cross out only the steps you can skip when a second request reuses the same connection.

## 8. Feedback and correction

Share the trace and `READY`. Resolve any missing dependency, double-counted trip or unsupported speed claim with your instructor before opening the Type C Lab.

Evidence for this Lesson
