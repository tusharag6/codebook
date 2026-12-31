---
sidebar_label: "04 · A home for every record"
mdx:
  format: md
---

# Lesson 04 — Which region may change this record?

> **Chapter 16** · **Phase 1** · **Estimated time**: 30 min

## 1. The page that crossed the ocean three times

PulseShop now sells in Germany, far from the two regions of Lesson 02. To make the shop fast there, the team starts application servers in Frankfurt. The databases stay in Singapore, one of those two. On the first day, the account page in Berlin takes longer than before.

A **region** is a group of data centers in one part of the world. The new servers are close to the buyers, and the buyers wait longer.

The mistake is easy to make, because moving servers close to users is usually good advice. It helps only if the data they need is close too.

A **data center** is a building full of servers. Messages between regions travel thousands of kilometres, which is why the round trips in the next section take as long as 160 ms.

## 2. Distance is paid once per question

**Theoretical estimate.** A round trip between Frankfurt and Singapore takes 160 ms. A round trip from a buyer in Berlin to Frankfurt takes 15 ms, and to Singapore 170 ms. The account page needs three database answers, and each depends on the one before. A database answers in 2 ms when it is nearby.

```text
App in Singapore, next to the data:  170 + 3 × 2          = 176 ms
App in Frankfurt, data in Singapore:  15 + 3 × (160 + 2)  = 501 ms
App and data in Frankfurt:            15 + 3 × 2          =  21 ms
```

**Reading each line.** The first number is the trip from the buyer to the application. The rest is three database questions, one after another. Each costs 2 ms of database time, plus 160 ms of travel when the data is in the other region.

The middle line is the first day. Code that asks many questions belongs next to the data that answers them. This is **data locality**.

So the data has to move closer. A read copy in Frankfurt is the easy part, and you know its price from Lesson 02: it may be behind. The hard question is about writes. If both regions hold the address book, which one may change it?

## 3. Three answers, chosen for each kind of data

A record's **home** is the one region that decides its changes. Other regions may keep copies to read.

| | One home for all | A home for each record | Every region accepts |
| --- | --- | --- | --- |
| Who may change it | One region | The region stored with the record, for example where the buyer lives | Any region, immediately |
| Far away, a write costs | One long trip | Nothing extra at home, one long trip when travelling | Nothing extra |
| Two regions change it at once | Cannot happen | Cannot happen | Can happen, so you need a rule |
| A region is lost | If it is the home, no writes until another takes over | Only the records that live there stop | The others carry on |

![Three panels with Frankfurt and Singapore. With one home, Frankfurt sends its writes to Singapore. With a home for each record, each region writes its own buyers. With every region writing, both change the same record and exchange the changes.](../figures/16-04-homes.svg "Orange marks where a write is decided. Only the last panel lets two regions decide about the same record.")

The first arrangement is called **active-passive** for writes. The last is **active-active**. In Chapter 05 active-active was simple, because the servers kept no data and any of them could answer. With data it is the leader-leader replication of Chapter 14, with a longer cable.

You do not choose once for the whole shop. Choose for each kind of data.

- **Product descriptions.** A few editors write, everyone reads. One home, with a copy in every region.
- **A buyer's address book.** One person writes, nearly always from the same place. A home for each buyer.
- **The likes of Chapter 15.** Each region counts in its own slots, and the sum joins them. Every region may accept, because adding has no conflicts. One gap remains: a repeated like that reaches both regions before they exchange changes is counted twice. For a like that is acceptable.

The last example works because of what the data means. If both regions replace the same address, some rule must pick a winner, and "the later one wins" can lose a real change, as in Chapter 14, Lesson 03.

## 4. Singapore goes dark

The copy between regions is nearly always asynchronous. Waiting for the other side would add 160 ms to every write.

**Theoretical estimate.** Singapore is the home of its own buyers' address books. It accepts a steady 300 changes per second, and Frankfurt has received everything except the last 800 ms of them. Assume one change per buyer. At 12:00:00 Singapore loses power.

```text
300 changes per second × 0.8 s = 240 confirmed changes that Frankfurt never received
```

Those 240 buyers saw "Saved". This is the recovery point of Chapter 14, now between regions. An asynchronous copy cannot promise zero.

The calculation is the write rate multiplied by the lag at the moment of failure. To estimate your own risk you need the lag during the busiest times, not only on a quiet day.

Someone must also decide that Singapore is gone and not only unreachable. Until then, address changes from its buyers wait or are refused. If Frankfurt takes over while Singapore still accepts writes, you have split brain.

Then a buyer's requests go to Frankfurt. They changed an address at 11:59:59.7, so Frankfurt still has the old one. Reading your own writes broke when the region changed. The session token of Lesson 03 cannot bring the change back, but it lets Frankfurt notice the gap. The page can say "your last change may be missing" and not show the old address as if it were current.

## 5. Trade-offs and misconceptions

- **Sometimes the location is a rule and not a choice.** **Data residency** means that certain data must be stored in a certain place. It can come from a contract, a customer or a law. The European GDPR, for example, sets conditions for sending personal data out of the EU. Such a rule can also cover copies, backups and logs, so ask what it includes before you draw. This Lesson is not legal advice.
- **"Active-active means no downtime."** It means that no takeover is needed for writes. A wrong release or a wrong delete reaches both regions. The remaining region also needs room for all the traffic, as in Chapter 05.
- **Zero loss has a price.** You can confirm a write only after another region has it. Every write then pays a long trip, and it stops when no other region answers. Amazon's DynamoDB offers both kinds for tables in several regions: confirm locally and accept possible loss, or confirm after one more region has the change.

**A method for each kind of data.** Ask who writes it and from where, whether two regions could change it at once, what a reader may see when the copy is behind, and what may be lost if a region disappears. Start with one home, and move away from it only for a reason you can state.

## 6. Knowledge Check

1. An order page needs five answers, one after the other. The round trip between regions is 120 ms, the buyer is 20 ms from the near region and 130 ms from the far one, and a nearby database answers in 3 ms. The data is in the far region. Compare both places for the application.
2. During a sale the copy falls 12 s behind while 250 changes per second arrive. The home region is lost. How many confirmed changes may be missing? Why does last week's average of 800 ms not help?
3. A gift card can be spent from both regions. Which arrangement would you choose, and what does a buyer in the other region see while the link is down?
4. A contract says that patient names must stay in Germany. Which of the three arrangements are still possible, and what does the rule mean for the copy that you wanted for a disaster?

## 7. Micro-exercise

A language school has learners in Brazil and Japan and one region near each. Decide and defend an arrangement for four kinds of data: lesson videos, a learner's daily progress, the "subscription is paid" flag and the messages of a class with learners in both countries. For each, name the region that may change it, what a learner sees when the other region is unreachable, and the simpler arrangement that you rejected.

## 8. Feedback and correction

Send your four decisions and your answers with `READY`. The instructor will let one learner move from Brazil to Japan and ask what happens to each kind of data on that day. Correct any row where two regions may change the same record and no rule says what happens then.
