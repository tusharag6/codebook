---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 07 — Further reading

Pick one entry after the Lesson it belongs to and read it with the question in mind. Optional, never required for READY.

## Lesson 01 — refusing on purpose

- **[Scaling your API with rate limiters](https://stripe.com/blog/rate-limiters)** — Stripe, 2017. **What happened.** Runaway scripts and sudden spikes from single users hurt everyone else. Stripe ended up with four different protections, only two of which are rate limiters. **Why it matters here.** It separates a caller's behaviour from the server's state, as this Lesson does. **Look for** which requests Stripe drops first when all its servers are busy.
- **[A deep dive into Cloudflare's September 12, 2025 dashboard and API outage](https://blog.cloudflare.com/deep-dive-into-cloudflares-sept-12-dashboard-and-api-outage/)** — Cloudflare, 2025. **What happened.** A bug in Cloudflare's own dashboard called an internal service again and again and overloaded it. Other services needed that one to check permissions. **Why it matters here.** The caller you must limit can be your own code. **Look for** what the team limited, and why recovery made the load worse.
- **[When protections outlive their purpose: A lesson on managing defense systems at scale](https://github.blog/engineering/infrastructure/when-protections-outlive-their-purpose-a-lesson-on-managing-defense-systems-at-scale/)** — GitHub, 2026. **What happened.** Rules added in a hurry during old attacks stayed in place and began refusing ordinary visitors. **Why it matters here.** It is the case behind "limits age". **Look for** how hard it was to find out which layer had refused a request.
- **[Slack's Incident on 2-22-22](https://slack.engineering/slacks-incident-on-2-22-22/)** — Slack, 2022. **What happened.** An overloaded database slowed down everyone who started Slack. Slack limited new starts to protect people already connected, then raised the limit too quickly and had to step back. **Why it matters here.** It shows a limit as a tool during an outage. **Look for** who was protected at whose expense.

## Lesson 02 — fixed windows

- **[Rate limits for the REST API](https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api)** — GitHub documentation, undated. **What happened.** GitHub grants an hourly quota and adds secondary limits, for example on requests running at the same time. **Why it matters here.** The hourly promise is simple, and the extra rules cover what it lets through. **Look for** which response headers tell you when the quota renews.
- **[Rate limits](https://docs.slack.dev/apis/web-api/rate-limits)** — Slack documentation, undated. **What happened.** Slack sorts its API methods into tiers with a number per minute and describes bursts in words. **Why it matters here.** Compare how precisely the average and the burst are promised. **Look for** what an app must do after a 429.

## Lesson 03 — token buckets

- **[Rate Limiting GraphQL APIs by Calculating Query Complexity](https://shopify.engineering/rate-limiting-graphql-apis-calculating-query-complexity)** — Shopify, 2021. **What happened.** One GraphQL request can ask for one product or for thousands, so counting requests said little about the work. Shopify charges points for what a query asks for. **Why it matters here.** It is weighted cost in production. **Look for** what happens when a query turns out cheaper than its estimate.
- **[Fairness in multi-tenant systems](https://builder.aws.com/content/3Eupj3d2bo4fEvlzYbICMZNhQ3B/fairness-in-multi-tenant-systems)** — AWS, 2020. **What happened.** AWS explains how its services keep one customer's jump in traffic from hurting the others. **Why it matters here.** It covers bursts, unused capacity and customers who grow honestly. **Look for** when AWS lets a caller go above its quota.

## Lesson 04 — sliding windows

- **[Better Rate Limiting With Redis Sorted Sets](https://engineering.classdojo.com/2015/02/06/rolling-rate-limiter/)** — ClassDojo, 2015. **What happened.** Teachers should not get dozens of push messages at once, and several workers were sending them in parallel. **Why it matters here.** It builds the sliding log and meets the race from the next Lesson. **Look for** what happens to a sender that keeps trying while it is blocked.
- **[Introducing Advanced Rate Limiting](https://blog.cloudflare.com/advanced-rate-limiting/)** — Cloudflare, 2022. **What happened.** Mobile networks place thousands of people behind one address, so counting by address punished the innocent. Cloudflare let customers count by other parts of a request. **Why it matters here.** A precise count of the wrong key is still wrong. **Look for** which key fits a sign-in form.

## Lesson 05 — shared limits

- **[High Performance Ratelimiting at Databricks](https://www.databricks.com/blog/high-performance-ratelimiting-databricks)** — Databricks, 2025. **What happened.** Every request paid for a network call to one Redis instance, which became slow and a single point of failure. Databricks moved the counting into memory and lets servers report later. **Why it matters here.** It is the third row of the Lesson's table, with its price. **Look for** how much extra traffic the team decided to accept.
- **[Handling Overload](https://sre.google/sre-book/handling-overload/)** — Google, undated. **What happened.** Google's services serve many internal customers from thousands of machines. They collect usage centrally and tell each machine how much it may accept. **Why it matters here.** It is another answer to "where does the count live?", with the decision kept local. **Look for** what a caller does by itself once most of its requests are refused.

## After the Tasks

These three explain how to build what the Tasks ask for. Read them once your own code works.

- **[How we built rate limiting capable of scaling to millions of domains](https://blog.cloudflare.com/counting-things-a-lot-of-different-things/)** — Cloudflare, 2017. **What happened.** Cloudflare needed limits that work during large attacks with very little memory per visitor. **Why it matters here.** It uses the estimate from Lesson 04 and tests it on real traffic. **Look for** how often the estimate was wrong, and in which direction.
- **[An alternative approach to rate limiting](https://www.figma.com/blog/an-alternative-approach-to-rate-limiting/)** — Figma, 2017. **What happened.** Spammers used Figma to send unwanted invitations. The team explains the rules it considered and the mix it chose. **Why it matters here.** You can compare its token bucket with yours. **Look for** the race that appears when several servers share one bucket.
- **[How we scaled the GitHub API with a sharded, replicated rate limiter in Redis](https://github.blog/engineering/infrastructure/how-we-scaled-github-api-sharded-replicated-rate-limiter-redis/)** — GitHub, 2021. **What happened.** Counts shared a cache with other data. When it filled up, active counts were deleted and callers received a fresh quota. **Why it matters here.** It continues from your fixed window to a store with several machines. **Look for** why the renewal time shown to callers moved back and forth by a second.
