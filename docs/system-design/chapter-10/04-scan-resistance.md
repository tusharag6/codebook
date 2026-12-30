---
mdx:
  format: md
---

# Lesson 04 — When a catalog scan pushes shoppers out

> **Chapter 10** · **Phase 1** · **Estimated time**: 20 min

## 1. PulseShop incident

Every night a PulseShop export reads one card per product. Each lookup runs through the same cache shoppers use. The export finishes on time, yet the morning team reports a jump in database calls for yesterday’s most popular items. The cache stayed full overnight.

Before asking for more memory, test how different replacement rules treat an item that appears exactly once. Then ask whether an item popular yesterday deserves protection today.

## 2. Why recent and frequent can disagree

A **scan** is a pass through a series of distinct items, often without immediate reuse. **Scan resistance** describes how well a cache keeps useful items during such a pass. The cost appears most clearly when the original audience returns. Measuring only the first lookup of each export item can hide the difference between policies.

**Frequency** counts uses during a defined period. A product requested 100 times before lunch and never since can have high frequency and poor recency. A newly released item might lead in recency after a single request. Which one earns space depends on what happens next.

## 3. Give each policy the same evidence

Use a count limit and admit every miss. All items have equal size and cost the same to load. No deadlines expire during this comparison. Each request is either a successful read or a miss with an immediate fill.

- **First in, first out** (FIFO) removes the oldest admission still present. Later reads leave the admission order alone.
- **LRU** removes the resident used longest ago. The first request for a new item counts as its first use.
- **Least frequently used** (LFU) removes a resident with the fewest uses. Here a new admission starts at one. Count only uses during this stay. Break equal counts by the oldest last use. Other LFU policies can break ties differently or gradually reduce old counts.
- **TTL alone** lets an item become ineligible with age. It does not rank still-eligible residents when demand exceeds memory. To compare it at the same hard limit, also specify what a full cache does with the next fill.

An LFU count measures requests rather than saved work. A cheap lookup and an expensive computation contribute equally here. Keep this simplification visible when making a recommendation.

## 4. Replay one short scan three ways

**Theoretical estimate.** These synthetic requests use a capacity of three. Start empty with the sequence `A B C A A B`. All three policies hold the same names. Their evidence differs.

```text
First admissions, earliest first     A B C
Last use, earliest first             C A B
Uses while resident                  A=3 B=2 C=1
```

Now an export reads D, E and F once each. Then two shoppers return for A and B. Each cell below names the displaced resident, or says hit.

| Request | FIFO | LRU | LFU |
| --- | --- | --- | --- |
| D | A | C | C |
| E | B | A | D |
| F | C | B | E |
| A | D | D | Hit |
| B | E | E | Hit |

At the E request, D has one use. LFU compares it against A with three and B with two. LRU instead sees D as the most recent item. During the export each policy causes three origin loads. The two return visits add two loads under FIFO and LRU and zero under this LFU convention.

![The three cache slots before and after the export. FIFO and LRU held A, B and C before and hold D, E and F after, so A and B both miss. LFU holds A, B and F after, so both hit.](../figures/10-04-scan.svg "Orange cards came from the export and nobody will read them again. LFU gives them only one of the three places.")

This comparison says nothing about tomorrow’s demand. Imagine that shoppers permanently switch to alternating D and E. With only one slot available after protecting A and B, each new arrival can displace the other newcomer before it earns a second use.

## 5. Trade-offs and misconceptions

- **Old fame lasts.** Under a plain count, a product used 1,000 times last week keeps its place today. **Aging** lowers old counts over time, so that new favourites get a chance.
- **Exact counts cost memory and work.** Redis, a server that keeps named values in memory, offers an approximate LFU with small counters that fade. A replay by hand cannot predict every item it removes.
- **You can keep the export out.** If you can recognise its requests, do not store their fills at all. The export still needs the database, so give it a budget there. Compare the shoppers’ misses and the export’s finishing time with and without the rule.
- **LRU is not the wrong choice in general.** It lost here because the scan was longer than the cache. When people return to what they just saw, it does well and adapts at once.

## 6. Knowledge Check

1. If the export stopped just after D, how many hits would the two returning shoppers get under each policy?
2. Suppose all counts reset to one just before D and E start alternating, while last-use order stays unchanged. What would happen on the first two admissions under LFU?
3. What would you need to know before replacing a count limit with a TTL-only rule?

## 7. Micro-exercise

Use capacity three and the sequence `P Q R P S Q T P`. Build a row per request for FIFO, LRU and the LFU convention above. Mark each victim and the first place an LFU tie rule matters. Pick one change to the sequence that would challenge your preferred policy.

## 8. Feedback and correction

Submit your table with `READY`. The instructor will check tie order, the reset after eviction and how the measurement interval changes your conclusion. Defend a case where your preferred policy loses before the Learn-First Gate review.
