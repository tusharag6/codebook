---
sidebar_label: "03 · TLS and trust"
mdx:
  format: md
---

# Lesson 03 — Which server did the browser reach?

> **Chapter 02** · **Phase 1 (Learn-First Gate)** · **Estimated time**: 45 min

## 1. PulseShop incident

The catalogue moves to a new address. DNS returns the expected value and TCP connects, but the browser reports a certificate name error. The new machine can serve both the shop and the support site. Where did this request stop?

## 2. Why an open connection is insufficient

After Lesson 02 the browser has a connection: a way to move bytes. Your data still passes through equipment you do not control, such as café Wi-Fi and many routers. Three dangers:

| Danger | Example | Protection needed |
| --- | --- | --- |
| Someone reads it | Your password on public Wi-Fi | **Encryption**: scrambling so only the two ends can read |
| Someone changes it | The price altered on the way | **Integrity**: tampering is detected |
| You reached an impostor | A fake shop answers | **Authentication**: proof of who you are talking to |

Encryption alone is not enough. A perfectly scrambled conversation with a thief is still a conversation with a thief.

**Transport Layer Security (TLS)** provides all three protections. **HTTP** is the set of rules for web requests and responses. **HTTPS** is HTTP sent through a TLS-secured connection.

This Lesson follows a normal first visit: TLS version 1.3, over TCP, where only the server proves its identity.

## 3. What the browser checks

### Keys and signatures

A **key** is a long secret-like number used by the maths that protects data. Some keys come in pairs:

- The **private key** stays secret on its owner's machine.
- The **public key** can be given to anyone.

A **digital signature** is a value that only the private key holder can produce for a given message. Anyone with the matching public key can check it. So a good signature means: "the holder of that private key signed exactly this, and it has not been changed since".

### Certificates

A signature proves someone holds a key. It does not say who they are. That is the certificate's job.

A **certificate** is a signed statement: "this public key belongs to these names". Think of an ID card: it links a face to a name, and an authority stamps it.

A **certificate authority (CA)** is an organisation that signs certificates, after checking the requester controls the name.

Why trust the CA? Your browser or operating system ships with a list of CAs it already trusts. Each entry is a **trust anchor**.

A CA usually does not sign your certificate with its most precious key. It signs an **intermediate** CA, and the intermediate signs yours. That is a **chain**:

```text
trust anchor  (already on your device)
   └─ signs → intermediate certificate
                 └─ signs → certificate for shop.example.com
```

### The three checks

| Check | Question the browser asks |
| --- | --- |
| Path and policy | Does a chain of valid signatures lead to an anchor I trust? Is each certificate within its dates and allowed for this use? |
| Service identity | Does this certificate list the host name I wanted? |
| Possession | Can the server prove it holds the matching private key, right now? |

The names a certificate covers are listed in a field called **Subject Alternative Name (SAN)**.

Each check closes a different hole:

- Without the first, anyone could write their own certificate for your shop.
- Without the second, a valid certificate for any other site would do.
- Without the third, someone could copy your certificate (it is public) and present it as theirs.

The second check catches our incident type. A certificate for `support.example.com` can have a perfect chain and still be wrong for `shop.example.com`. The name checked is the one in the URL. An address or a DNS alias does not change it.

![A trust anchor stored in the browser signs an intermediate, which signs a certificate for support.example.com. The chain is valid, but the shopper asked for shop.example.com, so the name check fails.](../figures/02-03-chain.svg "Every signature in the top row is good. The certificate still belongs to a different host.")

## 4. Trace a TLS 1.3 handshake

### The idea before the messages

The two sides need a secret that only they know, while everyone can see the first messages. Each side sends a **key share**: a public value. From its own private part plus the other side's share, each calculates the same secret. An observer who saw only the two shares cannot calculate it.

The keys made from that secret are **session keys**. Both sides hold the same ones (this is called **symmetric** encryption), and they are new for each connection. The certificate's public and private pair is the other kind, **asymmetric**: two different keys with different jobs.

So there are two kinds of keys with two different jobs:

| Keys | Job | How long they live |
| --- | --- | --- |
| Certificate key pair | Prove identity | As long as the server uses the certificate |
| Session keys | Encrypt this connection's data | One connection |

### The messages in order

The **transcript** is the record of all handshake messages so far.

1. **ClientHello** (browser): "Here are the TLS versions I speak, my key share, the host I want, and the application protocols I can use."
2. **ServerHello** (server): "We will use this, and here is my key share."
3. Both sides calculate handshake keys. Everything after this is encrypted.
4. **EncryptedExtensions** (server): the chosen settings, including the application protocol.
5. **Certificate** (server): the certificate chain.
6. **CertificateVerify** (server): a signature over the transcript, made with the private key. This is the possession check.
7. **Finished** (server): proof that it has the same secrets and saw the same messages.
8. The browser checks chain, name, signature and Finished.
9. **Finished** (browser), followed by the protected HTTP request.

![TLS 1.3 handshake. The browser sends ClientHello with supported versions, a key share, the requested host and HTTP options. The server replies with ServerHello and its key share. Both sides derive handshake keys. The server sends encrypted extensions, its certificate chain, CertificateVerify and Finished. The browser checks the chain, name, signature and Finished, then sends its own Finished and the protected HTTP request.](../figures/02-03-handshake.svg "Blue messages are encrypted. The certificate itself already travels under encryption.")

Two fields in ClientHello have names you will see:

- **Server Name Indication (SNI)** carries the host name. One server address can host many sites, so it needs this to pick the right certificate.
- **Application-Layer Protocol Negotiation (ALPN)** agrees on the application protocol, such as HTTP/1.1 or HTTP/2 (Lesson 04).

### Why checking before sending matters

The request, with its login details and form data, leaves only after step 8. If a check fails, the browser stops and the request is never sent. That is why the server's log can be empty.

### Try it on your computer

In PowerShell run `curl.exe -v -o NUL https://example.com`. `curl` is a small command-line client, and `-v` makes it narrate. Look for the lines containing `Trying` (the TCP connection), `ALPN` (protocol choice) and the first line starting `< HTTP` (the response).

## 5. What the lock can and cannot tell you

### What it costs

- **One more round trip.** After TCP, a full TLS 1.3 handshake makes the browser wait about one RTT. If the two sides must negotiate again, it takes longer.
- **Returning visitors save less than you may think.** With **resumption**, the browser reuses information from an earlier visit. That saves the certificate work. It normally still waits one RTT.

### A dangerous shortcut

**Early data** lets a returning browser send a request together with its very first message, if the server allows it. That removes the wait.

The risk: an attacker who recorded those encrypted bytes can send them again, without being able to read them. This is a **replay**, and the server may carry out the request twice. PulseShop must never send a purchase as early data.

### Limits

- **Protection ends where TLS ends.** The machine that ends the TLS connection can read everything. If it passes the request on to another machine, that next connection needs its own protection.
- **The lock does not judge the shop.** It does not show that the business is honest or that your order is handled correctly. A scam site can have a valid certificate for its own name.
- **Not everything is hidden.** Observers can still see IP addresses and timing.

**Misconception: "It is encrypted, so it is safe."** Ask two questions: encrypted between which two machines, and to which verified name?

A web request starts with an operation name called a **method**. `GET` is meant for reading. What actually happens is decided by the server's code, so a badly designed `GET` can still change stored data. Lesson 04 shows the rest of the message.

## 6. Knowledge Check

1. A valid certificate covers only the DNS alias target. What name must the browser check, and why?
2. Two domains share one IP. What does SNI help the server decide, and what check still belongs to the browser?
3. A teammate wants to send `GET /cart/add?item=7` as early data, saying a `GET` only reads. Do you agree? Explain what could happen.

## 7. Micro-exercise

Mark the first failed check for three hypothetical visits (one certificate expired yesterday, a second covers only the support host, and a third matches the shop but its signer has no trusted path on this device), and name one piece of evidence to request in each case without bypassing validation.

## 8. Feedback and correction

Submit the three checks, your answers and `READY`; if you concluded "it is encrypted, so it is safe", identify who can read the data at each end and which identity the browser actually verified. Evidence for this Lesson
