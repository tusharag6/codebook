---
sidebar_label: "04 · States"
mdx:
  format: md
---

# Lesson 04 — All places at once

> **Chapter 08** · **Phase 1** · **Estimated time**: 20 min

## 1. Customers may write patterns

Harborline wants to sell a new feature: each customer types their own pattern, and the server searches the door log with it. After Lesson 03, everybody in the room looks at Ines. Can one customer stop the server for all the others?

"With our matcher, yes," she says. "But the answer to that was found in 1968."

## 2. Why the matcher repeats itself

Look closely at what is wasted. Take `a*a*b` against `aaaa`. The first star takes 1 letter and the second one 2. Later the first takes 2 and the second 1. In both cases three letters are gone, and the rest of the pattern is `b`. The matcher asks the same question twice: does `b` fit the rest from the fourth letter?

How many **different** questions are there at all? A question has two parts, a place in the pattern and a place in the text. The pattern has 4 places, because its end counts too, and the text has 5. That makes 20 questions. All the thousands of attempts in Lesson 03 are the same few questions, again and again.

## 3. Follow all ways at the same time

Change the point of view. Do not follow one possibility to its end. Read the text **once**, letter by letter, and remember after each letter: **at which places in the pattern could we be now?**

This is a set of places. You can lay a coin on each. The pattern `a*b` has two items, so three places: before `a*`, before `b`, and the end. If a coin lies on the end, the pattern has fitted.

There are three rules:

1. **At the start** a coin lies on the first place.
2. **A star may be skipped.** If a coin lies before an item with a star, one lies on the place behind it too, without reading a letter. This is repeated if the next item has a star as well.
3. **For each letter** make a new set. For every coin, look at the item behind it. If the item fits the letter, there is a coin in the new set: behind the item, or, if it has a star, at the same place again. If it does not fit, this coin is gone. Then use rule 2 on the new set.

And the anchors: without `^`, the pattern may start at every letter, so put a new coin on the first place after each letter. With `$`, a coin on the end counts only when the text is at its end.

The important point is hidden in the word "set". If two ways lead to the same place, there is **one** coin. Nobody cares how it got there, because the future is the same. That is why the work cannot explode.

## 4. A trace

The pattern is `^a*ab$`, with the items `a*`, `a` and `b`. The text is `aab`. A `1` means that there is a coin:

```text
places          before a*   before a   before b   end
at the start        1           1          0       0
after a             1           1          1       0
after a             1           1          1       0
after b             0           0          0       1     end of the text: it fits
```

![Four rows of circles for the pattern a* a b and the text aab. The rows show the coins at the start and after each letter. Only after the letter b does a coin lie on the end.](../figures/08-04-states.svg "Each row comes only from the row above it. No way is walked twice.")

Follow the second row. The coin before `a*` stays there, because the star may take the letter. Rule 2 puts a coin before `a` again. The old coin before `a` moves on to `b`. Nobody has decided how many letters the star takes. All answers are alive at the same time.

**The price is easy to calculate.** For each letter you look at each place once. With n letters and m places that is at most n × m steps, for every text and every pattern. For ten stars and 100,000 letters it is about a million small steps. The matcher from Lesson 02 would not finish in the lifetime of the universe.

The memory is two rows: the old one and the new one.

## 5. Trade-offs and misconceptions

| | Try and go back | Set of places |
| --- | --- | --- |
| Normal text | Fast | A little slower, because it always carries the whole row |
| Worst case | Explodes | n × m, always |
| Extra features, such as "the same word again" | Easy | Some are impossible |
| Used by | JavaScript, Python, Java, Perl | `grep`, Go, Rust, RE2 |

- **"The set is only a trick for this small language."** It works for brackets and `|` too. Then the places form a net in place of a row. In books it is called a **finite automaton**, and the places are its **states**.
- **"The real `grep` works exactly like this."** It goes one step further. It remembers which row follows from which row with which letter. If the same row comes again, it looks up the answer. After some letters it needs only one step per letter.
- **"Always use this one."** If the pattern is yours and the text is short, it does not matter. If the pattern or the text comes from strangers, it matters a lot.

**Know what your tool does.** Two libraries that read the same patterns can behave completely differently in the worst case. The documentation says it, often in one sentence far down. Search for "linear time" or "backtracking".

**Limit.** "Never explodes" is not "always fast". A pattern with 1,000 items and a text of a gigabyte is a trillion steps, even with this method. If strangers write patterns, you also need a limit for the length of a pattern.

## 6. Knowledge Check

1. Make the table of section 4 for `^a*b*c$` and the text `abc`. What does the first row look like, and why does it have more than one coin?
2. In the middle of a text, no coin lies anywhere. The pattern begins with `^`. What can the matcher do at once? Why is that different without `^`?
3. A colleague builds the new row in the same array as the old one, to save memory. For the pattern `^aa$` this can say yes to the text `a`. Explain how, by following the coins from left to right.

## 7. Micro-exercise

Play the matcher with coins or paper. Write the pattern `^.*ab*$` as a row with its places, and go through the text `caab`. Write one row of the table per letter. Then count two numbers: how many questions you asked for the four letters, and how many places times letters there are. Do the same for the text `caaaaaaab` without writing it down: which rows repeat? A good answer has the table, both numbers, and the letters after which the row was the same as the one before.

## 8. Feedback and correction

Send your table and answers with `READY`. The instructor will give you one row and a letter, and you say the next row. If you had two coins on one place, or followed one coin alone to the end of the text, read rule 3 again and always finish the whole row first.
