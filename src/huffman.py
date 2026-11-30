"""
huffman.py  -  Problem 3 (Huffman Coding)

Symbols a,b,c,d,e with frequencies 2, 4, 8, 16, 16.

Algorithm (greedy):
  1. Put every symbol in a min-priority queue (heap) keyed by frequency.
  2. Repeat: remove the two smallest, join them under a new parent whose
     frequency is their sum, push the parent back.
  3. When one tree is left it is the Huffman tree.
  4. Left edge = 0, right edge = 1. Read the codes from root to leaf.
Encoded length = sum(frequency x code length).
"""
import heapq
from itertools import count


class HNode:
    def __init__(self, freq, symbol=None, left=None, right=None):
        self.freq = freq
        self.symbol = symbol
        self.left = left
        self.right = right


def build_huffman(freqs, verbose=True):
    tie = count()                      # tie-breaker keeps ordering stable
    heap = [(f, next(tie), HNode(f, s)) for s, f in freqs.items()]
    heapq.heapify(heap)
    step = 1
    while len(heap) > 1:
        f1, _, n1 = heapq.heappop(heap)
        f2, _, n2 = heapq.heappop(heap)
        parent = HNode(f1 + f2, None, n1, n2)
        heapq.heappush(heap, (parent.freq, next(tie), parent))
        if verbose:
            a = n1.symbol or f"[{n1.freq}]"
            b = n2.symbol or f"[{n2.freq}]"
            print(f"  Step {step}: take {a}({f1}) and {b}({f2})"
                  f" -> new node [{parent.freq}]")
        step += 1
    return heap[0][2]


def make_codes(node, prefix="", table=None):
    if table is None:
        table = {}
    if node.symbol is not None:
        table[node.symbol] = prefix or "0"
    else:
        make_codes(node.left, prefix + "0", table)
        make_codes(node.right, prefix + "1", table)
    return table


def encode(text, table):
    return "".join(table[ch] for ch in text)


def decode(bits, root):
    out, node = [], root
    for b in bits:
        node = node.left if b == "0" else node.right
        if node.symbol is not None:
            out.append(node.symbol)
            node = root
    return "".join(out)


def run():
    print("=" * 60)
    print("PROBLEM 3: HUFFMAN CODING")
    print("=" * 60)
    freqs = {"a": 2, "b": 4, "c": 8, "d": 16, "e": 16}
    print("Frequencies:", freqs)
    print("\nBuilding the tree:")
    root = build_huffman(freqs)
    table = make_codes(root)

    print("\nSymbol  Freq  Code   Length  Freq x Length")
    total = 0
    for s in sorted(freqs):
        freq_bits = freqs[s] * len(table[s])
        total += freq_bits
        print(f"  {s}     {freqs[s]:>3}   {table[s]:<6} {len(table[s]):>4}    {freq_bits:>6}")
    n_chars = sum(freqs.values())
    fixed = 3 * n_chars
    print(f"\nTotal characters         : {n_chars}")
    print(f"Huffman encoded length   : {total} bits")
    print(f"Fixed 3-bit code length  : {fixed} bits")
    print(f"Bits saved               : {fixed - total} ({(fixed - total) / fixed:.1%})")

    sample = "".join(s * f for s, f in freqs.items())
    bits = encode(sample, table)
    print(f"\nCheck: encoded file really has {len(bits)} bits "
          f"and decodes back correctly: {decode(bits, root) == sample}")
    return table, total


if __name__ == "__main__":
    run()
