"""
graphs.py  -  Problem 4 (Dijkstra's and Prim's algorithms)

Both figures from the brief are stored as weighted, undirected edge lists.
Dijkstra : shortest path from a start vertex to every other vertex.
Prim     : minimum spanning tree (cheapest set of edges joining all vertices).
"""
import heapq
from stack import Stack

INF = float("inf")

# Figure 1  (vertices A..L, 19 edges)
FIG1_VERTICES = list("ABCDEFGHIJKL")
FIG1_EDGES = [
    ("A", "D", 4), ("B", "D", 8), ("B", "C", 2), ("C", "E", 5),
    ("C", "J", 10), ("D", "F", 6), ("D", "G", 3), ("D", "K", 6),
    ("D", "H", 9), ("E", "H", 4), ("E", "I", 9), ("E", "J", 2),
    ("F", "G", 1), ("F", "K", 7), ("G", "K", 4), ("H", "K", 6),
    ("H", "I", 3), ("I", "J", 7), ("J", "L", 1),
]

# Figure 2  (vertices A..J, 19 edges)
FIG2_VERTICES = list("ABCDEFGHIJ")
FIG2_EDGES = [
    ("A", "B", 2), ("A", "D", 15), ("A", "I", 9), ("B", "C", 3),
    ("B", "D", 5), ("B", "E", 17), ("C", "E", 12), ("C", "F", 18),
    ("D", "E", 4), ("D", "G", 6), ("E", "F", 13), ("E", "G", 11),
    ("E", "H", 7), ("F", "H", 14), ("G", "H", 19), ("G", "I", 8),
    ("G", "J", 1), ("H", "J", 16), ("I", "J", 1),
]


def adjacency_matrix(vertices, edges):
    idx = {v: i for i, v in enumerate(vertices)}
    n = len(vertices)
    m = [[0] * n for _ in range(n)]
    for u, v, w in edges:
        m[idx[u]][idx[v]] = w
        m[idx[v]][idx[u]] = w
    return m


def print_matrix(vertices, m):
    print("     " + "".join(f"{v:>4}" for v in vertices))
    for v, row in zip(vertices, m):
        print(f"  {v}  " + "".join(f"{x:>4}" if x else "   -" for x in row))


def adjacency_list(vertices, edges):
    adj = {v: [] for v in vertices}
    for u, v, w in edges:
        adj[u].append((v, w))
        adj[v].append((u, w))
    return adj


def dijkstra(vertices, edges, start, verbose=True):
    adj = adjacency_list(vertices, edges)
    dist = {v: INF for v in vertices}
    prev = {v: None for v in vertices}
    dist[start] = 0
    done = set()
    heap = [(0, start)]
    step = 1
    while heap:
        d, u = heapq.heappop(heap)
        if u in done:
            continue
        done.add(u)
        updates = []
        for v, w in adj[u]:
            if v not in done and d + w < dist[v]:
                dist[v] = d + w
                prev[v] = u
                heapq.heappush(heap, (dist[v], v))
                updates.append(f"{v}={dist[v]}")
        if verbose:
            note = ", ".join(updates) if updates else "no updates"
            print(f"  Step {step:>2}: fix {u} (dist {d:>2}) -> {note}")
        step += 1
    return dist, prev


def build_path(prev, target):
    """Walk back from target to start with a Stack so it comes out start -> target."""
    st = Stack()
    node = target
    while node is not None:
        st.push(node)
        node = prev[node]
    path = []
    while not st.is_empty():
        path.append(st.pop())
    return path


def prim(vertices, edges, start, verbose=True):
    adj = adjacency_list(vertices, edges)
    in_tree = {start}
    heap = [(w, start, v) for v, w in adj[start]]
    heapq.heapify(heap)
    mst, total, step = [], 0, 1
    while heap and len(in_tree) < len(vertices):
        w, u, v = heapq.heappop(heap)
        if v in in_tree:
            continue
        in_tree.add(v)
        mst.append((u, v, w))
        total += w
        if verbose:
            print(f"  Step {step:>2}: add edge {u}-{v} (cost {w:>2})   total = {total}")
        step += 1
        for x, wx in adj[v]:
            if x not in in_tree:
                heapq.heappush(heap, (wx, v, x))
    return mst, total


def report_figure(name, vertices, edges, start="A", goal=None):
    print("\n" + "-" * 60)
    print(name)
    print("-" * 60)
    print("Adjacency matrix (0/- means no direct edge):")
    print_matrix(vertices, adjacency_matrix(vertices, edges))

    print("\nDijkstra from", start)
    dist, prev = dijkstra(vertices, edges, start)
    print(f"\n  Shortest distance from {start} to every vertex:")
    for v in vertices:
        if v == start:
            continue
        path = " -> ".join(build_path(prev, v))
        print(f"    {start} to {v}: cost {dist[v]:>2}   path {path}")
    if goal:
        path = build_path(prev, goal)
        print(f"\n  LOWEST COST PATH {start} to {goal}: {' -> '.join(path)}")
        print(f"  TOTAL COST: {dist[goal]}")

    print("\nPrim's minimum spanning tree from", start)
    mst, total = prim(vertices, edges, start)
    print(f"  MST edges: {[(u, v, w) for u, v, w in mst]}")
    print(f"  MST total cost: {total}")
    return dist, prev, mst, total


def run():
    print("=" * 60)
    print("PROBLEM 4: DIJKSTRA'S AND PRIM'S ALGORITHMS")
    print("=" * 60)
    report_figure("FIGURE 1", FIG1_VERTICES, FIG1_EDGES, "A", goal="L")
    report_figure("FIGURE 2", FIG2_VERTICES, FIG2_EDGES, "A")
    print("\nNote: Figure 2 has no vertex L, so the A-to-L path applies to Figure 1 only.")


if __name__ == "__main__":
    run()
