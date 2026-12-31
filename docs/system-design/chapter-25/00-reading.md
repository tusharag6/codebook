---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 25 — Further reading

Read one article after each Lesson and answer its question in your own words. Optional, never required for READY.

## Lesson 01 — facts that must survive

- **[Taylor Swift | The Eras Tour Onsale Explained](https://business.ticketmaster.com/press-release/taylor-swift-the-eras-tour-onsale-explained/)** — Ticketmaster, 2022. **What happened.** One ticket sale drew 3.5 billion requests, many from bots. The company estimates that 15% of interactions had problems, and some fans lost tickets they had already put in the cart. **Why it matters here.** It is one company's own account of a sale in which some promises held and others broke. **Look for** Which sentences describe an invariant, and which describe a target?
- **[Overselling: Why ecommerce sites oversell & how to prevent it](https://queue-it.com/blog/overselling/)** — Queue-it, 2025. **What happened.** A company that sells waiting rooms explains why shops sell more than they have during product drops. **Why it matters here.** It shows the business harm behind "never oversell". Remember that the author sells one of the remedies. **Look for** Which record decides in the examples, and what else was treated as if it decided?

## Lesson 02 — limits that multiply

- **[Metastability and Distributed Systems](https://brooker.co.za/blog/2021/05/24/metastable/)** — Marc Brooker, 2021. **What happened.** An engineer at AWS explains systems that stay down after the cause has gone. **Why it matters here.** A queue, a timeout and a retry form exactly the loop from this Lesson. **Look for** Why does turning everything off and on again sometimes work?
- **[Metastable Failures in the Wild](https://www.usenix.org/publications/loginonline/metastable-failures-wild)** — Lexiang Huang and others, USENIX, 2022. **What happened.** Researchers read hundreds of public incident reports and found 21 severe failures that kept themselves alive. **Why it matters here.** The pattern appears at large and small companies, so it is not one team's mistake. **Look for** What does a cache with a 90% hit rate do to the safe load of the database behind it?
- **[Avoiding insurmountable queue backlogs](https://aws.amazon.com/builders-library/avoiding-insurmountable-queue-backlogs/)** — David Yanacek, Amazon, 2019. **What happened.** Amazon describes services that seem fine until a queue fills, and then need hours to recover. **Why it matters here.** It treats the age of work as the number to watch. **Look for** Why is a queue sometimes worse than an error?

## Lesson 03 — what one part hides from the next

- **[Scaling your API with rate limiters](https://stripe.com/blog/rate-limiters)** — Stripe, 2017. **What happened.** Stripe runs several limiters and load shedders side by side, each for a different kind of trouble. **Why it matters here.** Each one refuses different requests, so its place and its rule decide who is turned away. **Look for** Which requests does the last line of defence keep, and which does it drop first?
- **[Connectivity Issues, March 20](https://discord.statuspage.io/incidents/dj3l6lw926kl)** — Discord, 2017. **What happened.** One server of an internal service lost its connection. Millions of processes tried to reconnect to the rest, and a hidden dependency spread the failure. **Why it matters here.** The two services were healthy alone. The rule between them was the problem. **Look for** Which limit did Discord add between the two services afterwards?
- **[Resiliency Planning for High-Traffic Events](https://shopify.engineering/resiliency-planning-for-high-traffic-events)** — Shopify, 2020. **What happened.** Shopify writes down, for each part, what a user should see when that part is missing. **Why it matters here.** It is the last question of section 5 turned into a table for a whole company. **Look for** What goes wrong when nobody checks such a table against the real system?

## Lesson 04 — load that does not wait

- **[Your Load Generator is Probably Lying to You - Take the Red Pill and Find Out Why](https://highscalability.com/blog/2015/10/5/your-load-generator-is-probably-lying-to-you-take-the-red-pi.html)** — High Scalability, 2015. **What happened.** The article summarises a talk by Gil Tene about test tools that skip their worst measurements. **Why it matters here.** It works through a freeze like the one in section 4, with other numbers. **Look for** What is the difference between service time and response time?
- **[Understanding workload models](https://www.artillery.io/blog/load-testing-workload-models)** — Artillery, 2023. **What happened.** The makers of a load tool argue that most real systems are neither fully open nor fully closed. **Why it matters here.** A shopper's steps wait for each other, but shoppers do not wait for strangers. **Look for** Why is a constant request rate a poor model of one person using a site?
- **[End-to-end load testing Zalando's production website](https://engineering.zalando.com/posts/2019/04/end-to-end-load-testing-zalandos-production-website.html)** — Zalando, 2019. **What happened.** Teams tested their parts alone, yet the company still needed a test of all parts together before its biggest sale. **Why it matters here.** It records real user journeys and replays them instead of hitting one address. **Look for** How did they turn analytics data into a load?

## Lesson 05 — evidence that could fail

- **[Principles of Chaos Engineering](https://principlesofchaos.org/)** — Community document, 2019. **What happened.** Practitioners of planned failure wrote down their method on one page. **Why it matters here.** Its four steps match the parts of an honest experiment. **Look for** Why must the hypothesis be about the output of the system and not about its inner parts?
- **[How we prepare Shopify for BFCM (2025)](https://shopify.engineering/bfcm-readiness-2025)** — Shopify, 2025. **What happened.** Shopify simulates its busiest weekend for months, injects faults during the load and fixes what breaks. **Why it matters here.** It combines load and faults, as your verifier does on a tiny scale. **Look for** Which limits did the tests expose, and were they where the teams had looked first?
- **[How Zalando prepares for Cyber Week](https://engineering.zalando.com/posts/2020/10/how-zalando-prepares-for-cyber-week.html)** — Zalando, 2020. **What happened.** The company moved from hoping to testing with real orders for test products in production. **Why it matters here.** It shows what evidence costs when a mistake touches customers. **Look for** How do they keep test orders apart from real ones?

## After the Tasks

These articles reveal solutions to parts of this Chapter. Open them after Milestone 12.

- **[We replaced Redis with MySQL for inventory reservations—and it scaled](https://shopify.engineering/scaling-inventory-reservations)** — Shopify, 2026. **What happened.** Reservations lived in Redis while orders lived in MySQL, and the two could disagree. Shopify moved the reservations and ran both systems side by side before the switch. **Why it matters here.** It is your hot row at a much larger size. It reveals a complete table design. **Look for** Which bottleneck was hiding behind the one they expected?
- **[Implementing Stripe-like Idempotency Keys in Postgres](https://brandur.org/idempotency-keys)** — Brandur Leach, 2017. **What happened.** The author builds a request that survives a crash between any two steps, including a call to an outside payment service. **Why it matters here.** It reveals one way to organise Milestones 10 and 12. **Look for** What does the author save between two outside calls?
- **[TBBD Throwback: The Big Billion Day 2015!](https://stories.flipkart.com/tbbd-throwback-the-big-billion-day-2015/)** — Flipkart, 2022. **What happened.** Flipkart looks back on a sale after a difficult earlier one, with separate work on browsing and on orders. **Why it matters here.** It reveals how a large shop handles stock numbers and order intake under load. **Look for** How did they deal with taking more or fewer orders than they had units?
- **[Double Eleven Technology Series: Flash Sales Optimization on PostgreSQL](https://www.alibabacloud.com/blog/double-eleven-technology-series-flash-sales-optimization-on-postgresql_594096)** — Alibaba Cloud, 2018. **What happened.** An engineer compares ways to let thousands of buyers change one row. **Why it matters here.** It reveals database techniques for your hot row. Its figures are the author's and depend on the machine. **Look for** What do the losing buyers do while the winner holds the row?
