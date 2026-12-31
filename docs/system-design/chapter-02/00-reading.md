---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 02 — Further reading

Read one article after each Lesson and answer its question in your own words. Optional, never required for READY.

## Lesson 01 — names, addresses and cached answers

- **[The Case of the Recursive Resolvers](https://slack.engineering/what-happened-during-slacks-dnssec-rollout/)** — Slack, 2021. **What happened.** Slack rolled back a DNS security change, but resolvers had cached a record that stayed valid for 24 hours. A small share of users could not reach Slack while it aged out. **Why it matters here.** Fixing the source does not erase copies that are already out there. **Look for** Who controlled the lifetime of the record that caused the wait?
- **[More details about the October 4 outage](https://engineering.fb.com/2021/10/05/networking-traffic/outage-details/)** — Meta, 2021. **What happened.** A maintenance command took down Facebook's backbone. Its DNS sites then stopped announcing themselves, so nobody could look up the company's names. **Why it matters here.** A name lookup can fail even when the DNS servers themselves are running. **Look for** Why did the DNS sites withdraw on purpose?
- **[1.1.1.1 lookup failures on October 4, 2023](https://blog.cloudflare.com/1-1-1-1-lookup-failures-on-october-4th-2023/)** — Cloudflare, 2023. **What happened.** Some resolvers kept using an old copy of the root zone. When its signatures expired, lookups began to fail. **Why it matters here.** A cached copy can look fine for days before it breaks. **Look for** Why did nothing go wrong on the day the copy stopped updating?
- **[The secret life of DNS packets: investigating complex networks](https://stripe.com/blog/secret-life-of-dns)** — Stripe, 2019. **What happened.** Stripe saw short bursts of failed lookups every hour and traced them through several DNS servers. **Why it matters here.** It follows one question through each cache and forwarder, as you do in this Lesson. **Look for** Which hourly job produced the extra lookups?

## Lesson 02 — what TCP and UDP promise

- **[How Discord Handles Two and Half Million Concurrent Voice Users using WebRTC](https://discord.com/blog/how-discord-handles-two-and-half-million-concurrent-voice-users-using-webrtc)** — Discord, 2018. **What happened.** Discord built its voice service on UDP and removed steps that its own clients did not need. **Why it matters here.** Live speech loses value while it waits for a resend. **Look for** Which data still travels over a reliable connection?
- **[When TCP sockets refuse to die](https://blog.cloudflare.com/when-tcp-sockets-refuse-to-die/)** — Cloudflare, 2019. **What happened.** Cloudflare found connections that stayed open long after the other side had vanished, and tested which settings close them. **Why it matters here.** TCP can keep waiting for a reply far longer than your user will. **Look for** Why were keepalives alone not enough?
- **[SYN packet handling in the wild](https://blog.cloudflare.com/syn-packet-handling-in-the-wild/)** — Cloudflare, 2018. **What happened.** Cloudflare had to understand how Linux treats new connections during heavy traffic and attacks. **Why it matters here.** The handshake you drew uses two queues inside the server. **Look for** What happens to a new connection when the accept queue is full?

## Lesson 03 — certificates and trust

- **[About the Tailscale.com outage on March 7, 2024](https://tailscale.com/blog/tls-outage-20240307)** — Tailscale, 2024. **What happened.** The company's website was unavailable for about 90 minutes after a certificate expired. Its checks saw a different, valid certificate because they only connected over IPv6. **Why it matters here.** A check proves something only about the path it takes. **Look for** Why had automatic renewal stopped without anyone noticing?
- **[Post-Mortem: September 17th API Outage](https://ipinfo.io/blog/post-mortem-september-17th-api-outage)** — IPinfo, 2025. **What happened.** All HTTPS traffic failed for 2 hours and 36 minutes. Several domains shared one certificate, and a DNS change on one of them blocked renewal for all. **Why it matters here.** The names on a certificate decide what can break it. **Look for** Which validation step could no longer succeed?
- **[That Old Certificate Expired and Started an Outage. This is What Happened Next](https://shopify.engineering/that-old-certificate-expired-and-started-an-outage-this-is-what-happened-next)** — Shopify, 2022. **What happened.** An old root certificate expired. Browsers were fine, but Shopify services that used one Ruby library began to reject each other. **Why it matters here.** The client's own list of trusted roots decides whether a chain is accepted. **Look for** Why could the engineers not reproduce the error with a browser or curl?
- **[Introducing Zero Round Trip Time Resumption (0-RTT)](https://blog.cloudflare.com/introducing-0-rtt/)** — Cloudflare, 2017. **What happened.** Cloudflare added a faster way to resume secure connections and had to limit it, because early data can be replayed. **Why it matters here.** A saved round trip comes with a promise removed. **Look for** Which requests did Cloudflare allow in early data?

## Lesson 04 — sharing a connection

- **[Employing QUIC Protocol to Optimize Uber's App Performance](https://www.uber.com/blog/employing-quic-protocol/)** — Uber, 2019. **What happened.** Uber's apps performed poorly on lossy mobile networks. In its tests, QUIC cut tail latency by 10 to 30 percent compared with HTTP/2. **Why it matters here.** One lost packet can hold back responses that have nothing to do with it. **Look for** At which layer does the blocking happen with HTTP/2 over TCP?
- **[Enabling HTTP/2 for Dropbox web services: experiences and observations](https://dropbox.tech/infrastructure/enabling-http2-for-dropbox-web-services-experiences-and-observations)** — Dropbox, 2016. **What happened.** Dropbox used less incoming bandwidth after the switch, but upload-style requests became slower until its web server was updated. **Why it matters here.** A newer version helps some traffic and can hurt other traffic. **Look for** What made the incoming traffic shrink?
- **[How Facebook is bringing QUIC to billions](https://engineering.fb.com/2020/10/21/networking-traffic/how-facebook-is-bringing-quic-to-billions/)** — Meta, 2020. **What happened.** Meta moved most of its traffic to QUIC and HTTP/3. Its first tests on dynamic requests showed 6 percent fewer request errors and 20 percent lower tail latency. **Why it matters here.** It is a measured result to set beside this Lesson's trace. **Look for** Why did some parts of the app behave worse at first?

## After the Tasks

- **[Understanding how Facebook disappeared from the Internet](https://blog.cloudflare.com/october-2021-facebook-outage/)** — Cloudflare, 2021. **What happened.** Cloudflare watched the Facebook outage from outside and worked out which layer had failed. **Why it matters here.** Read it after the incident Task because it walks through a full diagnosis. **Look for** Which evidence separated a DNS failure from a routing failure?
- **[Debugging network stalls on Kubernetes](https://blog.github.com/engineering/infrastructure/debugging-network-stalls-on-kubernetes/)** — GitHub, 2019. **What happened.** Some requests between GitHub services paused for 100 milliseconds or more. The team narrowed the delay down step by step. **Why it matters here.** Read it after the incident Task because it shows a method for finding the slow layer. **Look for** Which layer did each test rule out?
- **[Summary of the Amazon DynamoDB Service Disruption in the Northern Virginia (US-EAST-1) Region](https://aws.amazon.com/message/101925/)** — AWS, 2025. **What happened.** Two automated workers raced and left an empty DNS record for a major regional endpoint. **Why it matters here.** The database was healthy, yet clients could not find it. **Look for** Why could the automation not repair the empty record itself?
