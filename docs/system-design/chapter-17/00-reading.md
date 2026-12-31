---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 17 — Further reading

Read one entry after its Lesson and answer the question from the article. Optional, never required for READY.

## Lesson 01 — Work that can wait

- **[High Availability by Offloading Work Into the Background](https://shopify.engineering/high-availability-background-jobs)** — Shopify, 2021. **What happened.** Slow requests to outside services and image processing can tie up an online shop, so Shopify moves such work into background jobs. **Why it matters here.** It is the same split between what a buyer waits for and what can follow. **Look for** What must the page show while the job has not finished?
- **[Scaling Slack's Job Queue](https://slack.engineering/scaling-slacks-job-queue/)** — Slack, 2017. **What happened.** Slow jobs filled the store that held the queue. Then it could not accept new jobs, and workers could not take jobs out either. **Why it matters here.** The waiting room is a system of its own with its own limits. **Look for** Why did a full queue also stop the workers that should have emptied it?
- **[How we designed Dropbox ATF: an async task framework](https://dropbox.tech/infrastructure/asynchronous-task-scheduling-at-dropbox)** — Dropbox, 2020. **What happened.** Teams at Dropbox each needed background tasks, so one group built a shared service for them. **Why it matters here.** It lists what users of such a service want to be promised. **Look for** What does it guarantee about how often a task runs?

## Lesson 02 — What an ack means

- **[Consumer Acknowledgements and Publisher Confirms](https://www.rabbitmq.com/docs/confirms)** — RabbitMQ, undated. **What happened.** The broker's manual explains when it may forget a message. **Why it matters here.** You will rely on these exact rules in Task 2. **Look for** What happens to unacknowledged messages when a channel closes?
- **[Amazon SQS visibility timeout](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-visibility-timeout.html)** — Amazon Web Services, undated. **What happened.** AWS documents how a delivered message is hidden and when it comes back. **Why it matters here.** It is a real version of the timer in this Lesson. **Look for** How can a worker ask for more time?
- **[Dynein: Building an Open-source Distributed Delayed Job Queueing System](https://medium.com/airbnb-engineering/dynein-building-a-distributed-delayed-job-queueing-system-93ab10f05f99)** — Airbnb, 2019. **What happened.** Airbnb's earlier job system did not guarantee that a job would be delivered, and it depended on a single Redis store. **Why it matters here.** It shows a company moving from at-most-once to at-least-once and what that asks of job authors. **Look for** Which older limits came from keeping every job in the memory of one machine?

## Lesson 03 — Repeats that do no harm

- **[You Cannot Have Exactly-Once Delivery](https://bravenewgeek.com/you-cannot-have-exactly-once-delivery/)** — Tyler Treat, 2015. **What happened.** An engineer grew tired of products that promise exactly-once delivery and explained the limit with letters and phone calls. **Why it matters here.** It separates delivery from its effect. **Look for** Which two things can you do in practice instead?
- **[Amazon SQS at-least-once delivery](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/standard-queues-at-least-once-delivery.html)** — Amazon Web Services, undated. **What happened.** AWS explains why a deleted message can occasionally be received again. **Why it matters here.** A repeat can come from the queue itself, without any crash of yours. **Look for** What does a server that was unavailable have to do with it?

## Lesson 04 — Jobs that never succeed

- **[Building Reliable Reprocessing and Dead Letter Queues with Apache Kafka](https://www.uber.com/us/en/blog/reliable-reprocessing/)** — Uber, 2018. **What happened.** A message that kept failing held up everything behind it in the same batch. **Why it matters here.** Uber moves failures out of the main line in stages. **Look for** Which kind of error skips the retries and goes straight to the dead letter queue?
- **[Using dead-letter queues in Amazon SQS](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-dead-letter-queues.html)** — Amazon Web Services, undated. **What happened.** AWS describes the receive limit and when a dead-letter queue is a bad idea. **Why it matters here.** It confirms that setting a job aside breaks strict order. **Look for** When does the age of a parked message start to count?

## Lesson 05 — Refusing in time

- **[Avoiding insurmountable queue backlogs](https://builder.aws.com/content/3EuRcgkTP1MI0c7zM8W6HL3WIqA/avoiding-insurmountable-queue-backlogs)** — Amazon, 2019. **What happened.** Amazon teams found that a queue can look healthy for months and then need hours to recover from a short outage. **Why it matters here.** It uses message age, not only count, to see trouble. **Look for** What do they do with old messages so that fresh ones are still on time?
- **[How Discord handles push request bursts of over a million per minute with Elixir's GenStage](https://discord.com/blog/how-discord-handles-push-request-bursts-of-over-a-million-per-minute-with-elixirs-genstage)** — Discord, 2016. **What happened.** Bursts of phone notifications arrived faster than the outside push service would take them. **Why it matters here.** Discord lets the slow end ask for work and drops the rest on purpose. **Look for** Where is the size limit, and who loses when it is reached?
- **[Queues Don't Fix Overload](https://ferd.ca/queues-don-t-fix-overload.html)** — Fred Hebert, 2014. **What happened.** The author kept seeing teams add a queue to hide a bottleneck, only to see it fail later and harder. **Why it matters here.** It is the clearest case for a limit at the entrance. **Look for** What happens after someone fixes the visible bottleneck?

## After the Tasks

These show how real systems solved parts of your Tasks. Read them after your own attempt.

- **[Delivering billions of messages exactly once](https://www.twilio.com/en-us/blog/insights/exactly-once-delivery)** — Twilio Segment, 2017. **What happened.** Phones on poor networks sent the same event again, and about 0.6% of events were duplicates within four weeks. **Why it matters here.** It reveals a full solution to recognizing repeats at scale. **Look for** For how long do they remember an event, and what happens to a later repeat?
- **[October 21 post-incident analysis](https://github.blog/news-insights/company-news/oct21-post-incident-analysis/)** — GitHub, 2018. **What happened.** GitHub paused background work during a database incident. More than five million webhook events waited, and about 200,000 had expired when processing resumed. **Why it matters here.** A paused queue still has a clock running. **Look for** Which setting threw those events away?
- **[Centrifuge](https://www.twilio.com/en-us/blog/archive/2018/introducing-centrifuge)** — Twilio Segment, 2018. **What happened.** One slow destination blocked events for all others, and one queue per customer and destination would have meant 88,000 queues. **Why it matters here.** It shows the limits of a plain queue. **Look for** Why could they not simply reorder the jobs inside the existing queue?
