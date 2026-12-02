"""
Automated tests for the DCOMP320 final project.

Run from the project root:

    py -m unittest discover -s tests -v

The tests check the same results that are written in the report:
the 2^n - 1 move formula, the four traversals, the Huffman codes and
encoded length, the Dijkstra/Prim results for Figure 1 and Figure 2,
and that bad input is answered with feedback instead of a crash.
"""
import contextlib
import io
import os
import sys
import unittest
from unittest import mock

SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
sys.path.insert(0, SRC)

from stack import Stack                      # noqa: E402
import tower_of_hanoi as hanoi               # noqa: E402
import tree_traversals as tt                 # noqa: E402
import huffman as hf                         # noqa: E402
import graphs as gr                          # noqa: E402
import main as app                           # noqa: E402
import gui                                   # noqa: E402


class TestStack(unittest.TestCase):
    def test_lifo_order(self):
        s = Stack()
        for x in (1, 2, 3):
            s.push(x)
        self.assertEqual(s.pop(), 3)
        self.assertEqual(s.pop(), 2)
        self.assertEqual(s.peek(), 1)
        self.assertEqual(s.size(), 1)
        self.assertFalse(s.is_empty())
        self.assertEqual(s.to_list(), [1])

    def test_empty_stack_errors(self):
        s = Stack()
        self.assertTrue(s.is_empty())
        with self.assertRaises(IndexError):
            s.pop()
        with self.assertRaises(IndexError):
            s.peek()


class TestTowerOfHanoi(unittest.TestCase):
    def test_move_count_formula(self):
        for n in range(1, 9):
            self.assertEqual(len(hanoi.solve(n)), 2 ** n - 1)

    def test_every_move_is_legal_and_finished(self):
        n = 6
        pegs = {"A": list(range(n, 0, -1)), "B": [], "C": []}
        for disk, frm, to in hanoi.solve(n):
            self.assertEqual(pegs[frm][-1], disk, "must move the top disk")
            if pegs[to]:
                self.assertGreater(pegs[to][-1], disk, "big disk on small disk")
            pegs[to].append(pegs[frm].pop())
        self.assertEqual(pegs["A"], [])
        self.assertEqual(pegs["B"], [])
        self.assertEqual(pegs["C"], list(range(n, 0, -1)))

    def test_custom_pegs(self):
        moves = hanoi.solve(3, source="X", target="Z", spare="Y")
        self.assertEqual(len(moves), 7)
        self.assertEqual(moves[3], (3, "X", "Z"))
        self.assertEqual(moves[-1], (1, "X", "Z"))


class TestTreeTraversals(unittest.TestCase):
    PRE = [1, 2, 4, 8, 16, 17, 9, 18, 19, 5, 10, 20, 21, 11, 22, 23,
           3, 6, 12, 24, 25, 13, 26, 27, 7, 14, 28, 29, 15, 30, 31]
    IN = [16, 8, 17, 4, 18, 9, 19, 2, 20, 10, 21, 5, 22, 11, 23,
          1, 24, 12, 25, 6, 26, 13, 27, 3, 28, 14, 29, 7, 30, 15, 31]
    POST = [16, 17, 8, 18, 19, 9, 4, 20, 21, 10, 22, 23, 11, 5, 2,
            24, 25, 12, 26, 27, 13, 6, 28, 29, 14, 30, 31, 15, 7, 3, 1]

    def setUp(self):
        self.root = tt.build_tree()

    def collect(self, fn):
        out = []
        fn(self.root, out)
        return out

    def test_tree_has_31_nodes(self):
        def count(node):
            return 0 if node is None else 1 + count(node.left) + count(node.right)
        self.assertEqual(count(self.root), 31)

    def test_recursive_traversals(self):
        self.assertEqual(self.collect(tt.preorder), self.PRE)
        self.assertEqual(self.collect(tt.inorder), self.IN)
        self.assertEqual(self.collect(tt.postorder), self.POST)
        self.assertEqual(tt.levelorder(self.root), list(range(1, 32)))

    def test_iterative_matches_recursive(self):
        self.assertEqual(tt.preorder_iter(self.root), self.PRE)
        self.assertEqual(tt.inorder_iter(self.root), self.IN)
        self.assertEqual(tt.postorder_iter(self.root), self.POST)


class TestHuffman(unittest.TestCase):
    FREQS = {"a": 2, "b": 4, "c": 8, "d": 16, "e": 16}

    def setUp(self):
        self.root = hf.build_huffman(self.FREQS, verbose=False)
        self.codes = hf.make_codes(self.root)

    def test_expected_codes(self):
        self.assertEqual(self.codes, {"e": "0", "d": "11", "c": "101",
                                      "a": "1000", "b": "1001"})

    def test_prefix_free(self):
        words = list(self.codes.values())
        for w in words:
            for other in words:
                if w is not other:
                    self.assertFalse(other.startswith(w), f"{w} is a prefix of {other}")

    def test_encoded_length(self):
        text = "".join(s * f for s, f in self.FREQS.items())
        bits = hf.encode(text, self.codes)
        self.assertEqual(len(text), 46)
        self.assertEqual(len(bits), 96)
        self.assertEqual(len(text) * 3, 138)

    def test_decode_round_trip(self):
        text = "eabccddea"
        self.assertEqual(hf.decode(hf.encode(text, self.codes), self.root), text)

    def test_tree_weights_add_up(self):
        self.assertEqual(self.root.freq, sum(self.FREQS.values()))


class TestGraphs(unittest.TestCase):
    FIG1_DIST = {"A": 0, "B": 12, "C": 14, "D": 4, "E": 17, "F": 8,
                 "G": 7, "H": 13, "I": 16, "J": 19, "K": 10, "L": 20}
    FIG2_DIST = {"A": 0, "B": 2, "C": 5, "D": 7, "E": 11,
                 "F": 23, "G": 11, "H": 18, "I": 9, "J": 10}

    def test_figure1_dijkstra(self):
        dist, prev = gr.dijkstra(gr.FIG1_VERTICES, gr.FIG1_EDGES, "A", verbose=False)
        self.assertEqual(dist, self.FIG1_DIST)
        self.assertEqual(gr.build_path(prev, "L"), ["A", "D", "H", "E", "J", "L"])

    def test_figure1_prim(self):
        mst, total = gr.prim(gr.FIG1_VERTICES, gr.FIG1_EDGES, "A", verbose=False)
        self.assertEqual(total, 35)
        self.assertEqual(len(mst), len(gr.FIG1_VERTICES) - 1)

    def test_figure2_dijkstra(self):
        dist, prev = gr.dijkstra(gr.FIG2_VERTICES, gr.FIG2_EDGES, "A", verbose=False)
        self.assertEqual(dist, self.FIG2_DIST)
        self.assertEqual(gr.build_path(prev, "F"), ["A", "B", "C", "F"])

    def test_figure2_prim(self):
        mst, total = gr.prim(gr.FIG2_VERTICES, gr.FIG2_EDGES, "A", verbose=False)
        self.assertEqual(total, 42)
        self.assertEqual(len(mst), len(gr.FIG2_VERTICES) - 1)

    def test_adjacency_matrix_is_symmetric(self):
        for vertices, edges in ((gr.FIG1_VERTICES, gr.FIG1_EDGES),
                                (gr.FIG2_VERTICES, gr.FIG2_EDGES)):
            m = gr.adjacency_matrix(vertices, edges)
            for i, u in enumerate(vertices):
                for j, v in enumerate(vertices):
                    self.assertEqual(m[i][j], m[j][i], f"{u}-{v} not symmetric")


class TestInputHandling(unittest.TestCase):
    """Wrong input must get a message and a retry, never a traceback."""

    def test_menu_rejects_bad_choice_and_retries(self):
        with mock.patch("builtins.input", side_effect=["abc", "9", "0"]), \
                contextlib.redirect_stdout(io.StringIO()) as out:
            app.main()
        self.assertIn("Invalid choice, try again.", out.getvalue())
        self.assertIn("Goodbye.", out.getvalue())

    def test_menu_exits_cleanly_when_input_closes_or_ctrl_c(self):
        for stop in (EOFError, KeyboardInterrupt):
            with self.subTest(stop=stop.__name__), \
                    mock.patch("builtins.input", side_effect=stop), \
                    contextlib.redirect_stdout(io.StringIO()) as out:
                app.main()
            self.assertIn("Goodbye.", out.getvalue())

    def test_hanoi_rejects_bad_disk_counts(self):
        # '²' passes str.isdigit() but int() rejects it, and a 5000-digit
        # number is past Python's int-conversion limit: both used to crash.
        bad = ["abc", "", "0", "11", "1.5", "\u00b2", "1" * 5000]
        with mock.patch("builtins.input", side_effect=bad + ["3"]), \
                contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(hanoi.read_disks(), 3)
        self.assertEqual(
            out.getvalue().count("Please type a whole number from 1 to 10, or b to go back."),
            len(bad))

    def test_hanoi_goes_back_to_menu(self):
        for typed in ("b", "B", "back", " Back "):
            with self.subTest(typed=typed), \
                    mock.patch("builtins.input", return_value=typed), \
                    contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertIsNone(hanoi.read_disks())
            self.assertIn("Back to the menu.", out.getvalue())
        for stop in (EOFError, KeyboardInterrupt):
            with self.subTest(stop=stop.__name__), \
                    mock.patch("builtins.input", side_effect=stop), \
                    contextlib.redirect_stdout(io.StringIO()):
                self.assertIsNone(hanoi.read_disks())


class TestGui(unittest.TestCase):
    """The window must show exactly what the console shows, with the same checks."""

    def test_parse_disks_accepts_valid_values(self):
        self.assertEqual(gui.parse_disks("3"), 3)
        self.assertEqual(gui.parse_disks(" 10 "), 10)
        self.assertEqual(gui.parse_disks(1), 1)

    def test_parse_disks_rejects_bad_values(self):
        for bad in ("abc", "", "0", "11", "1.5", "\u00b2", "1" * 5000):
            with self.subTest(bad=bad[:6]):
                with self.assertRaises(ValueError) as ctx:
                    gui.parse_disks(bad)
                self.assertEqual(str(ctx.exception), gui.DISK_MESSAGE)

    def test_collect_output_shows_all_four_problems(self):
        text = gui.collect_output("all", 3)
        for marker in ("PROBLEM 1: TOWER OF HANOI", "Total moves = 7",
                       "PROBLEM 2: BINARY TREE TRAVERSALS",
                       "PROBLEM 3: HUFFMAN CODING", "96 bits",
                       "PROBLEM 4: DIJKSTRA'S AND PRIM'S ALGORITHMS",
                       "MST total cost: 35", "MST total cost: 42"):
            self.assertIn(marker, text)

    def test_collect_output_matches_module_printing(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            hanoi.run(4)
        self.assertEqual(gui.collect_output("hanoi", 4), buf.getvalue())

    def test_collect_output_rejects_unknown_problem(self):
        with self.assertRaises(ValueError):
            gui.collect_output("nope")


class TestGuiHelpers(unittest.TestCase):
    """The dashboard rebuilds the same results the console prints."""

    def test_hanoi_states_are_legal_and_finish(self):
        for n in range(1, 6):
            with self.subTest(n=n):
                moves, frames = gui.hanoi_states(n)
                self.assertEqual(len(moves), 2 ** n - 1)
                self.assertEqual(len(frames), len(moves) + 1)
                self.assertEqual(frames[0], {"A": list(range(n, 0, -1)),
                                             "B": [], "C": []})
                self.assertEqual(frames[-1], {"A": [], "B": [],
                                              "C": list(range(n, 0, -1))})
                for state in frames:
                    for peg in state.values():
                        self.assertEqual(peg, sorted(peg, reverse=True),
                                         "a larger disk cannot sit on a smaller one")

    def test_huffman_tables_match_console(self):
        root, table, total = gui.huffman_tables()
        self.assertEqual(table, {"e": "0", "d": "11", "c": "101",
                                 "a": "1000", "b": "1001"})
        self.assertEqual(total, 96)
        self.assertEqual(root.freq, 46)

    def test_traversal_results_are_consistent(self):
        results = gui.traversal_results()
        self.assertEqual(list(results), ["Pre-order", "In-order",
                                         "Post-order", "Level-order"])
        for name, (rec, itr) in results.items():
            if name != "Level-order":
                self.assertEqual(rec, itr, "%s recursive != iterative" % name)
            self.assertEqual(len(rec), 31)
        self.assertEqual(results["Level-order"][0], list(range(1, 32)))

    def test_figure_summary_matches_console(self):
        fig1 = gui.figure_summary(1)
        self.assertEqual(fig1["path"], ["A", "D", "H", "E", "J", "L"])
        self.assertEqual(fig1["cost"], 20)
        self.assertEqual(fig1["total"], 35)
        self.assertEqual(len(fig1["mst"]), len(fig1["vertices"]) - 1)
        fig2 = gui.figure_summary(2)
        self.assertEqual(fig2["cost"], 10)
        self.assertEqual(fig2["total"], 42)
        self.assertEqual(len(fig2["mst"]), len(fig2["vertices"]) - 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
