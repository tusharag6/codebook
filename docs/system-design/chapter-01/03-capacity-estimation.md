---
sidebar_label: "03 · Capacity estimation"
mdx:
  format: md
---

# Lesson 03 — Build a capacity estimate you can challenge

> **Chapter 01** · Phase 1 · **Estimated time**: 20 min

## 1. A million shoppers is missing a unit

PulseShop marketing expects a million shoppers. Operations asks how much memory to buy. A million visitors in a month and a million active at the same instant impose very different loads. First ask what each visitor does, when they do it and which work must persist.

## 2. Follow the units

**Capacity** is the workload a system can sustain while meeting its targets. A demand estimate gives a target to test against. **QPS** means queries per second. Here one query is one incoming application request. One request can cause multiple database queries, so label the boundary.

| Question | Unit | Common mistake |
| --- | --- | --- |
| How quickly do requests arrive? | requests/s | Using daily visitors as simultaneous requests |
| How much data must leave the server? | bits/s | Mixing bits and bytes |
| How much data must remain on disk? | bytes | Multiplying every read by retention days |
| What data must stay in working memory, or RAM? | bytes | Assuming every stored byte must be resident |

**Retention** is how long we keep data. The **working set** is the subset we need available for the workload during a chosen interval. Storage and RAM depend on different assumptions.

## 3. Carry units through one estimate

**Theoretical estimate.** An unrelated parcel tracker sees 43,200 lookups per day. Each response contains 2,000 bytes. In its busiest minute the arrival rate is assumed to be six times the all-day average. Separately, 1,000 parcels per day each add one 500-byte record retained for 30 days. The busiest 400 records are kept in RAM. Assume steady operation for at least a month.

1. A day here is 86,400 seconds. Average demand is 43,200 lookups/day divided by 86,400 seconds/day, giving **0.5 lookups/s**. Fractional rates are meaningful.
2. The assumed busy-minute rate is **3 lookups/s**. A peak multiplier describes a window. It cannot rule out a larger one-second burst.
3. At that busy-minute rate, outgoing response data is **6,000 bytes/s**, or **48,000 bits/s** because a byte contains eight bits. Requests, protocol headers and retransmissions are excluded.
4. Retained data after filling the retention window is **15,000,000 bytes**. This assumes one stored copy and ignores indexes, backups and spare capacity.
5. The resident records require **200,000 bytes** of payload. The application itself, bookkeeping per record and temporary allocations also consume RAM.

Doubling lookup traffic changes some lines and leaves others alone. Name the assumption that connects each input to each output before changing it.

![A chain of units. 43,200 lookups per day, divided by 86,400 seconds, is 0.5 lookups per second. Times six is 3 per second in the busy minute. Times 2,000 bytes is 6,000 bytes per second. Times 8 is 48,000 bits per second.](../figures/01-03-units.svg "The first three lines of the estimate as a chain. Each arrow is one assumption or conversion that you can question.")

## 4. Check orders of magnitude

For a rough check, every ten doublings is about a thousandfold increase. Use [NIST's binary prefixes](https://physics.nist.gov/cuu/Units/binary.html) when precision matters.

| Exact binary size | Exact bytes | Decimal comparison |
| --- | ---: | ---: |
| 1 KiB = 2¹⁰ bytes | 1,024 | 1 kB = 1,000 |
| 1 MiB = 2²⁰ bytes | 1,048,576 | 1 MB = 1,000,000 |
| 1 GiB = 2³⁰ bytes | 1,073,741,824 | 1 GB = 1,000,000,000 |

The Primer's [historical timing table](https://gist.github.com/jboner/2841832) puts a memory access around 100 nanoseconds and a round trip within a data center around 500 microseconds. Convert both before comparing. One millisecond is 1,000 microseconds or 1,000,000 nanoseconds. In that old example, a round trip takes roughly 5,000 times as long. The figures come from approximately 2012. Repeated remote calls can dominate local work, but present hardware, congestion and distances need fresh measurements.

## 5. A forecast still needs a test

A **theoretical estimate** follows from stated assumptions. A **simulated result** comes from executing a model with controlled inputs. A **measured result** comes from observing a defined real system, including its configuration and load. Running code that multiplies guessed inputs gives a calculated estimate. Timing that calculator on your laptop measures how long the calculation takes. Real shopping traffic needs its own observations.

To size a server, compare a demand estimate with measured sustainable throughput under comparable traffic and latency targets. Reserve **headroom**, unused capacity for variability. A server tested at 100 requests/s with a policy to use at most 70% has a planning budget of 70 requests/s. The policy needs justification. Average demand below that number cannot establish that a short sale burst will fit.

## 6. Knowledge Check

1. Which parcel tracker numbers change if lookups double but new parcel counts and the working set stay fixed? Explain each unit.
2. A colleague calls 6,000 bytes/s a 6,000 bit/s link requirement. What correction and which missing costs would you report?
3. How could 1 GiB of RAM still be insufficient for 1 GiB of resident record payload?
4. A forecast says 60 requests/s. An engineer tests 100 requests/s using only tiny reads. What evidence is missing for checkout?

## 7. Micro-exercise

Take four minutes to size an event feed with 172,800 requests/day, a busy-minute factor of four and 1 KiB per response. Calculate busy-minute bits/s. State one observation that could invalidate the multiplier and one reason the estimate could miss the actual network cost.

## 8. Feedback and correction

Submit the calculation with units visible on each line. We will check time windows, payload assumptions and which conclusions need measurement. Complete corrections and `READY` before the Type A Tasks.
