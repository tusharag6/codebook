---
sidebar_label: "05 · Grids as graphs"
mdx:
  format: md
---

# Lesson 05 — The map is the graph

> **Chapter 08** · **Phase 1** · **Estimated time**: 25 min

## 1. Escaping the maze
A maze is `1,000` by `1,000` characters. Pia must find the fewest steps from `A` to the nearest exit while avoiding walls `#`. There is no edge list. Where are the nodes and edges?

## 2. Why no edge list?
Each open cell is a node. It has an edge to the open cells above, below, left and right. The edges are computed when needed, so only the grid is stored.

## 3. Visiting neighbours
```cpp
int dr[4] = {-1, 1, 0, 0};
int dc[4] = {0, 0, -1, 1};

for (int k = 0; k < 4; k++) {
    int r = cr + dr[k], c = cc + dc[k];
    if (r < 0 || r >= h || c < 0 || c >= w) continue;
    if (grid[r][c] == '#' || dist[r][c] != -1) continue;
    dist[r][c] = dist[cr][cc] + 1;
    q.push({r, c});
}
```

Check the bounds **first**: the later tests read the grid. The queue holds pairs.

A `1,000 x 1,000` grid has `10^6` nodes and about `4 * 10^6` directed edges, comfortably inside a second.

## 4. Several starting points
To find for every cell its distance to the nearest of several sources, start the queue with **all** of them at distance `0`. This is **multi-source BFS**, and it costs the same as one BFS.

![A small grid with a wall and two sources where each open cell shows the distance to the nearest source.](../figures/08-05-grids-as-graphs.svg "Put every source in the queue before the first step")

```text
grid            distance to nearest F
F . . .         0 1 2 2
. # . .         1 # 2 1
. . . F         2 2 1 0
```

The top right cell is two steps from the lower `F`, closer than three steps from the upper one. No cell needs to know which source reached it: the first arrival is the nearest.

Running a separate BFS from each of `k` sources would cost `k` times as much, up to `10^12` here.

With two spreading things, such as fire and a person, compute the fire's arrival time for every cell first. The person may enter a cell only if arriving strictly earlier, if the statement says they cannot share a cell with fire.

The starting cells of a maze question are found while reading the grid: note the position of `A`, and mark every exit. When the goal is "any exit on the border", there is no need for a second search. Run one BFS from `A` and stop at the first border cell taken from the queue, since cells come out in order of distance. If the queue empties first, no exit is reachable, and the program prints whatever the statement asks for in that case.

## 5. Trade-offs and misconceptions
- **"Build an adjacency list from the grid."** It costs memory and code for nothing.
- **"DFS is fine for distances."** It is fine for counting rooms, not for fewest steps.
- **"Recursion is safe on any grid."** A DFS on `10^6` cells can overflow the call stack. A queue cannot.
- **Trade-off:** storing distances in a grid of `int` costs 4 MB here. If you only need reachability, mark the grid itself.

Diagonal moves, if allowed, add four more entries to the direction arrays. Read which moves the statement permits.

## 6. Knowledge Check

1. In a `3 x 4` grid with no walls, what is the fewest number of steps between opposite corners?
2. Why must the bounds test come before the wall test?
3. How does adding all exits to the queue at the start change the number of cells visited?

## 7. Micro-exercise

Count the rooms in a floor plan: groups of `.` joined by up, down, left, right. Test on a plan with two rooms touching only at a corner. A good answer says why that counts as two.

## 8. Feedback and correction

Send code and plan with `READY`. Your instructor will ask for the largest room's size. If your program crashed on a large empty grid, say which structure you used.
