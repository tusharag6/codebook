---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 20 — Further reading

Pick one entry after the Lesson it belongs to and read it with the question in mind. Optional, never required for READY.

## Lesson 01 — measuring

- **[Producing Wrong Data Without Doing Anything Obviously Wrong!](https://users.cs.northwestern.edu/~robby/courses/322-2013-spring/mytkowicz-wrong-data.pdf)** — Todd Mytkowicz and others, 2009. **What happened.** Researchers measured whether a setting of the compiler makes programs faster. Then they changed the size of the environment variables, and the answer changed. **Why it matters here.** All runs of a careful series can share the same accident. **Look for** the first figure with its strange curve, and for what the authors suggest instead.
- **[How to get consistent results when benchmarking on Linux?](https://easyperf.net/blog/2019/08/02/Perf-measurement-environment-on-Linux)** — Denis Bakhvalov, 2019. **What happened.** An engineer who works on performance collected the settings of a computer that make measurements jump. **Why it matters here.** It names sources of noise that you cannot see from inside of a program. **Look for** one setting that you would never change on `web-03`, and say why.

## Lesson 02 — cache lines

- **[Computers are fast!](https://jvns.ca/blog/2014/05/12/computers-are-fast/)** — Julia Evans, 2014. **What happened.** The author wanted to know how fast a computer can add up all bytes of a large file. Then she read the bytes in a bad order on purpose. **Why it matters here.** It is your Lesson with other numbers and much joy. **Look for** how much slower the bad order is, and calculate the lines per byte for it.
- **[Every 7.8 μs your computer's memory has a hiccup](https://blog.cloudflare.com/every-7-8us-your-computers-memory-has-a-hiccup/)** — Cloudflare, 2018. **What happened.** An engineer knew that memory must be refreshed all the time, and asked whether a normal program can notice it. **Why it matters here.** The author goes around the caches on purpose, and finds a rhythm in the noise. **Look for** how the author finds a regular event in data that looks random.

## Lesson 03 — layout

- **[Memory Bandwidth Napkin Math](https://www.forrestthewoods.com/blog/memory-bandwidth-napkin-math/)** — Forrest Smith, 2020. **What happened.** A programmer could not estimate how long it takes to add up one billion numbers, and then measured until it was possible. **Why it matters here.** It puts numbers to "in order" and "at random" in the same way as section 3. **Look for** the three estimates at the end, and compare one of them with your computer.
- **[What Every Programmer Should Know About Memory](https://www.akkadia.org/drepper/cpumemory.pdf)** — Ulrich Drepper, 2007. **What happened.** An engineer wrote down on more than a hundred pages how memory works, for programmers who have to live with it. **Why it matters here.** It is the reference behind most articles about this topic. Do not read all of it. **Look for** the tool `pahole` in section 6.2.1. It shows the gaps and lines of a struct.

## Lesson 04 — sampling

- **[poor man's profiler](https://poormansprofiler.org/)** — Domas Mituzas. **What happened.** Somebody needed to know where a database server hangs, and had only a debugger at hand. A few lines of shell do the rest. **Why it matters here.** It is Ines's trick with a loop around it. **Look for** which question it can answer that a profiler for processor time cannot.
- **[How do Ruby & Python profilers work?](https://jvns.ca/blog/2017/12/17/how-do-ruby---python-profilers-work-/)** — Julia Evans, 2017. **What happened.** Before she wrote a profiler of her own, the author read the code of those that exist. **Why it matters here.** She sorts them into two groups, and yours belongs to one of them. **Look for** what the other group costs.

## Lesson 05 — reading a profile

- **[How I cut GTA Online loading times by 70%](https://nee.lv/2021/02/28/How-I-cut-GTA-Online-loading-times-by-70/)** — t0st, 2021. **What happened.** A game needed six minutes to go online, seven years after it had come out. A player without the source code sampled it and found two functions. Two weeks later the company shipped a repair and paid a reward. **Why it matters here.** Everything of this Chapter stands in it: samples, stacks, a search from the beginning for each entry. **Look for** the number of comparisons that the player calculates, and check the formula.
- **[Strobelight](https://engineering.fb.com/2025/01/21/production-engineering/strobelight-a-profiling-service-built-on-open-source-technology/)** — Jordan Rome, Meta, 2025. **What happened.** Meta samples all its services all the time. In these data, an engineer found an unwanted copy of an array, and repaired it with one character. **Why it matters here.** It shows what a cheap profiler is worth if it always runs. **Look for** the section "The Biggest Ampersand", and for how they limit the cost of the samples.

## After the Tasks and the Experiment

- **[Gallery of Processor Cache Effects](https://igoro.com/archive/gallery-of-processor-cache-effects/)** — Igor Ostrovsky, 2010. **What happened.** The author wrote seven tiny programs, each of which makes one property of the cache visible. **Why it matters here.** The first two are your Experiment, on a computer from another time. **Look for** the example that explains the trouble with powers of 2 from Lesson 02.
- **[Coz](https://github.com/plasma-umass/coz)** — Charlie Curtsinger and Emery Berger, 2015. **What happened.** Two researchers turned the question around. Their profiler makes experiments while the program runs, and predicts what a faster function **would** bring. **Why it matters here.** It measures what Amdahl's law only calculates. **Look for** the paragraph about what developers believe that a profiler tells them.
