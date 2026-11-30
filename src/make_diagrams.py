"""
make_diagrams.py - draws every diagram used in the report (PNG files in ../diagrams).
Run:  python make_diagrams.py     (needs matplotlib)
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle

import tower_of_hanoi, tree_traversals, huffman, graphs

OUT = os.path.join(os.path.dirname(__file__), "..", "diagrams")
os.makedirs(OUT, exist_ok=True)


# ------------------------------------------------ Tower of Hanoi
def hanoi_diagram(n=3):
    moves = tower_of_hanoi.solve(n)
    pegs = {"A": list(range(n, 0, -1)), "B": [], "C": []}
    states = [("Start", {k: list(v) for k, v in pegs.items()})]
    for i, (d, f, t) in enumerate(moves, 1):
        pegs[f].pop(); pegs[t].append(d)
        states.append((f"Move {i}: disk {d} {f}->{t}", {k: list(v) for k, v in pegs.items()}))
    cols = 4
    rows = (len(states) + cols - 1) // cols
    fig, axes = plt.subplots(rows, cols, figsize=(12, 3.1 * rows))
    colors = ["#e4572e", "#f3a712", "#29335c", "#4a7c59"]
    for ax, (title, st) in zip(axes.flat, states):
        ax.set_xlim(0, 9); ax.set_ylim(0, n + 1.6); ax.axis("off")
        ax.set_title(title, fontsize=10)
        ax.add_patch(Rectangle((0.2, 0.2), 8.6, 0.15, color="#555"))
        for p, x in zip("ABC", (1.5, 4.5, 7.5)):
            ax.add_patch(Rectangle((x - 0.07, 0.35), 0.14, n + 0.9, color="#888"))
            ax.text(x, n + 1.35, p, ha="center", fontsize=11, weight="bold")
            for lvl, disk in enumerate(st[p]):
                w = 0.6 + 0.6 * disk
                ax.add_patch(Rectangle((x - w / 2, 0.35 + lvl * 0.6), w, 0.5,
                                       color=colors[(disk - 1) % 4], ec="black"))
                ax.text(x, 0.45 + lvl * 0.6, str(disk), ha="center", color="white", fontsize=9)
    for ax in list(axes.flat)[len(states):]:
        ax.axis("off")
    fig.suptitle(f"Tower of Hanoi, n = {n} disks ({len(moves)} moves)", fontsize=13)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "hanoi_n3.png"), dpi=150)
    plt.close(fig)


# ------------------------------------------------ Binary tree
def tree_positions(last=31):
    pos = {}
    depth = 5
    for k in range(1, last + 1):
        level = k.bit_length() - 1
        idx = k - 2 ** level
        width = 2 ** level
        pos[k] = ((idx + 0.5) / width * 32, -level * 2)
    return pos


def draw_tree(order=None, title="", fname="tree.png"):
    pos = tree_positions()
    fig, ax = plt.subplots(figsize=(14, 5))
    for k in range(1, 32):
        for c in (2 * k, 2 * k + 1):
            if c <= 31:
                ax.plot([pos[k][0], pos[c][0]], [pos[k][1], pos[c][1]], color="#777", lw=1, zorder=1)
    rank = {v: i + 1 for i, v in enumerate(order)} if order else {}
    for k, (x, y) in pos.items():
        ax.add_patch(Circle((x, y), 0.55, fc="#fff3b0" if not order else "#cfe8ff", ec="black", zorder=3))
        ax.text(x, y, str(k), ha="center", va="center", fontsize=9, weight="bold", zorder=4)
        if order:
            ax.text(x, y - 0.95, str(rank[k]), fontsize=8, color="#d62828",
                    weight="bold", zorder=5, ha="center")
    ax.set_xlim(-0.5, 32.5); ax.set_ylim(-9.9, 1.2); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(title, fontsize=12)
    if order:
        ax.text(0, -9.7, "Black number = node label.  Red number = order in which the node is visited.",
                fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, fname), dpi=150)
    plt.close(fig)


def tree_diagrams():
    root = tree_traversals.build_tree()
    draw_tree(None, "Binary tree from the brief (31 nodes)", "tree_structure.png")
    draw_tree(tree_traversals.preorder(root, []), "Pre-order traversal (Root, Left, Right)", "tree_preorder.png")
    draw_tree(tree_traversals.inorder(root, []), "In-order traversal (Left, Root, Right)", "tree_inorder.png")
    draw_tree(tree_traversals.postorder(root, []), "Post-order traversal (Left, Right, Root)", "tree_postorder.png")
    draw_tree(tree_traversals.levelorder(root), "Level-order traversal (row by row)", "tree_levelorder.png")


# ------------------------------------------------ Huffman tree
def huffman_diagram():
    freqs = {"a": 2, "b": 4, "c": 8, "d": 16, "e": 16}
    root = huffman.build_huffman(freqs, verbose=False)
    codes = huffman.make_codes(root)
    pos = {}
    leaf_x = [0]

    def layout(node, depth):
        if node.symbol is not None:
            pos[id(node)] = (leaf_x[0], -depth * 1.8)
            leaf_x[0] += 1.6
        else:
            layout(node.left, depth + 1)
            layout(node.right, depth + 1)
            pos[id(node)] = ((pos[id(node.left)][0] + pos[id(node.right)][0]) / 2, -depth * 1.8)

    layout(root, 0)
    fig, ax = plt.subplots(figsize=(9, 6))

    def draw(node):
        x, y = pos[id(node)]
        for child, bit in ((node.left, "0"), (node.right, "1")):
            if child:
                cx, cy = pos[id(child)]
                ax.plot([x, cx], [y, cy], color="#444", zorder=1)
                ax.text((x + cx) / 2 + (-0.12 if bit == "0" else 0.12), (y + cy) / 2 + 0.1, bit,
                        color="#d62828", weight="bold", fontsize=12, ha="center")
                draw(child)
        label = f"{node.symbol}\n{node.freq}" if node.symbol else str(node.freq)
        ax.add_patch(Circle((x, y), 0.45, fc="#cfe8ff" if node.symbol else "#fff3b0", ec="black", zorder=3))
        ax.text(x, y, label, ha="center", va="center", fontsize=9, weight="bold", zorder=4)
        if node.symbol:
            ax.text(x, y - 0.8, f"code {codes[node.symbol]}", ha="center", fontsize=9, color="#1b5e20")

    draw(root)
    ax.set_xlim(-1, leaf_x[0]); ax.set_ylim(-9.2, 1); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Huffman tree (left edge = 0, right edge = 1)")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "huffman_tree.png"), dpi=150)
    plt.close(fig)


# ------------------------------------------------ Graphs
FIG1_POS = {"A": (280, 270), "B": (450, 265), "C": (625, 265), "D": (380, 355), "E": (525, 355),
            "F": (230, 435), "G": (320, 440), "H": (430, 440), "I": (525, 440), "J": (625, 440),
            "K": (375, 520), "L": (625, 520)}
FIG2_POS = {"A": (305, 720), "B": (430, 725), "C": (565, 735), "D": (380, 805), "E": (465, 815),
            "F": (630, 815), "G": (465, 893), "H": (550, 893), "I": (395, 958), "J": (580, 962)}


def draw_graph(vertices, edges, pos, highlight, color, title, fname, extra=""):
    hl = {frozenset((u, v)) for u, v in highlight}
    fig, ax = plt.subplots(figsize=(8.5, 5.4))
    for u, v, w in edges:
        (x1, y1), (x2, y2) = pos[u], pos[v]
        on = frozenset((u, v)) in hl
        ax.plot([x1, x2], [-y1, -y2], color=color if on else "#9a9a9a",
                lw=3.4 if on else 1.3, zorder=1)
        ax.text((x1 + x2) / 2, -(y1 + y2) / 2, str(w), fontsize=10, ha="center", va="center",
                zorder=3, bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none"))
    for v in vertices:
        x, y = pos[v]
        ax.add_patch(Circle((x, -y), 17, fc="#cfe8ff", ec="black", zorder=4))
        ax.text(x, -y, v, ha="center", va="center", weight="bold", zorder=5)
    xs = [p[0] for p in pos.values()]; ys = [-p[1] for p in pos.values()]
    ax.set_xlim(min(xs) - 40, max(xs) + 40); ax.set_ylim(min(ys) - 40, max(ys) + 40)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(title + (f"\n{extra}" if extra else ""), fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, fname), dpi=150)
    plt.close(fig)


def graph_diagrams():
    for tag, name, V, E, P, goal in (("fig1", "Figure 1", graphs.FIG1_VERTICES, graphs.FIG1_EDGES, FIG1_POS, "L"),
                                     ("fig2", "Figure 2", graphs.FIG2_VERTICES, graphs.FIG2_EDGES, FIG2_POS, None)):
        draw_graph(V, E, P, [], "#000", f"{name} - original graph", f"{tag}_graph.png")
        dist, prev = graphs.dijkstra(V, E, "A", verbose=False)
        tree = [(v, prev[v]) for v in V if prev[v]]
        draw_graph(V, E, P, tree, "#d62828", f"{name} - Dijkstra shortest-path tree from A", f"{tag}_dijkstra.png",
                   "Red edges = shortest-path tree")
        if goal:
            path = graphs.build_path(prev, goal)
            pe = list(zip(path, path[1:]))
            draw_graph(V, E, P, pe, "#d62828", f"{name} - lowest cost path A to {goal}", f"{tag}_path_A_to_{goal}.png",
                       f"{' -> '.join(path)}   (cost {dist[goal]})")
        mst, total = graphs.prim(V, E, "A", verbose=False)
        draw_graph(V, E, P, [(u, v) for u, v, _ in mst], "#1b8a3a", f"{name} - Prim's minimum spanning tree", f"{tag}_prim.png",
                   f"Green edges = MST, total cost {total}")


if __name__ == "__main__":
    hanoi_diagram(3)
    tree_diagrams()
    huffman_diagram()
    graph_diagrams()
    print("Diagrams saved in", os.path.abspath(OUT))
