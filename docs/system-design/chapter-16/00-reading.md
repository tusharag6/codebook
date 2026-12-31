---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 16 — Further reading

Pick one question after each Lesson and check your answer against the linked source. Optional, never required for READY.

## Lesson 01 — A broken link

- **[October 21 post-incident analysis](https://github.blog/news-insights/company-news/oct21-post-incident-analysis/)** — GitHub, 2018. **What happened.** A network partition led to database changes and prolonged degraded service at GitHub. **Why it matters here.** The article separates the duration of lost communication from the time needed to recover. **Look for** Which writes had to be accounted for after the link returned?
- **[Please stop calling databases CP or AP](https://martin.kleppmann.com/2015/05/11/please-stop-calling-databases-cp-or-ap.html)** — Martin Kleppmann, 2015. **What happened.** Kleppmann examined what popular two-letter descriptions leave out. **Why it matters here.** It tests whether a specific operation fits the formal definitions. **Look for** What can cause a system to guarantee neither property?

## Lesson 02 — Waiting on a healthy network

- **[Problems with CAP, and Yahoo’s little known NoSQL system](https://dbmsmusings.blogspot.com/2010/04/problems-with-cap-and-yahoos-little.html)** — Daniel Abadi, 2010. **What happened.** Abadi used Yahoo’s storage design to question what CAP explains outside failures. **Why it matters here.** The second half of PACELC asks about ordinary request time. **Look for** Which trade-off remains when messages arrive reliably?
- **[Reads outside of transactions](https://cloud.google.com/spanner/docs/reads)** — Google Cloud, undated. **What happened.** Applications using Google’s distributed database Spanner can request different times for a read. **Why it matters here.** An allowed historical view changes where a request can be answered efficiently. **Look for** Which latency choices remain for applications that require a strong read?

## Lesson 03 — What one caller may see

- **[Eventually Consistent - Revisited](https://www.allthingsdistributed.com/2008/12/eventually_consistent.html)** — Werner Vogels, 2008. **What happened.** Vogels describes the different promises applications using Amazon’s services might need after an update. **Why it matters here.** You can compare two session guarantees with the same timeline. **Look for** Which promise still matters to someone who only reads?
- **[DynamoDB read consistency](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.ReadConsistency.html)** — Amazon Web Services, undated. **What happened.** DynamoDB, a managed database, supports different read options depending on which resource a caller queries. **Why it matters here.** A table and an index can give different answers to the same business question. **Look for** Where is a strongly consistent read unavailable?
- **[Consistency levels in Azure Cosmos DB](https://learn.microsoft.com/en-us/azure/cosmos-db/consistency-levels)** — Microsoft, undated. **What happened.** Microsoft’s Cosmos DB database documents how an application carries evidence of earlier writes. **Why it matters here.** Changing devices can change the session context. **Look for** What would two writers have to share to preserve that context?

## Lesson 04 — More than one region

- **[Our Journey to Multi-Region: An Introduction](https://hubspot.engineering/blog/developing-an-eu-data-center/)** — HubSpot, 2022. **What happened.** HubSpot, a maker of sales software, ran a complete second copy of its platform in Europe and gave every customer account one home. **Why it matters here.** It is the middle arrangement of the Lesson, chosen for a whole customer. **Look for** Which two weaknesses did they accept?
- **[How we build Data Residency for Atlassian Cloud](https://www.atlassian.com/blog/how-we-build/how-we-build-data-residency-for-atlassian-cloud)** — Atlassian, 2021. **What happened.** The maker of Jira moved European customers to a region near them and then had to promise where their data stays. **Why it matters here.** One page load needs many calls, so distance counts several times. **Look for** How much faster did pages become, and why was it more than one round trip?
- **[Disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html)** — Amazon Web Services, undated. **What happened.** Amazon compares four ways to prepare for the loss of a region, from backups to several active regions. **Why it matters here.** The last part names the same choices for writes. **Look for** What do "write global" and "write local" do with two changes to one record?

## Lesson 05 — Copies without a leader (optional)

- **[Dynamo](https://cassandra.apache.org/doc/latest/cassandra/architecture/dynamo.html)** — Apache Cassandra, undated. **What happened.** The documentation says which ideas Cassandra took from Amazon's paper and which it replaced. **Why it matters here.** You can check two sentences of the Lesson, the one about timestamps and the one about gossip. **Look for** What must be true about the clocks of the machines?
- **[Version Vectors are not Vector Clocks](https://haslab.wordpress.com/2011/07/08/version-vectors-are-not-vector-clocks/)** — Carlos Baquero, HASLab, 2011. **What happened.** A researcher explains why two lists that look alike answer different questions. **Why it matters here.** Many articles use one name for both. **Look for** What does each of the two put in order?

## After the Tasks

- **[Dynamo: Amazon’s Highly Available Key-value Store](https://www.allthingsdistributed.com/files/amazon-dynamo-sosp2007.pdf)** — Amazon, 2007. **What happened.** Amazon built a store for shopping carts that must accept changes during failures. **Why it matters here.** Sections 4.4 and 4.7 contain the versions and the trees of Lesson 05. Read it after your own decisions about waiting and refusing. **Look for** How often did a request really see more than one version?
- **[Spanner, TrueTime and the CAP Theorem](https://research.google/pubs/spanner-truetime-and-the-cap-theorem/)** — Google, 2017. **What happened.** Google describes how a global database can offer strong transactions and high observed availability. **Why it matters here.** Compare the engineering claim with the universal guarantee in the theorem. **Look for** Which claim would one indefinitely isolated region put at risk?
- **[Consistency Models](https://jepsen.io/consistency/models)** — Jepsen, undated. **What happened.** Jepsen organizes legal operation histories by which models imply others. **Why it matters here.** Use the map to audit your checkpoint claims. **Look for** Where do real-time order and multi-object transactions meet?
