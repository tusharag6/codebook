---
sidebar_label: "03 · Linked lists"
mdx:
  format: md
---

# Lesson 03 — How do you take one item out of the middle?

> **Chapter 10** · **Phase 1** · **Estimated time**: 45 min

## 1. PulseShop incident

PulseShop keeps delivery stops in an array, in driving order. When a customer cancels, the program finds the stop, removes it and moves every later stop one place forward. With 12 stops nobody notices. An array of 30,000 entries now does this hundreds of times per second, and the removal itself has become slow.

The removed stop had only two neighbours. Why did thousands of others have to move?

## 2. Why is an array awkward here?

Lesson 02 ended with a problem: finding the least recently used item by asking every resident takes longer as the cache grows. A structure that keeps items in order, and lets you move one cheaply, avoids that. This Lesson builds the pieces on a different example, delivery stops.

An array keeps items at numbered positions. “Give me item 500” is quick. Removing item 500 changes the number of every later item, and that is work for each of them. Finding an item by its name is separate work. Without a better way, you look at one item after another. Both jobs are O(n), as in Lesson 02.

If the order changes often, store who stands beside whom instead of a number.

For example, `["north", "market", "museum", "harbor"]` has positions 0 to 3. Removing the item at position 1 moves museum to position 1 and harbor to position 2.

## 3. Items that know their neighbours

A **linked list** keeps each item in its own small object, called a **node**. In a **doubly linked list** every node refers to the node before it and the node after it. The first node has nothing before it and the last has nothing after it, so those references are `null`. The list itself remembers which node is first and which is last.

A **reference** is what a JavaScript variable holds when you assign an object to it. No copy is made. Two variables can refer to the same node.

```ts
type Stop = { name: string; previous: Stop | null; next: Stop | null };

const north: Stop = { name: "north", previous: null, next: null };
const market: Stop = { name: "market", previous: north, next: null };
north.next = market;

let here: Stop | null = north;
while (here) {
  console.log(here.name); // north, then market
  here = here.next;
}
```

**Reading the TypeScript.** `type Stop = {...}` describes the shape of a node: a name and two references. `Stop | null` means "a node or nothing". `while (here)` repeats as long as `here` is a node. `here = here.next` steps to the neighbour. `const` names a variable that will not be pointed at a different value (the fields of an object can still change), `let` names one that may, `console.log(...)` prints, and `//` starts a comment that the program ignores.

**References, slowly.**

```ts
const a = { name: "north" };
const b = a;            // no copy: a and b refer to the same object
b.name = "south";
console.log(a.name);    // south
```

So when the code says `north.next = market`, it does not put a copy of market inside north. It makes north point at the one market node that exists.

A **hash map** finds the value for a key without looking through all entries. JavaScript’s `Map` fills this role (the language only promises better than looking through everything on average; common engines use hash tables), and a value can be a reference to a node. A map can answer “where is it?”. A list can answer “who is beside it?”.

How quick is a map? Two words describe its cost. An **expected** cost assumes that the keys spread well inside the map. An **amortized** cost spreads a rare expensive step, such as growing the map, over many cheap ones. “Expected amortized O(1)” means that, averaged over many calls and with keys that spread well, the cost per call does not grow with the number of entries. A single call can still take longer.

**Why use both a map and a list.** Each is weak where the other is strong. A map finds a named entry quickly but does not, by itself, give you the neighbours in an order you can rearrange. A list knows the neighbours but has to walk to find a name. Task 1 asks you to work out how the two cooperate.

## 4. Remove one stop

The order is north, market, museum, harbor. You hold a reference to the museum node and remove it.

```text
Middle removal (remove museum):
Before:  first -> [north] <-> [market] <-> [museum] <-> [harbor] <- last
After:   first -> [north] <-> [market] <--------------> [harbor] <- last
                  market.next = harbor;   harbor.previous = market

End removal (remove harbor):
Before:  first -> [north] <-> [market] <-> [harbor] <- last
After:   first -> [north] <-> [market] <- last
                  market.next = null;     last = market

Single-node removal (remove only stop):
Before:  first -> [solo] <- last
After:   first -> null    last -> null
```

| Node | Before: previous, next | After: previous, next |
| --- | --- | --- |
| north | null, market | null, market |
| market | north, **museum** | north, **harbor** |
| museum | market, harbor | no longer in the list |
| harbor | **museum**, null | **market**, null |

Two references change, in a list of four or of 30,000. In an array of 30,000, removing the item at position 10,000 moves 19,999 others.

![Four linked nodes: north, market, museum, harbor. After the removal market.next points past museum to harbor, and harbor.previous points back to market. The other references stay as they were.](../figures/10-03-unlink.svg "Blue shows the only two references that change. Everything to the left of market and to the right of harbor stays untouched.")

**Why no other node is touched.** harbor does not care how many nodes stand before it. It only records its own neighbours. That is why the work stays the same for a list of any length, provided you already hold the node you want to remove.

The ends need care. Remove harbor next. There is no node after it, so the list’s own record of its last node has to change to market, and `market.next` becomes `null`. Removing the first node works the same way in reverse: update `first` to the next node and clear that node’s `previous`. When only one node remains, removing it leaves both `first` and `last` as `null`.

To check a list, walk it twice, forward from the first node and backward from the last. The two walks must print the same names in opposite order.

## 5. Trade-offs and misconceptions

- **There is no quick “item 500”.** You have to walk there from one end.
- **Finding counts too.** Walking the list to find the museum is O(n), even if the removal afterwards is not.
- **A forgotten reference hides.** One walk still looks right, and the fault shows up later.
- **A removed node keeps its old references.** Set both again before you use the node elsewhere.
- **Each node costs memory** for two references in addition to its content.

## 6. Knowledge Check

1. Insert park between market and museum in the original four stops. List every reference that has to be set or changed.
2. A teammate removes museum and updates only `next` references. What does the forward walk print, and what does the backward walk print?
3. You know only the name “museum”, and you have no map. What does the removal cost with 30,000 stops, and which part of the work causes that?

## 7. Micro-exercise

Save the example as `stops.ts` in a folder outside the repository and start it with `node stops.ts`. Add museum and a `last` variable that points at the final node, then print both walks. Remove market by assigning references by hand, then print both walks again. You are done when the walks mirror each other both times. On paper, say which references change if you remove the first stop from a two-stop list.

## 8. Feedback and correction

Send your output and answers with `READY`. The instructor will check both ends of the list and ask which reference you would forget first.
