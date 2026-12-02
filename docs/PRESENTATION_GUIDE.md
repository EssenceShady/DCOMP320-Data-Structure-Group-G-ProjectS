# Individual presentation guide (25 marks)

Each member presents and runs their own part. Suggested split (change it to match what your group agrees):

| Member | Topic | Marks it supports | Runs live |
|--------|-------|-------------------|-----------|
| Mohamed Alie Kamara | Stack + Tower of Hanoi (recursion) | Stack 15, Recursion 15 | option 1 |
| Shadrach Saidu Saccoh Sesay | Tree traversals | Binary Trees 20 | option 2 |
| Musa Bayoh | Huffman coding | Binary Trees 20 | option 3 |
| Fatmata BF Conteh | Dijkstra | Graph 20 | option 4 |
| Deborah Juliet Moiforay | Prim + report and GitHub | Graph 20, Documentation 5 | option 4 + repo |


## 2-minute shape for any topic
1. The problem in one sentence.
2. The idea in one sentence (use the plain version below).
3. Run it live and point at the output.
4. Say the complexity.
5. Take questions.

Tip for the live demo: `py src/gui.py --problem graphs` opens the dashboard and brings up the Dijkstra & Prim window already showing the Figure 1 path, so there is nothing to type in front of the class. The numbers come from the same `graphs` module, so what you rehearsed is unchanged.

## Plain-language ideas and likely questions

**Stack.** Last in, first out, like a pile of plates. We used it for the Hanoi pegs, iterative traversals and rebuilding paths. Push, pop, peek are all O(1).

**Tower of Hanoi.** Move n-1 disks away, move the big one, move n-1 back. Base case n = 0. Moves = 2^n - 1, so time is O(2^n), space O(n) for recursion depth.
- Why 2^n - 1? Each extra disk doubles the moves and adds one: T(n) = 2T(n-1) + 1.
- What happens without the base case? The function never stops (RecursionError).

**Tree traversals.** Pre = root first, in = root in the middle, post = root last, level = row by row with a queue. All O(n).
- Which traversal gives sorted order for a binary search tree? In-order.
- Why a queue for level-order? We need first discovered, first visited.
- Why can recursive traversal fail on a huge tree? Deep recursion hits Python's limit; iterative with our Stack avoids that.

**Huffman.** Join the two smallest frequencies again and again. Frequent symbols get short codes. Codes: e=0, d=11, c=101, a=1000, b=1001. Length 96 bits vs 138 fixed.
- Why is no code the start of another code? Symbols are only at leaves (prefix-free).
- Why can codes differ between solutions? Ties between equal frequencies (d and e = 16). Total length stays 96.

**Dijkstra.** Always fix the closest unfinished vertex, then update its neighbours. Figure 1: A to L = A-D-H-E-J-L, cost 20. O(E log V) with a heap.
- Why does it fail with negative weights? A fixed vertex may later get a cheaper path.
- Why does Figure 2 have no A-to-L? It has no vertex L.

**Prim.** Grow a tree by adding the cheapest edge that reaches a new vertex. Figure 1 MST = 35, Figure 2 MST = 42.
- Dijkstra vs Prim? Dijkstra = shortest route from one start vertex. Prim = cheapest way to connect everything.
- How many edges in an MST? V - 1 (11 and 9 here).
