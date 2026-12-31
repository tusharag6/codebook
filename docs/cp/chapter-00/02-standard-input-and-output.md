---
sidebar_label: "02 · Standard input and output"
mdx:
  format: md
---

# Lesson 02 — Your program talks through two pipes

> **Chapter 00** · **Phase 1** · **Estimated time**: 20 min

## 1. The program that waits forever

Arjun's program works when Arjun types the numbers. On the judge it prints nothing useful, because the input holds 3 test cases and the program answers only the first. The other 2 are never read.

No person sits at the judge's keyboard. How does the input reach your program, and how do you read all of it?

## 2. Why standard input and output?

Every contest program needs the same way to receive data, so that one judge can test every submission.

**Standard input** is the stream of text your program reads with `cin`. **Standard output** is the stream it writes with `cout`. When you run a program in a terminal, they are your keyboard and screen. A judge connects standard input to a prepared file and saves standard output to another file. Your code does not change: it never opens either file.

## 3. How `cin` reads

`cin >> x` skips spaces and newlines, then reads the next value. So these two inputs are the same to `cin`:

```text
4 7 9
```

```text
4
7
9
```

Three shapes cover most beginner problems.

A fixed number of values:

```cpp
int a, b;
cin >> a >> b;
```

A count, then that many values:

```cpp
int n;
cin >> n;
vector<int> v(n);      // a list with n slots
for (int &x : v) cin >> x;   // & lets the loop fill the slot itself
```

A **test case** is one complete, independent question. Many problems put several in one input, with their number `t` first:

```cpp
int t;
cin >> t;
while (t--) {          // runs t times
    // read one case, solve it, print its answer
}
```

This assumes the statement really starts with `t`. If it does not, your first real value is read as `t`, and everything after it shifts.

## 4. A full program, traced

Problem: for each of `t` shops, you get the number of days `n` and then `n` daily sales. Print each shop's total.

```cpp
#include <iostream>
using namespace std;

int main() {
    int t;
    cin >> t;
    while (t--) {
        int n, total = 0;
        cin >> n;
        while (n--) {
            int x;
            cin >> x;
            total += x;
        }
        cout << total << '\n';
    }
}
```

`total` is declared inside the outer loop, so it starts at `0` for every shop.

```text
input        what happens                  output
2            t = 2
3  5 1 4     n = 3, total 5, 6, 10         10
2  8 8       n = 2, total 8, 16            16
```

![Input text flows through standard input into your program, and only what cout writes reaches the judge, while cerr goes to your screen.](../figures/00-02-pipes.svg "Only standard output is compared")

To run it yourself, save the code as `shop.cpp` and the input as `in.txt`, then in the Ubuntu (WSL) terminal:

```text
g++ -std=c++20 -O2 -Wall shop.cpp -o shop
./shop < in.txt
```

The first line **compiles**: it turns your C++ into a runnable file called `shop`. The `<` sends `in.txt` to standard input, which is what a judge does.

## 5. Trade-offs and misconceptions

- **"I must read everything before printing anything."** No. Output is kept apart from input, so you can answer each case as you go.
- **"Debug prints are harmless."** A `cout` debug line becomes part of your answer. Use `cerr`, which writes to a second stream, **standard error**. It shows on your screen and is not your answer. Still remove it before submitting, because printing takes time.
- **`endl` or `'\n'`?** Both end a line. `endl` also **flushes**: it forces the waiting output out at once, which is slow when repeated many times. Use `'\n'`.

You will often see these two lines at the top of `main`:

```cpp
ios::sync_with_stdio(false);
cin.tie(nullptr);
```

They make reading and writing faster on large inputs. After them, use only `cin` and `cout`, never `scanf` or `printf`. They cannot rescue an algorithm that is too slow.

Problems where the judge answers your questions while you run are called **interactive**. They need flushing, and this Track does not use them yet.

## 6. Knowledge Check

1. In the shop program, `total` is moved above `while (t--)`. For the traced input, what is printed now?
2. The input is `3`, then `1 2`, `3 4`, `5 6` on separate lines. Your program has no `t` loop and does `cin >> a >> b`. Which values do `a` and `b` get?
3. Why does `cerr << "here"` not make a correct answer wrong, when `cout << "here"` does?

## 7. Micro-exercise

Write a program that reads `t`, and for each case reads three integers and prints the largest. Run it with `<` on a file with 4 cases that you write, including one with negative numbers and one with a tie. A good answer shows the file, the command and the exact output.

## 8. Feedback and correction

Send your code, input file and output with `READY`. Your instructor will change the input shape, for example by putting a count before each case. If you declared your running value outside the loop, fix that first.
