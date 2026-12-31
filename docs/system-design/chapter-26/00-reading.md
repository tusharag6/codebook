---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 26 — Further reading

## Lesson 01 — Word indexes

- **[Full Text Search: Introduction](https://www.postgresql.org/docs/current/textsearch-intro.html)** — PostgreSQL, undated. **What happened.** The database documents how text becomes searchable words. **Why it matters here.** It shows the tokenization choices a real engine makes. **Look for** Which steps happen before a word is stored?
- **[The technology behind GitHub's new code search](https://github.blog/engineering/the-technology-behind-githubs-new-code-search/)** — GitHub, 2023. **What happened.** GitHub built its own index because reading every file was too slow. **Why it matters here.** It is the inverted index at very large scale. **Look for** Why are words a poor unit for code?

## Lesson 02 — Evaluation sets

- **[Evaluation measures (information retrieval)](https://en.wikipedia.org/wiki/Evaluation_measures_%28information_retrieval%29)** — Wikipedia, undated. **What happened.** A catalog of ranking measures. **Why it matters here.** It shows what recall does not see. **Look for** Which measure cares about the order inside the first five?
- **[Rules of Machine Learning](https://developers.google.com/machine-learning/guides/rules-of-ml)** — Google, undated. **What happened.** Google wrote down lessons from running learned systems. **Why it matters here.** It argues for a simple baseline first. **Look for** Which rule would you break, and when?

## Lesson 03 — Clicks and learned ranking

- **[Unbiased Learning-to-Rank with Biased Feedback](https://arxiv.org/abs/1608.04468)** — Cornell University, 2016. **What happened.** Researchers corrected position bias in click training data. **Why it matters here.** It is the loop of Lesson 03. **Look for** What must be known about a slot to correct its clicks?
- **[Rules of Machine Learning](https://developers.google.com/machine-learning/guides/rules-of-ml)** — Google, undated. **What happened.** Google wrote down lessons from running learned systems. **Why it matters here.** It argues for a simple baseline first. **Look for** Which rule would you break, and when?

## After the Tasks

- **[The technology behind GitHub's new code search](https://github.blog/engineering/the-technology-behind-githubs-new-code-search/)** — GitHub, 2023. **What happened.** GitHub built its own index because reading every file was too slow. **Why it matters here.** It is the inverted index at very large scale. **Look for** Why are words a poor unit for code?
- **[Building a Generative AI Platform](https://huyenchip.com/2024/07/25/genai-platform.html)** — Chip Huyen, 2024. **What happened.** The author adds one component at a time to a model application. **Why it matters here.** A map of this whole Module. **Look for** Which component would you not add for PulseShop?
