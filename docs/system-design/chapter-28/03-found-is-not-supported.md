---
sidebar_label: "03 · Found is not supported"
mdx:
  format: md
---

# Lesson 03 — It cited the page. It still lied

> **Chapter 28** · **Phase 1** · **Estimated time**: 40 min

## 1. PulseShop incident

The assistant says refunds arrive "within 2 days" and cites the refund policy. A shopper clicks the citation. The page says 5 working days.

## 2. Why is a citation not proof?

The model writes the citation the same way it writes everything else: as likely next words. It can point at the right page and state something different, or point at a passage that was never retrieved. A citation shows where to look, not that anyone looked.

A **claim** is one statement in an answer that can be true or false, such as "refunds take 2 days". An answer is **grounded** when its claims rest on the passages it was given.

So there are two different questions, and each needs its own measure.

| Question | Name | Failure looks like |
| --- | --- | --- |
| Did we fetch the needed passage? | **retrieval quality** | the right page is absent |
| Does the passage support the claim? | **answer support** (also called faithfulness) | the page says otherwise |

Think of a student's essay: did they open the right book, and does the book say what they claim it says?

Note one more difference. **Unsupported** means the passages do not back the claim. **Wrong** means it is false. An unsupported claim can happen to be true by luck, and a supported one can be false if the document is out of date.

## 3. Score them apart

For retrieval, use Chapter 26: for each question, mark the passages needed, and compute recall at k.

For support, take each claim and compare it with the cited passage. Three ways to do it:

- **A person** reads both. Accurate, slow.
- **A second model** is asked "does this passage support this claim?". This is called a **model judge**. It is fast, can be wrong in the same ways as the first model, and must be compared with human judgments before you trust it.
- **A quote check**: demand that each claim comes with exact words from the passage, and let code test that those words really are in it.

Ten questions, **synthetic numbers**:

```text
needed passage retrieved       8 of 10
  of those 8, supported        6     unsupported   2
of the other 2, refused        0     answered      2
supported answers shown        6 of 10
```

![Ten questions split by stage. Eight retrieved the needed passage, six of those were answered with support, two were not. The two without the passage were both answered anyway.](../figures/28-03-funnel.svg "Each loss points to a different repair.")

A single "60% good" would hide that there are two repairs: a better answering step for the 2 unsupported ones, and better search plus a refusal rule for the 2 without the passage.

## 4. When to say nothing

**Refusing** means giving no generated answer, and showing the official page or offering a person. Good reasons:

- nothing was retrieved,
- a claim is not backed by what was retrieved,
- the source changed, or the viewer may not see it (Lesson 02).

The quote check is cheap and limited.

| Passage says | Claim and quote | Check | Truth |
| --- | --- | --- | --- |
| "Members get refunds in 5 working days." | "Everyone gets it in 5 working days", quote "5 working days" | passes | wrong reading |
| "Refunds take 5 working days." | "Your money arrives in about a week" with no exact quote | fails | reasonable answer |

So it catches invented text, not wrong reading, and it refuses some good answers. Measure both kinds of error: **wrong answers shown** and **right answers refused**. Making the rule stricter moves errors from the first kind to the second.

**Assumptions and limits.** Judges disagree. Write down what counts as supported before judging, and let two people grade the same 20 answers. If they differ on 4, then a difference of 2 points between two systems means little.

### Judging one answer, claim by claim

The shopper asks about returning a kettle. Two passages were retrieved:

```text
[1] Kettles may be returned within 30 days if unused.
[2] Refunds are paid within 5 working days of receiving the parcel.
```

The answer: "You can return it within 30 days [1]. We collect it for free [1]. Your money arrives within 5 working days of us getting it [2]."

| Claim | Cited passage says | Judgment |
| --- | --- | --- |
| return within 30 days | the same, **if unused** | incomplete: the condition is gone |
| collected for free | nothing about collection | unsupported |
| money within 5 working days of receipt | the same | supported |

Decide before you start how an incomplete claim counts. Here a lost condition can cost the shopper money, so count it as unsupported. That gives `1 supported of 3 claims`.

Count by claim and by answer, because they tell different stories. 90 supported claims of 100 sounds good. If the 10 bad ones sit in 10 different answers out of 25, then `10 ÷ 25 = 40%` of shoppers received something unsupported.

### Both kinds of error in one table

Suppose a person grades 100 answers and you also record what your rule did, **synthetic numbers**:

| | rule showed it | rule refused it |
| --- | ---: | ---: |
| answer was right | 70 | 12 |
| answer was wrong | 3 | 15 |

```text
wrong answers shown     3 of 73 shown             about 4%
right answers refused  12 of 82 right answers     about 15%
```

A stricter rule would likely lower the first and raise the second. Which trade you accept is a business decision, so write it down with a number.

### What a refusal should say

A bare "I cannot help" leaves the shopper where they started. Say what you can do: link to the official policy page, offer a person, and keep what the shopper already typed so they do not repeat it. Count how often each refusal reason happens. Many "nothing retrieved" refusals about one topic usually mean a document is missing or badly cut, which is a repair to the documents and not to the model.

## 5. Trade-offs and misconceptions

- **"It cites, so it is grounded."** Open the citation.
- **"Refusal is a failure."** For money and legal promises, a wrong answer can cost more than none. In 2024 a Canadian tribunal held Air Canada to a fare discount that its chatbot had described wrongly.
- **"One accuracy number is enough."** It cannot tell search from answering.
- **"The model can grade itself."** It tends to accept its own reading.

## 6. Knowledge Check

1. Of 20 questions, 15 retrieved the passage and 12 of those answers were supported. The 3 unsupported answers were shown. Of the 5 questions without the passage, 4 were refused and 1 was answered. How many unsupported answers did shoppers see? How many got no answer?
2. An answer quotes "30 days" from a passage about the warranty and uses it for returns. Does the quote test pass? What would catch it?
3. A team raises k from 2 to 10. Which of the two measures can rise, and what can get worse?
4. A rule refuses every answer without an exact quote. Which good answers does it lose? Give an example.

## 7. Micro-exercise

Take a paragraph from any terms of service, write one supported claim, one unsupported claim with a real quote in it, and say which checks each one passes.

## 8. Feedback and correction

Send your answers and claims with `READY`. The instructor will change one word in the paragraph and ask which of your claims survive.
