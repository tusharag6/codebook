---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 22 — Further reading

Choose one question after its Lesson, with all reading optional and never required for READY.

## Lesson 01 — Where a commit ends

- **[3.4. Transactions](https://www.postgresql.org/docs/current/tutorial-transactions.html)** — PostgreSQL, undated. **What happened.** The PostgreSQL database tutorial follows a bank transfer that changes two accounts. **Why it matters here.** Both changes share one decision, which gives you a baseline for comparing the two PulseShop writes. **Look for** Which guarantee prevents money disappearing if the second update fails?

- **[Designing robust and predictable APIs with idempotency](https://stripe.com/blog/idempotency)** — Stripe, 2017. **What happened.** Stripe, a payment provider, describes a request that succeeds just before its connection breaks. **Why it matters here.** The caller and the payment service can have different evidence about the first write. **Look for** What is still unknown when the caller receives no reply?

## Lesson 02 — What a vote commits you to

- **[PREPARE TRANSACTION](https://www.postgresql.org/docs/current/sql-prepare-transaction.html)** — PostgreSQL, undated. **What happened.** PostgreSQL, a relational database, supports transactions that wait for an external decision and warns about leaving them prepared. **Why it matters here.** A delay can affect other work on the same records. **Look for** Which resources remain tied up?

- **[Consensus on Transaction Commit](https://www.microsoft.com/en-us/research/publication/consensus-on-transaction-commit/)** — Jim Gray and Leslie Lamport, 2004. **What happened.** Gray and Lamport examined how transaction commit depends on a coordinator that can fail. **Why it matters here.** A participant can be ready while the final decision remains unknown. **Look for** Which failure can stop progress in classical two-phase commit?

## Lesson 03 — Who owns the next decision?

- **[Pattern: Saga](https://microservices.io/patterns/data/saga.html)** — Chris Richardson, undated. **What happened.** Richardson uses an order that needs a separate customer service to reserve credit. **Why it matters here.** The buyer can see a provisional order while another service decides. **Look for** Who decides whether to approve the order?

- **[Saga distributed transactions pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/saga)** — Microsoft Azure, undated. **What happened.** Microsoft examines how teams coordinate work across independently managed stores. **Why it matters here.** The point of no return limits recovery choices. **Look for** Which steps must eventually finish?

## Lesson 04 — When recovery stalls

- **[Refund and cancel payments](https://docs.stripe.com/refunds)** — Stripe, undated. **What happened.** Stripe, a payment provider, documents cases where a refund remains pending or fails. **Why it matters here.** A successful request may leave an obligation outstanding. **Look for** What evidence would the support team need before declaring the case resolved?

- **[Idempotent requests](https://docs.stripe.com/api/idempotent_requests)** — Stripe, undated. **What happened.** Stripe documents what happens when requests overlap or a key has expired. **Why it matters here.** The safe retry period can be shorter than a support investigation. **Look for** What happens when an old key is used after removal?

## Lesson 05 — What publication proves

- **[Consumer Acknowledgements and Publisher Confirms](https://www.rabbitmq.com/docs/confirms)** — RabbitMQ, undated. **What happened.** RabbitMQ, a message broker, describes the different assurances needed by senders and consumers during connection loss. **Why it matters here.** A publisher can receive confirmation without a buyer ever seeing the effect. **Look for** What happens when a message routes to no queue?

- **[Transactional outbox pattern](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html)** — AWS, undated. **What happened.** AWS describes failures when updating a record and notifying a second service independently. **Why it matters here.** A change stream and an explicit outbox can expose the same publication obligation. **Look for** Which ordering requirement survives a duplicate?

## After the Tasks

- **[Utilizing Amazon DynamoDB and AWS Lambda for Asynchronous Event Publication](https://engineering.zalando.com/posts/2022/02/transactional-outbox-with-aws-lambda-and-dynamodb.html)** — Zalando, 2022. **What happened.** Zalando Payments wanted to update order data without waiting on its event bus. The team used DynamoDB for storage and Lambda to run event publication code. **Why it matters here.** The article gives an implementation of the outbox idea, so compare after the relay Task. **Look for** Where can publication fall behind a successful write?

- **[Achieving reliable dual writes in distributed systems](https://engineering.razorpay.com/achieving-reliable-dual-writes-in-distributed-systems-cb9ff3b9bfc1)** — Razorpay, 2021. **What happened.** Razorpay needed reliable work across services, including HTTP calls. **Why it matters here.** The post exposes implementation choices for replay, so save it until after the Tasks. **Look for** Which effects must tolerate repeated execution?

- **[Building a serverless distributed application using a saga orchestration pattern](https://aws.amazon.com/blogs/compute/building-a-serverless-distributed-application-using-a-saga-orchestration-pattern/)** — AWS Compute Blog, 2021. **What happened.** AWS models an order touching inventory and payment services. **Why it matters here.** This walkthrough shows a saga implementation, so read after your own attempt. **Look for** Which failure in your simulator would require a separate operational procedure?
