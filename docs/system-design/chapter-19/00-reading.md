---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 19 — Further reading

Read one entry after its Lesson and look for the force behind each decision. Optional, never required for READY.

## Lesson 01 — When to split

- **[Deconstructing the Monolith: Designing Software that Maximizes Developer Productivity](https://shopify.engineering/deconstructing-monolith-designing-software-maximizes-developer-productivity)** — Shopify, 2019. **What happened.** A change to shipping code could break unrelated tests, because nothing kept the parts of the application apart. **Why it matters here.** Shopify drew boundaries inside one application instead of splitting it. **Look for** Which pains came from missing boundaries, and which from having one deployment?
- **[Monolith First](https://martinfowler.com/bliki/MonolithFirst.html)** — Martin Fowler, 2015. **What happened.** The author noticed that successful microservice systems often began as a monolith, while those built as services from the start often got into trouble. **Why it matters here.** It is the short form of this Lesson's argument, with its counter-arguments. **Look for** Why is it hard to draw good lines for a new product?

## Lesson 02 — One front door

- **[Designing Edge Gateway, Uber’s API Lifecycle Management Platform](https://www.uber.com/us/en/blog/gatewayuberapi/)** — Uber, 2020. **What happened.** Uber's gateway went through three generations as hundreds of teams added features to it. **Why it matters here.** It shows a front door becoming a shared bottleneck for teams. **Look for** Which kind of code made the second generation hard to maintain?
- **[Service Architecture at SoundCloud — Part 1: Backends for Frontends](https://developers.soundcloud.com/blog/service-architecture-1/)** — SoundCloud, 2021. **What happened.** SoundCloud gave each kind of app its own gateway, starting in 2013, and later found the same logic repeated in many of them. **Why it matters here.** It weighs one door against several with real experience. **Look for** Which repeated code worried them most?

## Lesson 03 — Finding services

- **[Slack’s Incident on 2-22-22](https://slack.engineering/slacks-incident-on-2-22-22/)** — Slack, 2022. **What happened.** A routine update of the discovery agent took cache servers out of the list one after another. Their empty replacements sent the load to the database. **Why it matters here.** A change to discovery is a change to everything behind it. **Look for** Why did the same update cause no trouble the week before?
- **[RESOLVED: Current account payments may fail - Major Outage (27/10/2017)](https://community.monzo.com/t/resolved-current-account-payments-may-fail-major-outage-27-10-2017/26296/95)** — Monzo, 2017. **What happened.** The software that routes calls between the bank's services stopped receiving new addresses, and a restart made it worse. **Why it matters here.** It is this Lesson's incident at a real bank. **Look for** What did an empty service in the list do to the router?
- **[Service](https://kubernetes.io/docs/concepts/services-networking/service/)** — Kubernetes, undated. **What happened.** The manual explains how a stable name leads to instances that keep changing. **Why it matters here.** It is a widely used form of server-side discovery. **Look for** Which object holds the list of addresses?

## Lesson 04 — Failures that grow

- **[Addressing Cascading Failures](https://sre.google/sre-book/addressing-cascading-failures/)** — Google, 2016. **What happened.** Google's engineers describe how one overloaded group of servers can take the next one with it. **Why it matters here.** It contains the retry multiplication from the Lesson with other numbers. **Look for** How many attempts reach the database in their example?
- **[Summary of the Amazon Kinesis Event in the Northern Virginia (US-EAST-1) Region](https://aws.amazon.com/message/11201/)** — Amazon Web Services, 2020. **What happened.** Adding servers to one service crossed a hidden limit, and other services that depended on it failed as well. **Why it matters here.** One dependency was meant to be optional and still stopped its caller. **Look for** Why did a login service fail because of a statistics stream?
- **[Addressing GitHub’s recent availability issues](https://github.blog/news-insights/company-news/addressing-githubs-recent-availability-issues-2/)** — GitHub, 2026. **What happened.** Fast growth met parts that depended closely on each other, so local problems spread. **Why it matters here.** It lists isolation and refusing load as repairs. **Look for** Which measures protect critical traffic first?

## Lesson 05 — Lines in the wrong place

- **[Goodbye Microservices: From 100s of problem children to 1 superstar](https://www.twilio.com/en-us/blog/developers/best-practices/goodbye-microservices)** — Twilio Segment, 2018. **What happened.** More than 140 services shared libraries whose versions drifted apart, and a small team could no longer keep up. **Why it matters here.** They joined the services again and named what they gave up. **Look for** Which kind of protection against failure did they lose?
- **[Scaling up the Prime Video audio/video monitoring service and reducing costs by 90%](https://web.archive.org/web/20240104065626/https://www.primevideotech.com/video-streaming/scaling-up-the-prime-video-audio-video-monitoring-service-and-reducing-costs-by-90)** — Prime Video, 2023 (archived copy, because the original page is gone). **What happened.** Video frames travelled between separate parts, and the design hit a hard limit at about 5% of the expected load. **Why it matters here.** One process removed a boundary that moved large data for no gain. **Look for** How do they still scale after joining the parts?
- **[Introducing Domain-Oriented Microservice Architecture](https://www.uber.com/us/en/blog/microservice-architecture/)** — Uber, 2020. **What happened.** With about 2,200 services, engineers sometimes had to look through 50 of them, owned by 12 teams, to find one cause. **Why it matters here.** Uber groups services along business lines and gives each group one entrance. **Look for** What is a "domain" in their words?

## After the Tasks

These show decisions close to the ones in the Task and in CP4. Read them after your own attempt.

- **[Under Deconstruction: The State of Shopify’s Monolith](https://shopify.engineering/shopify-monolith)** — Shopify, 2020. **What happened.** Three years into the work, Shopify reports which boundaries held and which were still crossed. **Why it matters here.** It tests the plan "boundaries first" against reality. **Look for** What do they use to find code that crosses a boundary?
- **[Rebuilding Netflix Video Processing Pipeline with Microservices](https://netflixtechblog.com/rebuilding-netflix-video-processing-pipeline-with-microservices-4e5e6310e359)** — Netflix, 2024. **What happened.** A shared monolith that once worked well slowed down several teams, so Netflix split it by function. **Why it matters here.** It is a split that was forced, with the reasons stated. Read it after DE-4 too, because it shows a video pipeline. **Look for** Which coupling did they remove first?
- **[We built network isolation for 1,500 services to make Monzo more secure](https://monzo.com/blog/we-built-network-isolation-for-1-500-services)** — Monzo, 2019. **What happened.** The bank wanted each service to accept calls only from the callers it knows, across more than 9,300 connections. **Why it matters here.** The inside of a system needs checks of its own. **Look for** How did they find out who calls whom?
