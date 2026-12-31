---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 01 — Further reading

Read one article after each Lesson and answer its question in your own words. Optional, never required for READY.

## Lesson 01 — performance, scaling and queues

- **[Stack Overflow: The Architecture - 2016 Edition](https://nickcraver.com/blog/2016/02/17/stack-overflow-the-architecture-2016-edition/)** — Nick Craver, 2016. **What happened.** Stack Overflow served about 209 million HTTP requests a day from 11 web servers. By accident, the team learned that one web server could carry the load. **Why it matters here.** Fast requests changed how many machines the site needed. **Look for** Why does the team keep more web servers than the load requires?
- **[The growing pains of database architecture](https://www.figma.com/blog/how-figma-scaled-to-multiple-databases/)** — Figma, 2023. **What happened.** Figma ran on one large database that passed 65% CPU at peak. A bigger machine bought time, and then the team had to spread the work. **Why it matters here.** It shows the order in which vertical and horizontal scaling ran out for one company. **Look for** What changed for users as the database got closer to its limit?
- **[Performance Under Load](https://netflixtechblog.medium.com/performance-under-load-3e6fa9a60581)** — Netflix, 2018. **What happened.** Fixed limits on simultaneous requests went stale whenever Netflix changed code or scaled a service. **Why it matters here.** It connects arrival rate, waiting and latency to the queue you met in this Lesson. **Look for** Which measurement tells the system that a queue is forming?
- **[Using load shedding to avoid overload](https://aws.amazon.com/builders-library/using-load-shedding-to-avoid-overload/)** — Amazon, 2019. **What happened.** Amazon describes services that kept accepting work past their limit until almost none of it finished in time. **Why it matters here.** Throughput and useful throughput separate once clients stop waiting. **Look for** What is the difference between throughput and goodput?

## Lesson 02 — percentiles and the tail

- **[Why Discord is switching from Go to Rust](https://discord.com/blog/why-discord-is-switching-from-go-to-rust)** — Discord, 2020. **What happened.** One Discord service was fast most of the time but showed a latency spike about every two minutes. **Why it matters here.** The average looked fine while the slow requests followed a pattern. **Look for** What ran every two minutes even when little garbage existed?
- **[The story of one latency spike](https://blog.cloudflare.com/the-story-of-one-latency-spike/)** — Cloudflare, 2015. **What happened.** A customer saw rare requests that took around 30 seconds, while the usual graphs looked normal. Engineers followed the delay down into the kernel. **Why it matters here.** A rare slow request can be real even when a dashboard hides it. **Look for** How did they reproduce something so rare?
- **[Everything You Know About Latency Is Wrong](https://bravenewgeek.com/everything-you-know-about-latency-is-wrong/)** — Brave New Geek, 2015. **What happened.** The author summarises a talk on how load tests hide the worst waits and why averaging percentiles gives a meaningless number. **Why it matters here.** Both mistakes appear in this Lesson. **Look for** What does a stalled load generator fail to record?
- **[Amazon's Dynamo](https://www.allthingsdistributed.com/2007/10/amazons_dynamo.html)** — Amazon, 2007. **What happened.** Rendering one Amazon page could call more than 150 services. The company set service targets at the 99.9th percentile instead of the average. **Why it matters here.** It is a real reason to care about one request in a thousand. **Look for** Which customers would an average leave out?

## Lesson 03 — estimates you can challenge

- **[Bringing Pokémon GO to life on Google Cloud](https://cloud.google.com/blog/products/containers-kubernetes/bringing-pokemon-go-to-life-on-google-cloud)** — Google Cloud, 2016. **What happened.** The team planned for a target load and a worst case near five times that. Real traffic reached about fifty times the target. **Why it matters here.** The arithmetic can be right while one input is wrong. **Look for** How soon after launch did traffic pass the worst case?
- **[Slack's Outage on January 4th 2021](https://slack.engineering/slacks-outage-on-january-4th-2021/)** — Slack, 2021. **What happened.** On the first working day of the year, clients returned with cold caches and pulled more data than usual. A shared network layer did not grow fast enough. **Why it matters here.** Traffic per user can change even when the user count does not. **Look for** Why did automatic scaling first remove web servers?
- **[Summary of the Amazon Kinesis Event in the Northern Virginia (US-EAST-1) Region](https://aws.amazon.com/message/11201/)** — AWS, 2020. **What happened.** Adding servers pushed every server in the fleet past an operating system thread limit, because each server kept threads for all its peers. **Why it matters here.** A capacity estimate needs every resource that grows with fleet size, not only requests per second. **Look for** Which change was the trigger, and why did restarting take so long?

## After the Tasks

- **[Capacity Planning at Scale](https://shopify.engineering/capacity-planning-shopify)** — Shopify, 2020. **What happened.** Shopify plans for its busiest sale weekend with forecasts, history and a safety margin, then tests the plan. **Why it matters here.** Read it after the forecast Task because it lays out a full planning method. **Look for** Which of its inputs did your forecast leave out?
- **[How we prepare Shopify for BFCM](https://shopify.engineering/bfcm-readiness-2025)** — Shopify, 2025. **What happened.** Shopify's edge handled a peak of 284 million requests per minute in 2024. The team load tests above the previous year's peak. **Why it matters here.** It shows how a forecast is checked against a measured limit. **Look for** What did the load tests find before customers did?
- **[How Figma's databases team lived to tell the scale](https://www.figma.com/blog/how-figmas-databases-team-lived-to-tell-the-scale/)** — Figma, 2024. **What happened.** Figma used load tests and past growth to work out how long each part of its database had left. **Why it matters here.** Compare its runway with the date your forecast reaches its limit. **Look for** Which limits mattered besides CPU?
- **[Managing Load](https://sre.google/workbook/managing-load/)** — Google, undated. **What happened.** A chapter of Google's reliability workbook covers load balancing, autoscaling and shedding, with Pokémon GO as one case. **Why it matters here.** Read it after the Tasks to see what teams do when the estimate is wrong. **Look for** How can load balancing and autoscaling work against each other?
