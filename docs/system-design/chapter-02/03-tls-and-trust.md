---
mdx:
  format: md
---

# Lesson 03 — Which server did the browser reach?

> **Chapter 02** · **Phase 1 (Learn-First Gate)** · **Estimated time**: 20 min

## 1. PulseShop incident

The catalogue moves to a new address. DNS returns the expected value and TCP connects, but the browser reports a certificate name error. The new machine can serve both the shop and the support site. Where did this request stop?

## 2. Why an open connection is insufficient

A connected socket is a way to exchange bytes. The browser needs to know who is at the other end and keep observers from reading or silently changing the data.

**Transport Layer Security (TLS)** hides content from observers through encryption, detects tampering and lets a client verify the identity of the peer at the other end. **HTTP** is the set of rules for web requests and responses. **HTTPS** carries those messages over a secured connection. Consider a normal first visit using TLS 1.3 over TCP with the server presenting a certificate. Leave out session reuse, client certificates and extra negotiation rounds.

## 3. What the browser checks

Five terms come first. Read them slowly, because the checks below use all of them.

- **Key pair.** Keys come in pairs. The **private key** stays secret. The **public key** can be shared.
- **Digital signature.** A value that only the holder of the private key can produce for a given message. Anyone with the matching public key can check it.
- **Certificate.** A signed statement that ties names, such as a host name, to a public key.
- **Certificate authority (CA).** The organisation that signs certificates. It often signs through an **intermediate**, a CA certificate that is itself signed by a more trusted one. That forms a chain.
- **Trust anchor.** The start of the chain. Your browser or operating system keeps a list of the anchors it trusts.

| Check | What the browser needs to establish |
| --- | --- |
| Path and policy | The signed chain through any intermediates leads to a locally trusted anchor and meets constraints including time validity and allowed use. |
| Service identity | The certificate covers the host the browser intended to reach. For this DNS name, check the certificate's permitted names in Subject Alternative Name. |
| Possession | The server proves it holds the matching private key by signing evidence of this specific exchange. Copying a public certificate alone is insufficient. |

Validating the chain alone leaves a gap. A certificate for `support.example.com` can have a perfectly good chain and still be wrong for `shop.example.com`. An address or DNS alias does not change the name the shopper requested.

![A trust anchor stored in the browser signs an intermediate, which signs a certificate for support.example.com. The chain is valid, but the shopper asked for shop.example.com, so the name check fails.](../figures/02-03-chain.svg "Every signature in the top row is good. The certificate still belongs to a different host.")

## 4. Trace a TLS 1.3 handshake

A **key share** is public input the peers exchange to agree on secret session keys. A **transcript** is the record of handshake messages so far. Here is the order with one successful negotiation.

![TLS 1.3 handshake. The browser sends ClientHello with supported versions, a key share, the requested host and HTTP options. The server replies with ServerHello and its key share. Both sides derive handshake keys. The server sends encrypted extensions, its certificate chain, CertificateVerify and Finished. The browser checks the chain, name, signature and Finished, then sends its own Finished and the protected HTTP request.](../figures/02-03-handshake.svg "Blue messages are encrypted. The certificate itself already travels under encryption.")

**Server Name Indication (SNI)** helps a shared endpoint select the correct site. **Application-Layer Protocol Negotiation (ALPN)** agrees on an application protocol such as HTTP/2. `CertificateVerify` supplies the server's signature. `Finished` lets the peer check the negotiated secrets and transcript agree. The encrypted application traffic uses session keys. These are symmetric, meaning both sides hold the same secret, and they are fresh for this connection. The certificate's key pair proves identity instead.

## 5. What the lock can and cannot tell you

- **It costs one more round trip.** After TCP, a full TLS 1.3 handshake makes the browser wait about one RTT. If the two sides have to negotiate again, it takes longer.
- **A returning visitor saves less than you may think.** With **resumption**, the browser reuses information from an earlier visit. That saves the certificate work. It normally still waits one RTT.
- **Early data removes the wait and adds a risk.** If the server allows it, the browser can send a request together with its first message. An attacker who recorded those encrypted bytes can send them again without reading them. This is called a **replay**, and the server may process the request twice. PulseShop must never send a purchase as early data.
- **The protection ends where TLS ends.** The machine that ends the TLS connection can read everything. If it passes the request on, that next connection needs its own check.
- **The lock does not judge the shop.** It does not show that the business is honest or that your order is handled correctly. Observers can still see IP addresses and timing.

## 6. Knowledge Check

1. A valid certificate covers only the DNS alias target. What name must the browser check, and why?
2. Two domains share one IP. What does SNI help the server decide, and what check still belongs to the browser?
3. Why would a checkout team prohibit early purchase data even when it is encrypted?

## 7. Micro-exercise

Mark the first failed check for three hypothetical visits. One certificate expired yesterday, a second covers only the support host, and a third matches the shop but its signer has no trusted path on this device. Name one piece of evidence to request in each case without bypassing validation.

## 8. Feedback and correction

Submit the three checks and `READY`. If you concluded “it is encrypted, so it is safe,” identify who can read the data at each endpoint and which identity the browser actually verified.

Evidence for this Lesson
