---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 06 — Further reading

Pick one entry after the Lesson it belongs to and read it with the question in mind. Optional, never required for READY.

## Lesson 01 — resources and contracts

- **[Stripe's payments APIs: The first 10 years](https://stripe.dev/blog/payment-api-design)** — Stripe, 2020. **What happened.** An API built around one instant card charge had to absorb bank debits and other methods that finish days later. Each addition strained the original resources until Stripe designed new ones. **Why it matters here.** It shows how the choice of resource outlives the code behind it. **Look for** what a Charge assumed about time that stopped being true.
- **[How We Design Our APIs at Slack](https://slack.engineering/how-we-design-our-apis-at-slack/)** — Slack, 2021. **What happened.** One popular method returned a connection address together with a growing pile of team data, and became slow for everyone. Slack introduced a second method that did only the one job. **Why it matters here.** A contract that answers too many questions is hard to take back. **Look for** the review steps a new API passes before anyone outside sees it.
- **[AIP-121: Resource-oriented design](https://google.aip.dev/121)** — Google, 2019. **What happened.** Google publishes the rules its teams follow so that hundreds of APIs behave alike. **Why it matters here.** It turns "use nouns" into concrete guidance about resources and standard methods. **Look for** when the guide allows an operation that is not a standard method.

## Lesson 02 — errors

- **[A story about HTTP status codes and why you should read documentation](https://blog.sentry.io/http-status-codes-and-reading-docs/)** — Sentry, 2023. **What happened.** A chat bot crashed because an API answered 200 for a user who did not exist. The endpoint looked up many users at once, so an empty list was a correct answer. **Why it matters here.** It is the batch case from this Lesson, seen from the caller's side. **Look for** which side should have changed, and why.
- **[Errors](https://docs.stripe.com/api/errors)** — Stripe documentation, undated. **What happened.** Stripe documents one error object with a type, a code and a message for every endpoint. **Why it matters here.** Compare each member with the three audiences in the Lesson. **Look for** the member your code would branch on.
- **[RFC 9457: Problem Details for HTTP APIs](https://www.rfc-editor.org/rfc/rfc9457.html)** — IETF, 2023. **What happened.** The standard exists because every API kept inventing its own error format. **Why it matters here.** It is the source of the envelope used here. **Look for** the reasons not to define a new problem type.

## Lesson 03 — paging a moving list

- **[Evolving API Pagination at Slack](https://slack.engineering/evolving-api-pagination-at-slack/)** — Slack, 2017. **What happened.** Endpoints designed for hundreds of records began returning hundreds of thousands. Slack compared paging methods and moved to opaque cursors. **Why it matters here.** It covers both failures from the opening incident. **Look for** what the opaque string lets Slack change later.
- **[Pagination with Relative Cursors](https://shopify.engineering/pagination-relative-cursors)** — Shopify, 2019. **What happened.** Partners syncing large catalogues requested very deep pages, and the slow queries used up the database connections that unrelated quick queries needed. **Why it matters here.** It gives measured evidence for the cost that the Lesson only estimates. **Look for** what goes wrong when two products share a title.
- **[We need tool support for keyset pagination](https://use-the-index-luke.com/no-offset)** — Markus Winand, 2014. **What happened.** A database author got tired of slow page queries and set out to persuade developers to stop skipping rows. **Why it matters here.** It draws what the database does with the rows you skip. **Look for** the two problems of offset that no index can remove.

## Lesson 04 — changing a contract

- **[APIs as infrastructure: future-proofing Stripe with versioning](https://stripe.com/blog/api-versioning)** — Stripe, 2017. **What happened.** Stripe kept every version since 2011 working by pinning each account to a date and translating responses backwards. **Why it matters here.** It is a detailed answer to "who pays for old versions?". **Look for** how the current code avoids knowing about old formats.
- **[API Versions](https://docs.github.com/en/rest/about-the-rest-api/api-versions)** — GitHub documentation, undated. **What happened.** GitHub's API moved to dated versions chosen by a header, and publishes how long each one is supported. **Why it matters here.** It is a real contract for ending a contract. **Look for** what GitHub counts as breaking, and what a caller gets after support has ended.

## Lesson 05 — name a thing or call a function

- **[Courier: Dropbox migration to gRPC](https://dropbox.tech/infrastructure/courier-dropbox-migration-to-grpc)** — Dropbox, 2019. **What happened.** Hundreds of internal services used a mix of home-made calls. Dropbox moved them to gRPC with shared rules for identity, deadlines and tracing. **Why it matters here.** The benefits came largely from consistent behaviour, which a speed comparison would miss. **Look for** why every call must carry a deadline.
- **[gRPC Motivation and Design Principles](https://grpc.io/blog/principles/)** — gRPC project, 2015. **What happened.** Google had connected its internal services with one home-made RPC system for years and wrote down what a public successor must do. **Why it matters here.** It names the goals behind gRPC, so you can compare them with your own. **Look for** the principles that would not matter for a call from a browser.

## Lesson 06 — when the server has the news

- **[Using Server Sent Events to Simplify Real-time Streaming at Scale](https://shopify.engineering/server-sent-events-data-streaming)** — Shopify, 2022. **What happened.** A live sales map used WebSockets plus polling, and data arrived at least 10 seconds late. The data only flowed one way, so the team switched to SSE. **Why it matters here.** It is the status page decision at a much larger scale. **Look for** the one question that ruled out WebSockets.
- **[Migrating Millions of Concurrent Websockets to Envoy](https://slack.engineering/migrating-millions-of-concurrent-websockets-to-envoy/)** — Slack, 2021. **What happened.** Changing the proxy's list of servers meant reloading it, and old processes had to linger for hours to avoid cutting live connections. **Why it matters here.** It shows what "an open connection is state" costs in operations. **Look for** what the team did to move users without disconnecting them.
- **[Instant Messaging at LinkedIn: Scaling to Hundreds of Thousands of Persistent Connections on One Machine](https://www.linkedin.com/blog/engineering/archive/instant-messaging-at-linkedin-scaling-to-hundreds-of-thousands-)** — LinkedIn, 2016. **What happened.** LinkedIn chose SSE for its first instant messages and hit one operating system limit after another as connections grew. **Why it matters here.** It links open streams to the descriptor limits from Chapter 03. **Look for** the first limit they met, and how many connections it allowed.

## After the Tasks

- **[Practical API Design at Netflix, Part 1: Using Protobuf FieldMask](https://netflixtechblog.com/practical-api-design-at-netflix-part-1-using-protobuf-fieldmask-35cfdc606518)** — Netflix, 2021. **What happened.** Callers paid for expensive response fields they never read, so Netflix let them name the fields they want. **Why it matters here.** It extends your contract from "is this allowed?" to "how much of this is needed?". **Look for** why renaming a field stops being harmless.
- **[LinkedIn Integrates Protocol Buffers With Rest.li for Improved Microservices Performance](https://www.linkedin.com/blog/engineering/infrastructure/linkedin-integrates-protocol-buffers-with-rest-li-for-improved-m)** — LinkedIn, 2023. **What happened.** JSON was a bottleneck across tens of thousands of endpoints. LinkedIn changed the message format and kept its resource-style framework. **Why it matters here.** The style of an API and its message format are separate decisions. **Look for** how clients and servers changed format without a common switch-over day.
