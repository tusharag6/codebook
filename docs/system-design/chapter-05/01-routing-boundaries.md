---
sidebar_label: "01 · Routing boundaries"
mdx:
  format: md
---

# Lesson 01 — Who can read the request?

> **Chapter 05** · **Phase 1** · **Estimated time**: 30 min

## 1. Two paths, one address

PulseShop's images now travel through the edge cache. A shopper fetches `/products/7` and submits `/checkout` on the same encrypted HTTP/2 connection. The operations team wants to send those paths to different applications. An engineer suggests switching on a second server behind the same public IP address.

Before buying anything, point to the machine that can read the slash in `/checkout`.

## 2. Why the decision point matters

### From one server to several

So far PulseShop's requests went to one application. Once there are two programs that could answer, something must receive each request and decide where it goes.

Think of the reception desk of an office. Visitors come to one door. The receptionist sends each one to the right person. Visitors need not know who sits where.

A **reverse proxy** accepts a request on behalf of a service and forwards it to an **upstream**, the server it contacts to do the work. Even with one upstream it can own certificates or compress responses. A **load balancer** chooses where work goes among alternatives. One program can do both jobs.

It is called "reverse" because an ordinary (forward) proxy acts for the **client**, while this one acts for the **server**.

The unit of work matters. If a routing decision lasts for the entire TCP connection, sending another HTTP request on that connection need not trigger another routing decision.

## 3. What each layer knows

### Layers, as envelopes

A request travels wrapped in several layers, like a letter inside envelopes.

```text
[ IP: from and to addresses
  [ TCP: ports, sequence numbers
    [ TLS: encrypted
      [ HTTP: POST /checkout, headers, body ] ] ] ]
```

A machine can only act on what it can read. Everything inside TLS is locked without the keys (Chapter 02, Lesson 03).

At **Layer 4 (L4)**, the transport layer, a TCP balancer can use addresses and ports to assign a flow. A flow here is the traffic associated with one connection. The device might forward packets or establish a second TCP connection. With TLS passed through unchanged, the HTTP path stays encrypted until the application decrypts it.

At **Layer 7 (L7)**, the application layer, an HTTP proxy can interpret a method, a host and a path. For HTTPS it needs access to the decrypted HTTP message. **TLS termination** means this endpoint acts as the server for the client's encrypted connection. Older documents say SSL termination. TLS is the protocol to use today.

### Why TCP information is not enough

An L4 balancer sees something like this for a shopper: "a connection from `192.0.2.5` port 51000 to port 443". Nothing in that says which page is wanted. It can pick a server for the connection, and then it just carries the bytes.

An L7 proxy opens the envelopes, so it can read "`GET /products/7`" and apply rules such as "paths starting with `/products` go to the catalog". The price is more work per request, and it must hold the certificate's private key.

![One encrypted request. A Layer 4 balancer can read addresses, ports and TCP, while everything inside TLS stays locked. A Layer 7 proxy ends TLS and can also read the method, host and path.](../figures/05-01-layers.svg "The slash in /checkout sits inside the locked part. Only something that holds the TLS keys can read it.")

| | L4 balancer | L7 proxy |
| --- | --- | --- |
| Reads | Addresses, ports | Also method, host, path, headers |
| Needs the TLS keys for HTTPS | No | Yes |
| Decides once per | Connection | Request |

A **hop** is one leg of the path. The next hop is a separate decision. A proxy can establish another authenticated TLS connection to the upstream or use plaintext on an explicitly trusted link. In the first case it must check the upstream's identity. In either case, the proxy can see sensitive data. Consider log access as well as network access.

## 4. Trace two requests

![The browser has one TLS connection to an HTTP proxy that holds the TLS keys. The connection carries streams 1 and 3. The proxy sends stream 1 to the catalog application and stream 3 to the checkout application.](../figures/05-01-two-requests.svg "One connection in, two different applications out. The decision is made per request, not per connection.")

In order:

1. The browser holds one encrypted connection to the proxy and sends two requests on it.
2. The proxy removes the encryption and reads each path.
3. It sends `/products/7` to the catalog application and `/checkout` to the checkout application.
4. Each reply goes back to the request that asked for it.

A **stream** is one logical exchange inside the multiplexed HTTP/2 connection. The proxy maps the two replies back to their streams even if checkout finishes first. It may reuse existing upstream connections. The stream numbers have meaning on the client leg only.

Now move TLS termination to the applications. A pass-through device might still see some connection setup metadata, such as the host name that TLS SNI carries before encryption starts (Chapter 02, Lesson 03). A server name does not tell it which path a later stream requests.

## 5. Trade-offs and traps

A pass-through design can keep certificate keys inside the application tier. It can also leave a long-lived connection attached to one busy instance. A terminating proxy can enforce HTTP policy at one boundary, but it needs resources to process requests and a plan for its own failure, covered in Lesson 04. Measure the cost under your traffic mix before calling either option faster.

A **forwarding header** such as `X-Forwarded-For` carries a claim about the original client's address. A client can supply a false value. At a trusted boundary, define who replaces it and which senders the next hop trusts. Otherwise a log may attribute a request to the wrong client.

For example, behind a proxy the application sees every connection coming from the **proxy's** address, not the shopper's. The proxy can add `X-Forwarded-For: 192.0.2.5` to say who asked. Headers are just text, so anyone can type that line into their own request. Believe it only when it was written by a proxy you control.

## 6. Knowledge Check

1. Both paths arrive on one TCP connection with encrypted HTTP. What information is missing from an L4 routing decision?
2. What can a reverse proxy still do with only one backend? Give one added failure mode.
3. A browser shows a valid HTTPS connection to the proxy. What evidence would you seek about the proxy's connection to its upstream?

## 7. Micro-exercise

Draw the two hops for a hospital appointment lookup. Mark each place the record can be read, who holds a certificate, and one field you would exclude from access logs.

## 8. Feedback and correction

Submit your diagram and answers. Before READY, trace the reply back to the correct stream and resolve any confusion between a connection, a request and an encryption boundary.
