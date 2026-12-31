---
sidebar_label: "01 · Vectors"
mdx:
  format: md
---

# Lesson 01 — A list that grows

> **Chapter 02** · **Phase 1** · **Estimated time**: 20 min

## 1. How big should the array be?
Omar reads a list of orders until a `0` appears. The statement does not say how many there are. Omar declares `int a[1000]`, and the judge sends 5,000 orders. The program crashes. What should hold a list whose size you only learn while running?

## 2. Why a vector?
An ordinary array has a size fixed when you write it. A guess that is too small breaks, and a guess that is too large wastes memory and hides bugs.

A **vector** is a list that stores its own size and can grow. It comes from the standard library, the code that ships with C++.

## 3. The operations you will use
```cpp
vector<int> v;            // empty
v.push_back(7);           // add at the end
v.push_back(3);
cout << v.size();         // 2
cout << v[0];             // 7, positions start at 0
v.pop_back();             // remove the last
vector<int> w(5, -1);     // five items, each -1
```

`push_back` costs `O(1)` on average. Now and then the vector moves everything to a larger block of memory, but over many additions that averages out.

Inserting or erasing at the **front** shifts every later item, so it costs `O(n)`. Doing that for every item is `O(n^2)`.

A two-dimensional grid is a vector of vectors:

```cpp
vector<vector<char>> g(rows, vector<char>(cols, '.'));
```

A function that only reads a vector should take it as `const vector<int>& v`. The `&` means no copy is made. Without it, each call copies all items.

## 4. Reading until a marker
Orders `4 9 2 0`, where `0` ends the list and is not an order.

```cpp
vector<int> orders;
int x;
while (cin >> x && x != 0) orders.push_back(x);
for (int i = (int)orders.size() - 1; i >= 0; i--)
    cout << orders[i] << ' ';
```

![A vector grows from one to three items as orders are read, then is printed from the last position to the first.](../figures/02-01-vectors.svg "push_back adds at the end, and valid positions stay 0 to size minus 1")

```text
read 4   orders = [4]
read 9   orders = [4, 9]
read 2   orders = [4, 9, 2]
read 0   stop
print    2 9 4
```

The loop printing backwards starts at `size() - 1`, the last valid position, and includes position `0`. The `(int)` matters, as Lesson 04 of Chapter 01 explained: on an empty list the value is then `-1` and the loop does not run.

## 5. Trade-offs and misconceptions
- **"`v[i]` creates the item if it is missing."** It does not. Reading or writing past the end is undefined behaviour. Grow with `push_back` or `resize`.
- **"Vectors are much slower than arrays."** For the same accesses they are about as fast with optimisation on.
- **"`v.clear()` frees the memory."** It sets the size to `0` and may keep the block for reuse.
- **Trade-off:** `push_back` is flexible. When you know `n`, `vector<int> v(n)` and reading into positions is shorter and avoids regrowth.

Indices you keep into a vector stay valid after `push_back`. References and iterators, which point at an item's place in memory, may not, because the block can move.

## 6. Knowledge Check

1. After `vector<int> v(3); v.push_back(5);`, what is `v.size()` and what are the four values?
2. A program removes the first item with `v.erase(v.begin())` until the vector is empty, starting with `100,000` items. Estimate the number of item moves.
3. Why can a function taking `vector<int> v` make a fast solution time out when it is called `n` times?

## 7. Micro-exercise

Read `n` numbers and print only those larger than the one before them, in order. Use `push_back` to collect the results, then print the count first. Run it on a strictly falling list and on a list of one item. A good answer shows both outputs.

## 8. Feedback and correction

Send the code and outputs with `READY`. Your instructor will ask for the results in reverse order without a second vector. If you wrote `v[0]` into an empty vector, look at what `size()` was.
