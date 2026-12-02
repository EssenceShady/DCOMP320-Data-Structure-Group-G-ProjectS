"""
tower_of_hanoi.py  -  Problem 1 (Recursion)

Recursive idea:
  To move n disks from SOURCE to TARGET using SPARE:
    1. move n-1 disks  SOURCE -> SPARE   (TARGET is the helper)
    2. move disk n     SOURCE -> TARGET
    3. move n-1 disks  SPARE  -> TARGET  (SOURCE is the helper)
  Base case: n == 0, do nothing.
Minimum number of moves = 2^n - 1.
"""
from stack import Stack


def hanoi(n, source, target, spare, moves):
    """Recursive solver. Appends (disk, from, to) tuples to `moves`."""
    if n == 0:                                   # base case
        return
    hanoi(n - 1, source, spare, target, moves)   # step 1
    moves.append((n, source, target))            # step 2
    hanoi(n - 1, spare, target, source, moves)   # step 3


def solve(n, source="A", target="C", spare="B"):
    moves = []
    hanoi(n, source, target, spare, moves)
    return moves


def show_steps(n, source="A", target="C", spare="B"):
    """Print every move AND the state of the three pegs after it."""
    pegs = {source: Stack(), spare: Stack(), target: Stack()}
    for disk in range(n, 0, -1):                 # biggest disk goes in first
        pegs[source].push(disk)

    def draw():
        return "   ".join(f"{p}:{pegs[p].to_list()}" for p in sorted(pegs))

    print(f"\nStart              {draw()}")
    moves = solve(n, source, target, spare)
    for i, (disk, frm, to) in enumerate(moves, 1):
        moved = pegs[frm].pop()
        assert moved == disk                      # sanity check
        if pegs[to].size() and pegs[to].peek() < moved:
            raise ValueError("illegal move: big disk on small disk")
        pegs[to].push(moved)
        print(f"Move {i:>3}: disk {disk} {frm} -> {to}   {draw()}")
    print(f"\nTotal moves = {len(moves)}  (formula 2^{n} - 1 = {2**n - 1})")
    return moves


def read_disks():
    """Ask until the answer is a whole number from 1 to 10.

    Returns None when the user types b/back or the input ends, which sends
    them back to the menu. str.isdigit() is not enough here: characters such
    as '²' pass isdigit() but int() rejects them, and a 5000-digit string is
    past Python's int-conversion limit. Both used to crash the program.
    """
    while True:
        try:
            raw = input("Enter number of disks n (1-10): ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return None
        if raw.lower() in ("b", "back"):
            print("Back to the menu.")
            return None
        try:
            n = int(raw)
        except ValueError:
            n = None
        if n is not None and 1 <= n <= 10:
            return n
        print("Please type a whole number from 1 to 10, or b to go back.")


def run(n=None):
    """Print one full Hanoi run. `n` lets the GUI skip the disk prompt."""
    print("=" * 60)
    print("PROBLEM 1: TOWER OF HANOI (Recursion)")
    print("=" * 60)
    if n is None:
        n = read_disks()
        if n is None:
            return
    show_steps(n)


if __name__ == "__main__":
    run()
