---
sidebar_label: "03 · Backtracking"
mdx:
  format: md
---

# Lesson 03 — The line that stopped the server

> **Chapter 08** · **Phase 1** · **Estimated time**: 20 min

## 1. One request, one core

The page of the canteen checks each comment with a pattern, to find settings like `x=1;`. One afternoon the whole page stands still. One core of `web-03`, that is one of its processors, works at 100 percent, and the memory and the disk have nothing to do. Ines finds the last comment. It is harmless: `x=`, and then the letter `x`, two thousand times.

She tries it in Node, first with a shorter one:

```text
/.*.*=.*;/.test(text)      1,000 letters       0.5 s
/.*.*=.*;/.test(text)      2,000 letters       4.7 s
```

Twice the text, ten times the time. With 20,000 letters it would be about an hour and more.

## 2. Why nobody had noticed

The pattern had been in use for a year. For normal comments it needs a few microseconds. All tests were green, because all tests contained normal comments. The text is also not large: 2,000 bytes are nothing for a computer.

So the question "how long does this pattern take?" has no answer. It depends on the text, and the text comes from other people. To see the danger in advance, you must count what the matcher does.

## 3. Count the attempts

The matcher from Lesson 02 tries every possibility before it says no. **For a text that fits, it can stop early. The expensive answer is no.**

Take `^a*b` against 20 times `a`. The star can take 0 to 20 letters: 21 attempts. No problem.

Now `^a*a*b`. For each number of the first star, the second one tries all its numbers. If the first takes 0, the second has 21 possibilities. If the first takes 1, it has 20, and so on: 21 + 20 + … + 1 = 231. With three stars there is one more level. Each further star multiplies the work.

I counted how often a matcher like yours asks its question, without `^`, so also from every starting place:

| Pattern | 10 letters `a` | 20 | 40 |
| --- | ---: | ---: | ---: |
| `a*b` | 77 | 252 | 902 |
| `a*a*b` | 363 | 2,023 | 13,243 |
| `a*a*a*b` | 1,364 | 12,649 | 148,994 |

Read the table in two directions. **Down:** one more star, and the numbers grow by a factor that is itself growing. **To the right:** in the first row, twice the text costs about 4 times as much. In the second row it is towards 8 times, in the third towards 16.

That is a rule. If the time grows with the length to the power k, doubling the text multiplies the time by 2 to the power k. Two places where the matcher can choose, plus the choice of the starting place, make k = 3. So 2,000 letters instead of 1,000 cost 8 times as much. Now look at section 1 again.

![Bars for 40 letters. One star needs 902 questions, two stars 13,243 and three stars 148,994. The first bar is too short to be seen.](../figures/08-03-steps.svg "The same 40 letters. Only the number of stars is different.")

It can be worse. With brackets, which your small language does not have, a star can stand inside a star: `(a*)*b`. Then each letter doubles the number of ways, and 30 letters can be enough for a night.

## 4. Recognize such a pattern

Ask one question for each star: **if a letter fits here, could the item behind it have taken the same letter?** If yes, there are many ways to divide the same text, and for the answer no all of them are tried.

- `.*.*=` : both stars take everything. Bad.
- `.*=.*;` : the second star comes behind a `=`, and the first may take `=` too. Better, but not harmless.
- `^[^=]*=` : the star takes everything **but** `=`. There is only one way to divide the text. Good. The optional Task builds such lists.

And look at the start: a pattern without `^` that begins with a star is tried from every place, although one place would be enough.

This is not only a mistake of beginners. An outage of Cloudflare in 2019 came from a pattern with a part like `.*.*=.*`, and one of Stack Overflow in 2016 from spaces at the end of a line. The notes in `READING.md` lead to both reports.

## 5. Trade-offs and misconceptions

- **"A faster language solves it."** A factor of 10 buys you about twice the length if k is 3. The next comment is longer.
- **"We only allow short texts."** That is a good second protection. For k = 3 it helps a lot. For a star inside a star, 30 letters are already too many.
- **"A time limit helps."** Yes, if your matcher has one. JavaScript's has none, and while a pattern is running, Node does nothing else. All other visitors wait.
- **"Our users would not do that."** The comment in section 1 was typed by somebody who fell asleep on the keyboard. And others do it on purpose. This kind of attack is called **ReDoS**: a denial of service through a regular expression.

If the **pattern** comes from a stranger, all this is no longer in your hands. Then you need a matcher that cannot become slow. It exists, and it is older than most programming languages. Lesson 04 shows it.

**Limit.** The numbers belong to one simple matcher. Real ones have many tricks: they look for a fixed letter first, or notice that a `b` is missing in the whole text. For some patterns this avoids the problem, for others not. So measure with the matcher that you use, and with a text that nearly fits.

## 6. Knowledge Check

1. A pattern takes 3 ms for 1,000 letters and 48 ms for 2,000. What is k, and how long do 16,000 letters take? Mark your answer as an estimate and say what could make it wrong.
2. For which of these is a long text without a match dangerous, and why: `^door [0-9]*$`, where `[0-9]` is one digit; `^.*,.*,.*,x$`; `a*a*$`? You do not need exact numbers.
3. Tomas wants to test the speed of a pattern with 10,000 lines from the real log. Ines says that this test cannot find the problem. Explain why, and describe the lines that she would use.

## 7. Micro-exercise

Repeat section 1 in JavaScript, which you know well. Write a function that builds the text `x=` followed by `n` times `x`, and measure `/.*.*=.*;/.test(text)` with `performance.now()` for n = 250, 500, 1,000 and 2,000. Predict each time from the one before. Then change the pattern so that it finds the same comments, and measure again. A good answer has a table with predicted and measured times for both patterns, and three comments with which you show that the new pattern still finds what it should.

## 8. Feedback and correction

Send your table and answers with `READY`. The instructor will show you a pattern from a real program and ask for a text that makes it slow. If you looked for a text that fits, remember which answer is the expensive one.
