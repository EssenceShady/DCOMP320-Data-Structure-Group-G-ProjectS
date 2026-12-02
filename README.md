# DCOMP320 Data Structures and Algorithm - Final Project (Group, 30%)

Limkokwing University of Creative Technology, Sierra Leone
Examiner: Amandus Benjamin Coker | Semester 03 & 05 | Submission: Week 4

**GROUP PROJECT** - Group name: Group G | Submission date: 30 November 2026

**Group project members**

| Group member | Student ID |
|---|---|
| Mohamed Alie Kamara | 905005581 |
| Shadrach Saidu Saccoh Sesay | 905005695 |
| Musa Bayoh | 905005050 |
| Fatmata BF Conteh | 905005463 |
| Deborah Juliet Moiforay | 905005455 |

## What this project solves

| # | Problem | Idea | File |
|---|---------|------|------|
| 1 | Tower of Hanoi | Recursion | `src/tower_of_hanoi.py` |
| 2 | Tree traversals (pre, in, post, level order) | Binary tree, stack, queue | `src/tree_traversals.py` |
| 3 | Huffman coding (a,b,c,d,e = 2,4,8,16,16) | Greedy algorithm, min-heap | `src/huffman.py` |
| 4 | Dijkstra and Prim (Figure 1 and Figure 2) | Weighted graphs | `src/graphs.py` |
| - | Stack class used by the above | Stack (LIFO) | `src/stack.py` |
| - | Dashboard front end | Tkinter GUI with a window for each problem | `src/gui.py` |

## How to run

Needs Python 3.8 or newer. No extra packages are needed to run the problems.

From the project root (the folder your IDE opens):

```
py main.py
```

The root `main.py` is a small launcher that forwards to `src/main.py`, so the
menu works from the root, from inside `src`, or from an IDE **Run** button.
Pick 1 to 4 for one problem, or 5 to run all of them. For Problem 1 type the
number of disks (1 to 10).

On Windows `py` is the Python launcher. The `python` command can be hijacked by
the Microsoft Store stub; if it answers "Python was not found", select the real
interpreter in your IDE, or use the project's `.venv` (VS Code picks it up
automatically, then `python main.py` works in its terminal). On macOS or Linux
replace `py` with `python3`.

### Dashboard (graphical front end)

The same four problems also run in a dashboard, using Tkinter from the standard
library, so there is nothing to install. From the project root:

```
py src/gui.py
```

The sidebar opens the Dashboard, the four problems, Run All, Output History and
Settings. Each problem opens its own window with an interactive drawing and its
results. The dashboard's 1-10 dropdown sets the number of disks, and Run All
Problems (Option 5) runs all four in order on a progress board with a live run
log. Output History keeps every run in the session, and Settings changes the
output font size. Alt+1 to Alt+5 open a problem; a disk count outside 1 to 10
still shows `Please type a whole number from 1 to 10.` and keeps the program open.

To open the dashboard with a problem already shown:

```
py src/gui.py --problem all --disks 3
```

`--problem` accepts `hanoi`, `tree`, `huffman`, `graphs` or `all`.

Wrong input never crashes the program. A key outside 1-5 or 0 prints
`Invalid choice, try again.` and shows the menu again; a disk count that is not a
whole number from 1 to 10 prints `Please type a whole number from 1 to 10, or b to
go back.` and asks again. At the disk prompt, `b` (or `back`) returns to the menu
without running the problem. Every problem finishes back at the menu, so you can
try another one; 0 exits, and so does closing the input or pressing Ctrl+C.

Optional: redraw the report diagrams (needs `pip install matplotlib`):

```
cd src
py make_diagrams.py
py export_data.py
```

## Tests

An automated test suite checks the algorithms against results worked out by hand,
so a change that breaks a behaviour is caught straight away. From the project root:

```
py -m unittest discover -s tests -v
```

All 31 tests should pass. They cover:

| Module | What is checked |
|---|---|
| Stack | push/pop order (LIFO), peek, empty and length |
| Tower of Hanoi | 2^n - 1 move count for n = 1..8, every move is legal, custom peg names |
| Tree traversals | all four orders on the report tree (31 nodes), iterative stack/queue versions match the recursive ones |
| Huffman | the exact codes e=0, d=11, c=101, a=1000, b=1001, prefix-free property, 96 bits vs 138, decode round-trip |
| Graphs | Dijkstra distances and paths, Prim totals and edge counts for Figure 1 and Figure 2, symmetric matrices |
| User input | a wrong menu key or disk count prints a message and asks again; `b`/`back` at the disk prompt returns to the menu; end of input or Ctrl+C exits with "Goodbye." instead of a traceback |
| Graphical window | `parse_disks` accepts 1-10 and rejects everything else with the same message; window output is identical to the console run; `hanoi_states`, `huffman_tables`, `traversal_results` and `figure_summary` match the modules; unknown problem names are rejected |

## Key results

- Tower of Hanoi: 2^n - 1 moves (7 moves for n = 3).
- Huffman: codes e=0, d=11, c=101, a=1000, b=1001; encoded length 96 bits (fixed 3-bit code would need 138).
- Figure 1: lowest cost path A to L is A -> D -> H -> E -> J -> L, total cost 20. Prim MST cost 35.
- Figure 2 (no vertex L): distances from A are B2, C5, D7, E11, G11, H18, I9, J10, F23. Prim MST cost 42.

## Folder layout

```
main.py                launcher so `py main.py` works from the project root
src/                   Python code
tests/                 automated test suite (unittest)
diagrams/              PNG diagrams used in the report
output/                saved program output
documentation report/  Word report (and data.json used to build it)
docs/                  presentation guide and final checklist
screenshots/           the S1-S13 screenshots used in the report
Project Summary guide.pdf  nine-page plain-language guide for every member
```

## Screenshots

Each screenshot shows the command and its output in the same window.

| # | File | Shows |
|---|------|-------|
| S1 | `screenshots/S1_vscode_project.png` | Project folder open in VS Code |
| S2 | `screenshots/S2_hanoi_n3.png` | Tower of Hanoi, n = 3 (7 moves) |
| S3 | `screenshots/S3_hanoi_n4.png` | Tower of Hanoi, n = 4 (15 moves) |
| S4 | `screenshots/S4_tree_traversals.png` | All four tree traversals |
| S5 | `screenshots/S5_huffman.png` | Huffman codes and encoded length |
| S6 | `screenshots/S6_figure1.png` | Figure 1: Dijkstra and Prim |
| S7 | `screenshots/S7_figure2.png` | Figure 2: Dijkstra and Prim |
| S8 | `screenshots/S8_main_menu.png` | Main menu |
| S9 | `screenshots/S9_run_all.png` | Option 5 (Run ALL problems) finishing |
| S10 | `screenshots/S10_invalid_input.png` | Invalid input handled |
| S11 | `screenshots/S11_github_repo.png` | Repository page on GitHub with the pushed folders |
| S12 | `screenshots/S12_gui_main.png` | Dashboard: sidebar, problem cards, disk control and Run All |
| S13 | `screenshots/S13_gui_run_all.png` | Run All Problems window (n = 3) with progress board and run log |

## Documentation

- `Project Summary guide.pdf` - nine pages covering how the system works, how to run it (console and dashboard), what Problems 1 to 4 do, what to expect from option 5, and who explains what.
- `documentation report/DCOMP320_Final_Project_Report.docx` - the full Word report.
- `docs/PRESENTATION_GUIDE.md` - what each member says and does during the presentation.
- `docs/FINAL_CHECKLIST.md` - submission checklist.

## Repository

<https://github.com/EssenceShady/DCOMP320-Data-Structure-Group-G-ProjectS>

## Submission

- Soft copy: this repository (zip) on GitHub, lecturer added as collaborator.
- Hard copy: printed report (Tahoma 10, line spacing 1.15, justified).
