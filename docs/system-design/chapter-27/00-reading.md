---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 27 — Further reading

## Lesson 01 — Tokens and waiting

- **[Musings on building a Generative AI product](https://www.linkedin.com/blog/engineering/generative-ai/musings-on-building-a-generative-ai-product)** — LinkedIn, 2024. **What happened.** A team reached a demo fast and then spent months on quality and speed. **Why it matters here.** Latency and evaluation were harder than the first version. **Look for** Which trade-off did streaming force on them?
- **[Rate limits](https://platform.claude.com/docs/en/api/rate-limits)** — Anthropic, undated. **What happened.** A provider documents its limits and refusals. **Why it matters here.** Admission control seen from the caller. **Look for** Which limits count tokens?

## Lesson 02 — Batching and memory

- **[How continuous batching enables 23x throughput in LLM inference](https://www.anyscale.com/blog/continuous-batching-llm-inference)** — Anyscale, 2023. **What happened.** Anyscale compared batching methods on their hardware. **Why it matters here.** It draws the schedules of Lesson 02. **Look for** What has to differ between requests for the gain to be large?
- **[Efficient Memory Management for Large Language Model Serving with PagedAttention](https://arxiv.org/abs/2309.06180)** — UC Berkeley and others, 2023. **What happened.** Reserved memory sat unused and limited batch size. **Why it matters here.** It explains why places are counted in memory. **Look for** Where did the waste come from?

## Lesson 03 — Overload

- **[Rate limits](https://platform.claude.com/docs/en/api/rate-limits)** — Anthropic, undated. **What happened.** A provider documents its limits and refusals. **Why it matters here.** Admission control seen from the caller. **Look for** Which limits count tokens?
- **[Optimization and Tuning](https://docs.vllm.ai/en/latest/configuration/optimization/)** — vLLM, undated. **What happened.** A widely used server documents what it does when memory runs out. **Why it matters here.** It is a real trade-off you modelled away. **Look for** What does preemption cost the request?

## After the Tasks

- **[Optimization and Tuning](https://docs.vllm.ai/en/latest/configuration/optimization/)** — vLLM, undated. **What happened.** A widely used server documents what it does when memory runs out. **Why it matters here.** It is a real trade-off you modelled away. **Look for** What does preemption cost the request?
- **[Musings on building a Generative AI product](https://www.linkedin.com/blog/engineering/generative-ai/musings-on-building-a-generative-ai-product)** — LinkedIn, 2024. **What happened.** A team reached a demo fast and then spent months on quality and speed. **Why it matters here.** Latency and evaluation were harder than the first version. **Look for** Which trade-off did streaming force on them?
