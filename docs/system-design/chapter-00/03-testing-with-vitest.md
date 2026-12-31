---
sidebar_label: "03 · Testing with Vitest"
mdx:
  format: md
---

# Lesson 03 — Catch a broken promise with Vitest

> **Chapter 00** · Phase 1 · **Estimated time**: 25 min

## 1. A reminder fails only on busy days

PulseShop promises to show a packing reminder 50 milliseconds after a label is printed. A manual check finds it on screen after a second. That still leaves room for a bug where it appears immediately. A test using a real 49 ms wait might resume late on a busy machine.

## 2. Decide what would prove the behavior wrong

A **unit test** checks one small behavior in isolation. A **fixture** supplies known starting values. An **assertion** compares an observation with an independently chosen expectation. **Vitest** discovers test files, runs named examples and reports which assertions failed.

For a rule about a transition, one observation on each side is stronger evidence than several observations long afterward. A **deterministic** test gives the same result with the same inputs regardless of machine speed.

## 3. Read the three parts of a test

```ts
import { expect, test } from "vitest"

test("adding an item leaves a two-item basket", () => {
  const basket = ["tea"]
  basket.push("milk")
  expect(basket).toEqual(["tea", "milk"])
})
```

First **arrange** a known starting state. Then **act** once. Finally **assert** the result. The function passed to `test` lets Vitest run the example later. You will also see `it`, another name for `test`, and `describe`, which groups related tests under a heading. A failure name should tell you which behavior was lost.

| Assertion | What it checks |
| --- | --- |
| `expect(count).toBe(2)` | Exact primitive value using `Object.is`, which behaves like `===` except that `NaN` equals itself and `0` differs from `-0`. For objects it checks identity, meaning the very same object in memory. |
| `expect(basket).toEqual(["tea", "milk"])` | Equivalent contents for these arrays, even when created separately. |
| `expect(() => quote(0)).toThrow(RangeError)` | Calling the function throws that kind of error. The wrapper lets Vitest catch it. |

The wrapper matters. In `expect(quote(0)).toThrow(RangeError)`, JavaScript runs `quote(0)` first. The error escapes before `expect` receives anything, so the test fails even though the function behaved correctly.

Vitest finds tests by file name. This Track keeps them in `chapter-XX/tests/` with names ending in `.test.ts`. From the repository root, a command such as `pnpm.cmd --dir labs/system-design test chapter-00/tests/my-first.test.ts` runs one file. Imports there end in `.js` even though the source file ends in `.ts`. That is the standard module convention, naming the file as it would exist after compilation.

An example with the same formula on both sides can repeat a production bug. Pick expected values from a written rule or hand trace. With stateful objects, also inspect what should remain unchanged after a rejection.

## 4. Advance a controlled clock

A **timer** schedules a callback, a function to run later. A **fake clock** is a clock whose readings a test controls. Vitest can replace global time APIs and scheduled timers in the test environment.

```ts
import { afterEach, expect, test, vi } from "vitest"

afterEach(() => { vi.useRealTimers() })

test("a packing reminder waits the full delay", () => {
  vi.useFakeTimers()
  let visible = false
  setTimeout(() => { visible = true }, 50)

  vi.advanceTimersByTime(49)
  expect(visible).toBe(false)
  vi.advanceTimersByTime(1)
  expect(visible).toBe(true)
})
```

**Simulated trace.** At fake elapsed times 0, 49 and 50 ms, the callback has run zero, zero and one time respectively. A real timer can run later because other work is occupying the process. The example exercises scheduling under a model. It provides no production timing measurement.

![Timeline of a reminder. It is hidden from 0 to 50 milliseconds and visible afterwards. One check happens at 49 milliseconds and expects false. The next happens at 50 and expects true.](../figures/00-03-fake-clock.svg "The test looks once on each side of the change. The fake clock jumps there, so nobody waits.")

Changing the system date with `vi.setSystemTime` changes what date reads return without firing pending timers. Advancing fake timers runs scheduled work as it becomes due. Global fake timers require cleanup even when an assertion fails. The `afterEach` hook runs after each test.

**A clock you pass in is simpler.** When a function accepts its clock as an argument, a test needs no global replacement. An ordinary small object is enough. The Tasks in this Chapter work this way.

```ts
function isShopOpen(clock: { hour(): number }) { return clock.hour() >= 9 }

let hour = 8
const clock = { hour: () => hour }
expect(isShopOpen(clock)).toBe(false)
hour = 9
expect(isShopOpen(clock)).toBe(true)
```

The test decides what time it is by changing `hour`. To also count calls, `vi.fn(() => 12)` creates a function that returns 12 and records each call. `expect(fn).toHaveBeenCalledTimes(1)` then checks the count.

## 5. Read a failure before editing anything

Suppose a deliberately broken reminder becomes visible after 40 ms. Vitest prints a failure of this shape. The line number is an example.

```text
FAIL  chapter-00/tests/my-first.test.ts > a packing reminder waits the full delay
AssertionError: expected true to be false // Object.is equality

- Expected
+ Received

- false
+ true

 ❯ chapter-00/tests/my-first.test.ts:11:19
```

The line marked `-` is what the test expected. The line marked `+` is what the code did. Identify the named behavior and line. Trace the fixture to 49 ms. Recheck the promise, then find the first change that could have produced the observed value. Changing the expected value to match the failure would silently shorten the promised delay.

`No test files found` means the path or file name is wrong. In this Track that run still ends without an error code, so do not read it as a pass. A missing import is a setup failure before the behavior is checked. A starter throwing `TODO` means the implementation is unfinished. A passing test only establishes its own observations. Run the type checker separately because executing a TypeScript file does not prove it passed static checks.

See [Vitest v2 expectations](https://v2.vitest.dev/api/expect) and [time controls](https://v2.vitest.dev/api/vi).

## 6. Knowledge Check

1. A reminder becomes visible immediately. Why would one check at 60 ms miss the defect? Choose another observation and justify it.
2. Two separately constructed arrays contain the same items. What would the two equality checks report, and why?
3. How could a test leave the next one using yesterday's date? Explain your cleanup plan even when an assertion throws.
4. A scheduled callback stays silent after you change the fake system date. What two different operations are being confused?

## 7. Micro-exercise

Take ten minutes. Create `labs/system-design/chapter-00/tests/my-first.test.ts` with the reminder test from section 4 and run it with the command from section 3. Then change the delay from 50 to 40, run it again and read the failure. Write down which line told you what was expected and which told you what happened. Delete the file when you finish. Last, in words only, name a test for a printer that rejects empty labels without consuming paper, including the observation that would catch a printer that throws only after using a sheet.

## 8. Feedback and correction

Submit your reasoning before `READY`. Explain one failing assertion from the test's point of view. After correction and assessment of all three Lessons, proceed to the Chapter 00 Tasks.
