---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 05 — Further reading

Read one article after each Lesson and answer its question in your own words. Optional, never required for READY.

## Lesson 01 — which layer can read the request

- **[GLB: GitHub's open source load balancer](https://blog.github.com/engineering/infrastructure/glb-director-open-source-load-balancer/)** — GitHub, 2018. **What happened.** GitHub put a layer that forwards packets in front of a layer that understands HTTP, so it could change servers while disturbing as few open connections as possible. **Why it matters here.** Two layers each see a different part of one request. **Look for** What does the first layer need to know to choose a server?
- **[Unimog - Cloudflare's edge load balancer](https://blog.cloudflare.com/unimog-cloudflares-edge-load-balancer/)** — Cloudflare, 2020. **What happened.** Servers inside one data center carried uneven load, so Cloudflare built its own balancer that works on packets. **Why it matters here.** It must keep a connection on one server without reading the HTTP inside it. **Look for** What happens to existing connections when a server is added?
- **[How we migrated Dropbox from Nginx to Envoy](https://dropbox.tech/infrastructure/how-we-migrated-dropbox-from-nginx-to-envoy)** — Dropbox, 2020. **What happened.** Dropbox replaced the proxy that ended its users' secure connections and compared the two in detail. **Why it matters here.** Everything that reads or adds a header at the boundary has to keep working after a change. **Look for** Which small HTTP differences broke clients?

## Lesson 02 — choosing a server

- **[Updated Network Routing for Improved Performance](https://www.heroku.com/blog/routing_performance_update/)** — Heroku, 2013. **What happened.** As Heroku added routers, each one saw only its own queue. Its routing had slowly become close to random, and customers saw long waits. **Why it matters here.** A rule that works on one router can change meaning when several run it. **Look for** Why did the metrics given to customers not show the waiting time?
- **[Rethinking Netflix's Edge Load Balancing](https://netflixtechblog.com/netflix-edge-load-balancing-695308b5548c)** — Netflix, 2018. **What happened.** Equal turns still left some servers overloaded, such as ones that had just started. **Why it matters here.** Equal request counts did not mean equal work. **Look for** Where did the information about each server's load come from?
- **[The power of two random choices](https://brooker.co.za/blog/2012/01/17/two-random.html)** — Marc Brooker, 2012. **What happened.** The author simulates several ways of choosing a server when the load information is a little old. **Why it matters here.** Everyone choosing the same "least busy" server can make it the busiest. **Look for** What happens to the best-of-all choice as the data gets older?

## Lesson 03 — health checks and failover

- **[A Terrible, Horrible, No-Good, Very Bad Day at Slack](https://slack.engineering/a-terrible-horrible-no-good-very-bad-day-at-slack/)** — Slack, 2020. **What happened.** Slack added web servers after a morning incident. The load balancer had no free slots, so its list went stale and new servers received no traffic. **Why it matters here.** A server can be healthy and still be missing from the list. **Look for** Why did the failure appear hours later and not at once?
- **[A Byzantine failure in the real world](https://blog.cloudflare.com/a-byzantine-failure-in-the-real-world/)** — Cloudflare, 2020. **What happened.** A network switch failed only partly, so machines disagreed about which others were alive. An API was degraded for over six hours. **Why it matters here.** "Up" and "down" are opinions that depend on who is asking. **Look for** Why did traffic not move to the spare switch?
- **[Implementing health checks](https://aws.amazon.com/builders-library/implementing-health-checks/)** — Amazon, 2019. **What happened.** Amazon describes checks that turned a small dependency problem into an outage by removing every server at once. **Why it matters here.** It covers the shared dependency trap in this Lesson. **Look for** What does a load balancer do when every server fails its check?

## Lesson 04 — room on the survivors

- **[October 21 post-incident analysis](https://blog.github.com/news-insights/company-news/oct21-post-incident-analysis/)** — GitHub, 2018. **What happened.** A 43-second network break moved database writes to another coast. The service was degraded for 24 hours and 11 minutes. **Why it matters here.** A fast failover can cost more than the fault that caused it. **Look for** Why could GitHub not simply switch back?
- **[Static stability using Availability Zones](https://aws.amazon.com/builders-library/static-stability-using-availability-zones/)** — Amazon, 2019. **What happened.** Amazon explains why some services keep spare servers running instead of starting them during a failure. **Why it matters here.** It is the spare-room question from this Lesson at a larger scale. **Look for** With three zones, how much extra capacity does the example keep?

## After the Tasks

- **[What's new with Robinhood, our in-house load balancing service](https://dropbox.tech/infrastructure/robinhood-in-house-load-balancing-service)** — Dropbox, 2024. **What happened.** Dropbox ran servers of different ages and speeds, so equal weights gave them unequal load. It now adjusts the weights from measured load. **Why it matters here.** Read it after the selector Tasks because it explains how weights are calculated. **Look for** Why does an overloaded fleet cost money even when users notice nothing?
- **[Migrating Millions of Concurrent Websockets to Envoy](https://slack.engineering/migrating-millions-of-concurrent-websockets-to-envoy/)** — Slack, 2021. **What happened.** Updating the list of servers meant restarting a proxy process, while old processes stayed alive to hold long connections. **Why it matters here.** Compare it with what you saw when you changed the server list in your failover lab. **Look for** What piled up on the machines after each restart?
