"""
stack.py
A simple Stack (LIFO) built on a Python list.
Used by: iterative Tower of Hanoi (pegs), iterative tree traversals,
and the "path rebuild" step in Dijkstra.
"""


class Stack:
    def __init__(self):
        self._items = []

    def push(self, item):
        """Add an item on top. O(1)."""
        self._items.append(item)

    def pop(self):
        """Remove and return the top item. O(1)."""
        if self.is_empty():
            raise IndexError("pop from empty stack")
        return self._items.pop()

    def peek(self):
        """Look at the top item without removing it. O(1)."""
        if self.is_empty():
            raise IndexError("peek from empty stack")
        return self._items[-1]

    def is_empty(self):
        return len(self._items) == 0

    def size(self):
        return len(self._items)

    def to_list(self):
        """Bottom -> top copy, handy for printing."""
        return list(self._items)

    def __repr__(self):
        return f"Stack({self._items})"
