"""
tree_traversals.py  -  Problem 2 (Binary Trees)

The tree in the brief is a PERFECT binary tree with 31 nodes numbered
level by level (1 at the top, 16..31 at the bottom).
Node k has children 2k (left) and 2k+1 (right).

Four traversals:
  Pre-order   : Root, Left, Right
  In-order    : Left, Root, Right
  Post-order  : Left, Right, Root
  Level-order : row by row, left to right (uses a QUEUE)
Each traversal is written two ways: recursive and iterative (using our Stack).
"""
from collections import deque
from stack import Stack


class Node:
    def __init__(self, value):
        self.value = value
        self.left = None
        self.right = None


def build_tree(last=31):
    """Build the tree from the brief: nodes 1..31, level order."""
    nodes = {v: Node(v) for v in range(1, last + 1)}
    for v in range(1, last + 1):
        if 2 * v <= last:
            nodes[v].left = nodes[2 * v]
        if 2 * v + 1 <= last:
            nodes[v].right = nodes[2 * v + 1]
    return nodes[1]


# ---------- recursive versions ----------
def preorder(node, out):
    if node:
        out.append(node.value)
        preorder(node.left, out)
        preorder(node.right, out)
    return out


def inorder(node, out):
    if node:
        inorder(node.left, out)
        out.append(node.value)
        inorder(node.right, out)
    return out


def postorder(node, out):
    if node:
        postorder(node.left, out)
        postorder(node.right, out)
        out.append(node.value)
    return out


# ---------- iterative versions (explicit Stack) ----------
def preorder_iter(root):
    out, st = [], Stack()
    if root:
        st.push(root)
    while not st.is_empty():
        node = st.pop()
        out.append(node.value)
        if node.right:
            st.push(node.right)       # right first so left pops first
        if node.left:
            st.push(node.left)
    return out


def inorder_iter(root):
    out, st, cur = [], Stack(), root
    while cur or not st.is_empty():
        while cur:
            st.push(cur)
            cur = cur.left
        cur = st.pop()
        out.append(cur.value)
        cur = cur.right
    return out


def postorder_iter(root):
    out, st, last = [], Stack(), None
    cur = root
    while cur or not st.is_empty():
        if cur:
            st.push(cur)
            cur = cur.left
        else:
            top = st.peek()
            if top.right and last is not top.right:
                cur = top.right
            else:
                out.append(top.value)
                last = st.pop()
    return out


# ---------- level order (Queue) ----------
def levelorder(root):
    out, q = [], deque()
    if root:
        q.append(root)
    while q:
        node = q.popleft()
        out.append(node.value)
        if node.left:
            q.append(node.left)
        if node.right:
            q.append(node.right)
    return out


def print_tree(root):
    """Print the tree level by level so the structure is visible."""
    level, q = 1, deque([root])
    while q:
        row = [q.popleft() for _ in range(len(q))]
        print(f"  Level {level}: " + "  ".join(str(n.value) for n in row))
        for n in row:
            if n.left:
                q.append(n.left)
            if n.right:
                q.append(n.right)
        level += 1


def run():
    print("=" * 60)
    print("PROBLEM 2: BINARY TREE TRAVERSALS")
    print("=" * 60)
    root = build_tree()
    print("Tree structure (from the brief):")
    print_tree(root)

    results = {
        "Pre-order   (Root, Left, Right)": (preorder(root, []), preorder_iter(root)),
        "In-order    (Left, Root, Right)": (inorder(root, []), inorder_iter(root)),
        "Post-order  (Left, Right, Root)": (postorder(root, []), postorder_iter(root)),
    }
    print()
    for name, (rec, itr) in results.items():
        print(f"{name}\n  {rec}")
        print(f"  recursive == iterative : {rec == itr}\n")
    print(f"Level-order (row by row)\n  {levelorder(root)}")


if __name__ == "__main__":
    run()
