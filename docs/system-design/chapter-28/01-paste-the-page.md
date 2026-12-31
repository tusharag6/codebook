---
sidebar_label: "01 · Paste the page"
mdx:
  format: md
---

# Lesson 01 — A policy it never read

> **Chapter 28** · **Phase 1** · **Estimated time**: 40 min

## 1. PulseShop incident

A shopper asks the PulseShop assistant about returning headphones. It answers, politely and in full sentences, that they have 90 days. PulseShop gives 30. The model never saw PulseShop's policy.

## 2. Why does it guess?

A model (Chapter 27) learned from a large pile of text, and then learning stopped. The date where it stopped is its **training cutoff**. Your private policy was not in the pile, or an old version was.

Asked anyway, it does what it always does: it writes the likely next words. Many shops give 30, 60 or 90 days, so it writes such a sentence. A fluent statement that nothing supports is often called a **hallucination**.

You could **train** the model on your policy, but that is slow, costly and has to be repeated after every change. A simpler way is to hand the model the current text **together with the question**, like an open-book exam.

## 3. Retrieve, then generate

**Retrieval-augmented generation (RAG)** is that open-book exam. First **retrieve** (find) the passages that may answer the question. Put them into the prompt. Then let the model **generate** an answer from them. The 2020 paper by Lewis and colleagues gave the approach its name.

```text
1. question     "Can I return opened earphones?"
2. search       the policy documents
3. prompt       "Answer only from these passages. Cite them.
                 [1] Returns within 30 days of delivery.
                 [2] Opened earphones cannot be returned.
                 Question: Can I return opened earphones?"
4. answer       "No. Opened earphones cannot be returned [2]."
```

The `[2]` is a **citation**: a pointer back to the passage that the sentence rests on.

A **passage** (also called a **chunk**) is a piece of a document, small enough to fit several into one prompt. Cutting documents into passages matters more than it looks.

```text
cut after each sentence:
  passage 1: "Items may be returned within 30 days."
  passage 2: "This does not apply to opened earphones."
```

A search for "return earphones" may fetch passage 2 alone, and "This" then refers to nothing. Cut too large and you pay for irrelevant text. A common remedy is to keep a rule together with its exception, or to let neighbouring passages **overlap** by a sentence or two.

![A question goes to a search over policy passages. The two best passages join the question in the prompt. The model writes an answer that cites them.](../figures/28-01-rag.svg "The model writes. The search decides what it may write from.")

A small collection of documents need not be searched at all. Anthropic suggests that one under about 200,000 tokens (roughly 500 pages) can simply be placed in the prompt. You then pay for all of it on every call.

## 4. Words or meaning

Chapter 26 built word search. It finds nothing for "Can I send it back?" when the policy says "return": no word is shared, though the meaning is.

An **embedding** is a list of numbers that stands for the meaning of a text. A separate **embedding model** computes it, and it is trained so that texts with similar meaning get similar lists. A list of numbers is also called a **vector**, and its length is its number of **dimensions**.

Picture each text as a point on a map. Similar texts sit close together. A toy version with 2 dimensions (real ones have hundreds or thousands):

```text
"send it back"    (0.9, 0.1)
"return window"   (0.8, 0.2)
"warranty card"   (0.1, 0.9)
```

To compare two points, you can measure the distance between them. Here is the squared distance, where smaller means closer.

```text
send it back ↔ return window:  (0.9−0.8)² + (0.1−0.2)² = 0.01 + 0.01 = 0.02
send it back ↔ warranty card:  (0.9−0.1)² + (0.1−0.9)² = 0.64 + 0.64 = 1.28
```

So "return window" is found for "send it back" although they share no word. Such a rewording is called a **paraphrase**. Real systems often use a measure called **cosine similarity**, which compares the directions of two vectors. Question and passages must be embedded by the **same** model; numbers from two models cannot be compared.

Embeddings can miss exact strings such as the product code `HX-200`, where word search is excellent. Many systems run both and merge the two result lists, for instance by preferring passages that rank high in either.

Comparing the question with every passage is **exact** and gets slower as passages grow in number. An **approximate index** looks only in the likely neighbourhood. It is faster and may miss the true best match. pgvector, an extension that adds vector search to PostgreSQL, searches exactly by default and offers approximate indexes. One trap: if you filter the results afterwards (for example by shop), an approximate index may return fewer than you asked for, because it looked at a limited set first.

**Assumptions and limits.** Retrieval assumes that the answer is in your documents and can be found from the question. If the policy is silent about gift cards, the search still returns its closest passage, and the model may stretch it.

### Cosine similarity with numbers

Take the toy points again. Multiply the matching numbers of two vectors and add them; this is the **dot product**. A vector's **length** is the square root of its dot product with itself. **Cosine similarity** is the dot product divided by both lengths. It is 1 when two vectors point the same way.

```text
a = send it back   (0.9, 0.1)     length √(0.81 + 0.01) = 0.906
b = return window  (0.8, 0.2)     length √(0.64 + 0.04) = 0.825
c = warranty card  (0.1, 0.9)     length √(0.01 + 0.81) = 0.906

a with b:  (0.9×0.8 + 0.1×0.2) ÷ (0.906 × 0.825) = 0.74 ÷ 0.747 = 0.99
a with c:  (0.9×0.1 + 0.1×0.9) ÷ (0.906 × 0.906) = 0.18 ÷ 0.821 = 0.22
```

Many embedding models give vectors of length 1, and then the dot product alone is the cosine similarity. **Cosine distance** is `1 − similarity`, so smaller means closer. A similarity of 0.99 does not mean "99% correct". It only ranks passages against each other.

### Two moments, two kinds of work

```text
once per document change     cut into passages -> embed each -> store
once per question            embed the question -> compare -> build the prompt -> generate
```

The first part is done ahead of time, like building the word index in Chapter 26. The second runs while the shopper waits, so it adds to the time to first token.

### What retrieval saves

Assume 5 passages of 200 tokens are sent, at ₹200 per million input tokens:

```text
retrieved passages   1,000 tokens × ₹200 ÷ 1,000,000 = ₹0.20 per question
whole collection   200,000 tokens × ₹200 ÷ 1,000,000 = ₹40   per question
```

Some providers charge less for text they have recently read, which narrows the gap. The other side of the saving is risk: the whole collection cannot miss the right passage, and retrieval can.

## 5. Trade-offs and misconceptions

- **"RAG stops made-up answers."** It gives better material. The model can still misread it or add to it.
- **"Embeddings replace word search."** They are weak on codes, names and numbers.
- **"More passages give a better answer."** More text costs tokens and can bury the right sentence.
- **"Similar means answering."** A passage about return labels is similar to a question about return fees and may answer nothing.

## 6. Knowledge Check

1. A policy says "Returns within 30 days. Opened earphones cannot be returned." Your passages are one sentence each and only the first is retrieved. What does the model likely say about opened earphones?
2. Which search suits the question `HX-200 spare tip`, and which suits `my thing arrived broken`? Explain.
3. A knowledge base has 4,000 tokens. Would you build retrieval? Give one reason for each side.
4. Using the toy numbers, where would you expect `posting an item back` to lie, and what would surprise you?

## 7. Micro-exercise

Take the rules of a game you know, cut them into passages, ask one question whose answer needs two rules, and say which cut would have lost the answer.

## 8. Feedback and correction

Send your answers and cuts with `READY`. The instructor will ask a question that your rules do not answer and check what your system should say.
