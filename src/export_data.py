"""
export_data.py - runs every algorithm once and saves the results as JSON.
The Word report uses this file so that the numbers in the report always
match what the program really prints.
"""
import io, json, os, re
from contextlib import redirect_stdout

import tower_of_hanoi, tree_traversals, huffman, graphs
from stack import Stack


def captured(fn, *a, **k):
    buf = io.StringIO()
    with redirect_stdout(buf):
        res = fn(*a, **k)
    return res, buf.getvalue().splitlines()


def parse_dij(lines):
    rows = []
    for ln in lines:
        m = re.match(r"\s+Step\s+(\d+): fix (\w) \(dist\s+(\d+)\) -> (.*)", ln)
        if m:
            rows.append([m.group(1), m.group(2), m.group(3), m.group(4)])
    return rows


def parse_prim(lines):
    rows = []
    for ln in lines:
        m = re.match(r"\s+Step\s+(\d+): add edge (\w-\w) \(cost\s+(\d+)\)\s+total = (\d+)", ln)
        if m:
            rows.append(list(m.groups()))
    return rows


data = {}

# Hanoi
pegs = {"A": list(range(3, 0, -1)), "B": [], "C": []}
rows = [["Start", "-", str(pegs["A"]), str(pegs["B"]), str(pegs["C"])]]
for i, (d, f, t) in enumerate(tower_of_hanoi.solve(3), 1):
    pegs[f].pop(); pegs[t].append(d)
    rows.append([str(i), f"disk {d}: {f} to {t}", str(pegs["A"]), str(pegs["B"]), str(pegs["C"])])
data["hanoi_rows"] = rows
data["hanoi_counts"] = [[str(n), str(len(tower_of_hanoi.solve(n))), str(2 ** n - 1)] for n in range(1, 8)]

# Trees
root = tree_traversals.build_tree()
data["pre"] = tree_traversals.preorder(root, [])
data["ino"] = tree_traversals.inorder(root, [])
data["post"] = tree_traversals.postorder(root, [])
data["level"] = tree_traversals.levelorder(root)

# Huffman
freqs = {"a": 2, "b": 4, "c": 8, "d": 16, "e": 16}
tree, lines = captured(huffman.build_huffman, freqs)
codes = huffman.make_codes(tree)
data["huff_steps"] = [re.sub(r"^\s+", "", l) for l in lines]
data["huff_codes"] = [[s, str(freqs[s]), codes[s], str(len(codes[s])), str(freqs[s] * len(codes[s]))] for s in sorted(freqs)]
data["huff_total"] = sum(freqs[s] * len(codes[s]) for s in freqs)
data["huff_chars"] = sum(freqs.values())

# Graphs
for tag, V, E, goal in (("fig1", graphs.FIG1_VERTICES, graphs.FIG1_EDGES, "L"),
                        ("fig2", graphs.FIG2_VERTICES, graphs.FIG2_EDGES, None)):
    g = {}
    g["vertices"] = V
    g["matrix"] = graphs.adjacency_matrix(V, E)
    (dist, prev), lines = captured(graphs.dijkstra, V, E, "A")
    g["dij_steps"] = parse_dij(lines)
    g["dist"] = [[v, str(dist[v]), " -> ".join(graphs.build_path(prev, v))] for v in V if v != "A"]
    (mst, total), lines = captured(graphs.prim, V, E, "A")
    g["prim_steps"] = parse_prim(lines)
    g["mst_total"] = total
    if goal:
        g["goal_path"] = " -> ".join(graphs.build_path(prev, goal))
        g["goal_cost"] = dist[goal]
    data[tag] = g

out = os.path.join(os.path.dirname(__file__), "..", "report", "data.json")
json.dump(data, open(out, "w"), indent=1)
print("saved", out)
