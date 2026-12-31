---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 24 — Further reading

Read one article after each Lesson and answer its question in your own words. Optional, never required for READY.

## Lesson 01 — logs, metrics, traces and request ids

- **[Tracing at Slack: Thinking in Causal Graphs](https://slack.engineering/tracing-at-slack-thinking-in-causal-graphs/)** — Slack, 2020. **What happened.** Ordinary tracing tools fitted requests between servers but not work inside mobile apps and background jobs. Slack built its own form of span. **Why it matters here.** It shows which facts one record needs before it can be joined to others. **Look for** Which fields does each of their records carry, and which one makes the graph possible?
- **[Evolving Distributed Tracing at Uber Engineering](https://www.uber.com/blog/distributed-tracing/)** — Uber, 2017. **What happened.** Uber split one large program into hundreds of services. Following one request became harder with every split. **Why it matters here.** The hard part was passing the request's identity through every service. **Look for** What must every service pass on, and why did each programming language need its own library?
- **[Why (and how) GitHub is adopting OpenTelemetry](https://github.blog/engineering/infrastructure/why-and-how-github-is-adopting-opentelemetry/)** — GitHub, 2021. **What happened.** Logs, metrics and traces came from different tools in different formats. GitHub moved to one shared standard. **Why it matters here.** A shared id only helps when all three kinds of record carry it. **Look for** What did they no longer have to rewrite when changing a tool?

## Lesson 02 — counters and cardinality

- **[How Cloudflare runs Prometheus at scale](https://blog.cloudflare.com/how-cloudflare-runs-prometheus-at-scale/)** — Cloudflare, 2023. **What happened.** Cloudflare ran 916 metrics servers with about 4.9 billion series. One new label could exhaust a server's memory and remove all visibility. **Why it matters here.** It is the PulseShop sale, with the protections that a large team added. **Look for** What happens to an application that exceeds its limit, and who decides to raise it?
- **[Cardinality is key](https://www.robustperception.io/cardinality-is-key/)** — Robust Perception, 2019. **What happened.** Teams keep asking how many labels are too many. The author answers with arithmetic. **Why it matters here.** It repeats your multiplication with more servers and histogram buckets. **Look for** Which factor in the multiplication do people usually forget?
- **[So You Want To Build An Observability Tool...](https://www.honeycomb.io/blog/so-you-want-to-build-an-observability-tool)** — Honeycomb, 2019. **What happened.** A tool vendor describes what storage must do to answer questions nobody planned. **Why it matters here.** It argues the opposite side, for keeping high-cardinality fields in events. **Look for** Which of its requirements can a counter never meet? Remember that the author sells such a tool.

## Lesson 03 — histograms and percentiles

- **[Computing accurate percentiles with DDSketch](https://www.datadoghq.com/blog/engineering/computing-accurate-percentiles-with-ddsketch/)** — Datadog, 2019. **What happened.** Customers wanted percentiles across many servers and long periods. Percentiles cannot be combined afterwards. **Why it matters here.** Their answer keeps the merging property and controls the error inside a bucket. **Look for** What stays constant from one bucket to the next?
- **[Histograms and summaries](https://prometheus.io/docs/practices/histograms/)** — Prometheus, undated. **What happened.** The guide compares two ways to report latency and shows how each goes wrong. **Why it matters here.** The 295 ms example in Section 3 comes from here. **Look for** When is an error in the percentile harmless for judging a target?

## Lesson 04 — debugging from evidence

- **[The story of one latency spike](https://blog.cloudflare.com/the-story-of-one-latency-spike/)** — Cloudflare, 2015. **What happened.** Some requests took far longer than others. The team compared network tests that differed in one step until only one part of one machine remained. **Why it matters here.** Each measurement could have proved the current guess wrong. **Look for** What did the second ping rule out that the first could not?
- **[A Terrible, Horrible, No-Good, Very Bad Day at Slack](https://slack.engineering/a-terrible-horrible-no-good-very-bad-day-at-slack/)** — Slack, 2020. **What happened.** Errors rose, and adding servers did not help. New servers were not receiving traffic because of a fault hours in the making. **Why it matters here.** The failed repair was useful evidence once the team asked why it failed. **Look for** What hid the fault until the end of the day?
- **[Incident Review: Working as Designed, But Still Failing](https://www.honeycomb.io/blog/incident-review-designed-failing)** — Honeycomb, 2022. **What happened.** Costly background work was started again every minute for days. Every part did what its author intended. **Why it matters here.** The cause was a shared assumption, not a broken line. **Look for** Which observation finally separated their explanations?
- **[Effective Troubleshooting](https://sre.google/sre-book/effective-troubleshooting/)** — Google, 2016. **What happened.** Google wrote down how experienced engineers search for causes and the traps they fall into. **Why it matters here.** It extends the loop from Section 3. **Look for** Why does the text value a test that gives a negative result?

## Lesson 05 — symptoms and alerts

- **[Minimizing on-call burnout through alerts observability](https://blog.cloudflare.com/alerts-observability/)** — Cloudflare, 2024. **What happened.** Engineers received too many alerts that needed no action. The team began to measure the alerts themselves. **Why it matters here.** Fourteen false pages is a number you can put on a chart. **Look for** What do they record about every alert, and which question can they now answer?
- **[Slack's Outage on January 4th 2021](https://slack.engineering/slacks-outage-on-january-4th-2021/)** — Slack, 2021. **What happened.** Network trouble at the start of the working year slowed Slack. The dashboards and alerts depended on the same network and disappeared too. **Why it matters here.** Section 5 warns that monitoring can fail together with the system. **Look for** What did the engineers use instead?
- **[Details of the Cloudflare outage on July 2, 2019](https://blog.cloudflare.com/details-of-the-cloudflare-outage-on-july-2-2019/)** — Cloudflare, 2019. **What happened.** One firewall rule used up every processor core that handled web traffic, across the whole network. A test that runs from outside raised the first alert three minutes after the change. **Why it matters here.** It shows symptom alerts first and the search for the cause second. **Look for** Which of their own tools could the engineers not reach at first?
- **[SLOs Are the API for Your Engineering Team](https://www.honeycomb.io/blog/slos-are-the-api-for-your-engineering-team)** — Honeycomb, 2019. **What happened.** Teams argue about which interruptions are justified. The author proposes agreeing on an objective first. **Why it matters here.** The objective is what your burn rate is measured against. **Look for** What does the team gain besides fewer pages?

## After the Tasks

Read each one only after the Task that is named. Two more articles wait at the end of the design review.

- **[How Discord Stores Trillions of Messages](https://discord.com/blog/how-discord-stores-trillions-of-messages)** — Discord, 2023. Read it after Task 2. **What happened.** Many people opened the same busy channel together, and one part of the database received nearly all reads. **Why it matters here.** Compare their repair with the one that you would choose for the mug. **Look for** Which question from the review of Task 2 does their design answer?
- **[An Update from Robinhood's Founders](https://robinhood.com/us/en/newsroom/an-update-from-robinhoods-founders/)** — Robinhood, 2020. Read it after Task 4. **What happened.** Record load caused a burst that made the system that finds servers by name fail. Trading was interrupted over two days. **Why it matters here.** The first victim was a shared dependency, not the busy service. **Look for** Which facts would you still ask for before accepting this explanation?
