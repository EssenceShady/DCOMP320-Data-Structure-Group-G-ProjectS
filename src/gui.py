"""
gui.py  -  dashboard front end for the DCOMP320 Group G project.

Run:  py src/gui.py
      py src/gui.py --problem all --disks 3    (open with a problem already run)

The dashboard and the separate problem windows are a thin layer over the same
modules the console program uses (tower_of_hanoi, tree_traversals, huffman,
graphs).  Structured views call the functions directly and the Run All window
captures their printed text, so the screen can never disagree with the report.
"""
import contextlib
import io
import math
import os
import sys
from datetime import datetime

if sys.platform == "win32":
    try:                                    # crisp text on scaled displays
        import ctypes
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(2)
        except Exception:
            ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import graphs
import huffman
import tower_of_hanoi
import tree_traversals

# ---------------------------------------------------------------- palette
BG = "#080e1a"
SIDEBAR = "#0b1524"
PANEL = "#0f1c2e"
CARD = "#112039"
CARD_2 = "#0c1829"
BORDER = "#233752"
TEXT = "#e9eff8"
MUTED = "#8ea1bb"
LIME = "#b8f24d"
LIME_DARK = "#94cc2e"
DARK = "#08101d"
PILL = "#14243c"
BLUE = "#5aa9ff"
GREEN = "#34d399"
RED = "#f87171"
HOVER = "#15253d"
TRACK = "#1b2c46"
DISK_COLORS = ["#5aa9ff", "#f59e0b", "#34d399", "#c084fc", "#f87171",
               "#22d3ee", "#facc15", "#fb7185", "#a3e635", "#818cf8"]

DISK_MESSAGE = "Please type a whole number from 1 to 10."
TITLES = {
    "hanoi": "Problem 1 - Tower of Hanoi",
    "tree": "Problem 2 - Tree Traversals",
    "huffman": "Problem 3 - Huffman Coding",
    "graphs": "Problem 4 - Dijkstra and Prim",
    "all": "all four problems",
}
FREQS = {"a": 2, "b": 4, "c": 8, "d": 16, "e": 16}
SAMPLE_TEXT = "".join(s * f for s, f in FREQS.items())


# ---------------------------------------------------------------- backend helpers
def parse_disks(raw):
    """Return 1-10, or raise ValueError carrying the message shown to the user."""
    try:
        n = int(str(raw).strip())
    except ValueError:
        raise ValueError(DISK_MESSAGE)
    if not 1 <= n <= 10:
        raise ValueError(DISK_MESSAGE)
    return n


def collect_output(problem, disks=3):
    """Return exactly what the chosen problem prints, without a window."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        if problem == "hanoi":
            tower_of_hanoi.run(disks)
        elif problem == "tree":
            tree_traversals.run()
        elif problem == "huffman":
            huffman.run()
        elif problem == "graphs":
            graphs.run()
        elif problem == "all":
            tower_of_hanoi.run(disks)
            tree_traversals.run()
            huffman.run()
            graphs.run()
        else:
            raise ValueError("unknown problem: %r" % (problem,))
    return buf.getvalue()


def hanoi_states(n):
    """Return (moves, frames): every legal state of the three pegs."""
    moves = tower_of_hanoi.solve(n)
    pegs = {"A": list(range(n, 0, -1)), "B": [], "C": []}
    frames = [{k: list(v) for k, v in pegs.items()}]
    for disk, frm, to in moves:
        moved = pegs[frm].pop()
        if moved != disk:
            raise ValueError("illegal move: disk %d from %s" % (moved, frm))
        pegs[to].append(moved)
        frames.append({k: list(v) for k, v in pegs.items()})
    return moves, frames


def huffman_tables(freqs=None):
    """Return (root, code table, encoded length of the whole sample file)."""
    freqs = dict(freqs or FREQS)
    root = huffman.build_huffman(freqs, verbose=False)
    table = huffman.make_codes(root)
    total = sum(freqs[s] * len(table[s]) for s in freqs)
    return root, table, total


def traversal_results():
    """Recursive and iterative output for all four orders."""
    root = tree_traversals.build_tree()
    return {
        "Pre-order": (tree_traversals.preorder(root, []),
                      tree_traversals.preorder_iter(root)),
        "In-order": (tree_traversals.inorder(root, []),
                     tree_traversals.inorder_iter(root)),
        "Post-order": (tree_traversals.postorder(root, []),
                       tree_traversals.postorder_iter(root)),
        "Level-order": (tree_traversals.levelorder(root),
                        tree_traversals.levelorder(root)),
    }


def figure_summary(which=1):
    """Everything the graph window needs for Figure 1 or Figure 2."""
    if which == 1:
        vertices = list(graphs.FIG1_VERTICES)
        edges = list(graphs.FIG1_EDGES)
        goal = "L"
    else:
        vertices = list(graphs.FIG2_VERTICES)
        edges = list(graphs.FIG2_EDGES)
        goal = "J"
    dist, prev = graphs.dijkstra(vertices, edges, "A", verbose=False)
    mst, total = graphs.prim(vertices, edges, "A", verbose=False)
    path = graphs.build_path(prev, goal) if goal in vertices else []
    return {"vertices": vertices, "edges": edges, "goal": goal, "dist": dist,
            "prev": prev, "path": path, "cost": dist[goal],
            "mst": mst, "total": total}


# ---------------------------------------------------------------- widgets
def round_rect(canvas, x1, y1, x2, y2, r=7, **kw):
    r = max(1, min(r, (x2 - x1) // 2, (y2 - y1) // 2))
    pts = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r,
           x2, y2, x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r,
           x1, y1 + r, x1, y1]
    return canvas.create_polygon(pts, smooth=True, **kw)


def card(parent, **kw):
    kw.setdefault("bg", CARD)
    return tk.Frame(parent, highlightbackground=BORDER, highlightthickness=1, **kw)


def make_button(parent, text, command=None, accent=False, pad=(15, 8), font=(9,)):
    bg = LIME if accent else PILL
    fg = DARK if accent else TEXT
    hover = LIME_DARK if accent else HOVER
    btn = tk.Button(parent, text=text, command=command, bg=bg, fg=fg,
                    activebackground=hover, activeforeground=fg, relief="flat",
                    bd=0, padx=pad[0], pady=pad[1], cursor="hand2",
                    font=("Segoe UI", font[0], "bold" if accent else "normal"))
    btn.bind("<Enter>", lambda e: btn.configure(bg=hover))
    btn.bind("<Leave>", lambda e: btn.configure(bg=bg))
    return btn


def bind_tree(widget, sequence, func):
    widget.bind(sequence, func)
    for child in widget.winfo_children():
        bind_tree(child, sequence, func)


def draw_icon(canvas, kind):
    c = canvas
    c.delete("all")
    if kind == "hanoi":
        for i, w in enumerate((34, 26, 18)):
            c.create_rectangle(32 - w / 2, 44 - i * 9, 32 + w / 2, 49 - i * 9,
                               fill=LIME, outline="")
        c.create_line(14, 50, 50, 50, fill="#3d5372", width=2)
    elif kind == "tree":
        nodes = [(32, 10), (20, 27), (44, 27), (13, 44), (27, 44), (37, 44), (51, 44)]
        for a, b in ((0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6)):
            c.create_line(*nodes[a], *nodes[b], fill="#3d5372", width=2)
        for x, y in nodes:
            c.create_oval(x - 4, y - 4, x + 4, y + 4, fill=LIME, outline="")
    elif kind == "huffman":
        c.create_text(32, 30, text="</>", fill=LIME, font=("Consolas", 20, "bold"))
    else:
        pts = [(32, 10), (48, 20), (43, 42), (21, 42), (16, 20)]
        edges = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (0, 3)]
        for a, b in edges:
            c.create_line(*pts[a], *pts[b], fill="#3d5372", width=2)
        for x, y in pts:
            c.create_oval(x - 4, y - 4, x + 4, y + 4, fill=LIME, outline="")


class BaseWindow(tk.Toplevel):
    def __init__(self, app, key, title, glyph, width, height):
        super().__init__(app)
        self.app = app
        self.key = key
        self.configure(bg=BG)
        self.title(title)
        offset = 40 * len(app.windows)
        self.geometry("%dx%d+%d+%d" % (
            width, height,
            max(0, app.winfo_x() + 70 + offset),
            max(0, app.winfo_y() + 50 + offset)))
        self.minsize(680, 480)
        self.protocol("WM_DELETE_WINDOW", self.close)
        head = tk.Frame(self, bg=BG, padx=20, pady=14)
        head.pack(fill="x")
        tk.Label(head, text=glyph, bg=BG, fg=LIME,
                 font=("Segoe UI Symbol", 18)).pack(side="left", padx=(0, 10))
        tk.Label(head, text=title, bg=BG, fg=TEXT,
                 font=("Segoe UI", 14, "bold")).pack(side="left")
        self.body = tk.Frame(self, bg=BG, padx=18, pady=2)
        self.body.pack(fill="both", expand=True)

    def close(self):
        self.app.windows.pop(self.key, None)
        self.app.set_active("dashboard")
        self.destroy()


# ---------------------------------------------------------------- dashboard
class App(tk.Tk):
    CARDS = [("hanoi", "Tower of Hanoi", "Solve the puzzle"),
             ("tree", "Binary Tree Traversals", "Explore tree orders"),
             ("huffman", "Huffman Coding", "Compress with Huffman"),
             ("graphs", "Dijkstra & Prim", "Shortest path & MST")]

    def __init__(self):
        super().__init__()
        self.title("DCOMP320 | Data Structures Project — Group G")
        self.configure(bg=BG)
        self.geometry("1240x810")
        self.minsize(1100, 720)
        self.disks_var = tk.StringVar(value="3")
        self.status_var = tk.StringVar(value="Ready")
        self.recent_var = tk.StringVar(value="Last Run: —\nStatus: Ready")
        self.history = []
        self.windows = {}
        self.text_widgets = []
        self.output_font = 10
        self.nav_rows = {}
        self._configure_ttk()
        self._build()
        self.after(80, self._centre)
        self.bind_all("<Control-s>", lambda e: self.open_history())
        for i, key in enumerate(("hanoi", "tree", "huffman", "graphs", "all"), 1):
            self.bind_all("<Alt-Key-%d>" % i, lambda e, k=key: self.navigate(k))

    def _configure_ttk(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TCombobox", fieldbackground=CARD_2, background=CARD_2,
                        foreground=TEXT, arrowcolor=TEXT, bordercolor=BORDER,
                        lightcolor=CARD_2, darkcolor=CARD_2)
        style.map("TCombobox",
                  fieldbackground=[("readonly", CARD_2)],
                  foreground=[("readonly", TEXT)],
                  selectbackground=[("readonly", CARD_2)],
                  selectforeground=[("readonly", TEXT)])
        style.configure("Lime.Horizontal.TProgressbar", troughcolor=TRACK,
                        background=LIME, bordercolor=TRACK,
                        lightcolor=LIME, darkcolor=LIME)
        self.option_add("*TCombobox*Listbox.background", CARD_2)
        self.option_add("*TCombobox*Listbox.foreground", TEXT)
        self.option_add("*TCombobox*Listbox.selectBackground", LIME)
        self.option_add("*TCombobox*Listbox.selectForeground", DARK)

    def _centre(self):
        w, h = 1240, 810
        x = max(0, (self.winfo_screenwidth() - w) // 2)
        y = max(0, (self.winfo_screenheight() - h) // 3)
        self.geometry("%dx%d+%d+%d" % (w, h, x, y))

    def _build(self):
        self._build_sidebar()
        main = tk.Frame(self, bg=BG)
        main.pack(side="left", fill="both", expand=True)
        self._build_topbar(main)
        bar = tk.Frame(main, bg=SIDEBAR, height=30)
        bar.pack(fill="x", side="bottom")
        tk.Label(bar, textvariable=self.status_var, bg=SIDEBAR, fg=MUTED,
                 font=("Segoe UI", 8)).pack(side="left", padx=14, pady=5)
        tk.Label(bar, text="py src/gui.py", bg=SIDEBAR, fg=MUTED,
                 font=("Consolas", 8)).pack(side="right", padx=14)
        self.content = tk.Frame(main, bg=BG)
        self.content.pack(fill="both", expand=True)
        self.show_dashboard()

    def _build_sidebar(self):
        side = tk.Frame(self, bg=SIDEBAR, width=272)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)
        self.sidebar = side
        brand = tk.Frame(side, bg=SIDEBAR)
        brand.pack(fill="x", pady=(26, 18))
        logo = tk.Canvas(brand, width=64, height=58, bg=SIDEBAR,
                         highlightthickness=0)
        logo.pack()
        for dy in (6, 16, 26):
            logo.create_oval(16, dy, 48, dy + 10, fill=LIME, outline="")
            logo.create_rectangle(16, dy + 5, 48, dy + 11, fill=LIME, outline="")
        logo.create_oval(16, 26, 48, 36, fill=LIME, outline="")
        tk.Label(brand, text="DCOMP320", bg=SIDEBAR, fg=TEXT,
                 font=("Segoe UI", 15, "bold")).pack(pady=(4, 0))
        tk.Label(brand, text="Data Structures\nand Algorithm", bg=SIDEBAR,
                 fg=MUTED, font=("Segoe UI", 9), justify="center").pack()

        self._nav("dashboard", "▦", "Dashboard")
        self._nav("hanoi", "♜", "Tower of Hanoi")
        self._nav("tree", "⑂", "Binary Tree Traversals")
        self._nav("huffman", "</>", "Huffman Coding")
        self._nav("graphs", "⬡", "Dijkstra & Prim")
        tk.Frame(side, bg=BORDER, height=1).pack(fill="x", padx=16, pady=8)
        self._nav("all", "▶", "Run All")
        self._nav("history", "◷", "Output History")
        self._nav("settings", "⚙", "Settings")
        tk.Label(side, text="Group G  ·  30 November 2026", bg=SIDEBAR,
                 fg=MUTED, font=("Segoe UI", 8)).pack(side="bottom", pady=16)

    def _nav(self, key, glyph, label):
        row = tk.Frame(self.sidebar_row_parent(), bg=SIDEBAR, cursor="hand2")
        row.pack(fill="x", padx=12, pady=2)
        gly = tk.Label(row, text=glyph, bg=SIDEBAR, fg=MUTED, width=3,
                       font=("Segoe UI Symbol", 10))
        gly.pack(side="left", padx=(10, 4), pady=8)
        lab = tk.Label(row, text=label, bg=SIDEBAR, fg=TEXT,
                       font=("Segoe UI", 10), anchor="w")
        lab.pack(side="left", fill="x", expand=True, pady=8)
        self.nav_rows[key] = (row, gly, lab)
        for widget in (row, gly, lab):
            widget.bind("<Button-1>", lambda e, k=key: self.navigate(k))
            widget.bind("<Enter>", lambda e, k=key: self._nav_hover(k, True))
            widget.bind("<Leave>", lambda e, k=key: self._nav_hover(k, False))

    def sidebar_row_parent(self):
        return self.sidebar

    def _nav_hover(self, key, inside):
        if getattr(self, "_active_nav", None) == key:
            return
        bg = HOVER if inside else SIDEBAR
        row, gly, lab = self.nav_rows[key]
        row.configure(bg=bg)
        gly.configure(bg=bg)
        lab.configure(bg=bg)

    def set_active(self, key):
        for name, (row, gly, lab) in self.nav_rows.items():
            active = name == key
            bg = LIME if active else SIDEBAR
            row.configure(bg=bg)
            gly.configure(bg=bg, fg=DARK if active else MUTED)
            lab.configure(bg=bg, fg=DARK if active else TEXT,
                          font=("Segoe UI", 10, "bold" if active else "normal"))
        self._active_nav = key

    def _build_topbar(self, main):
        top = tk.Frame(main, bg=BG, padx=22, pady=12)
        top.pack(fill="x")
        tk.Label(top, text="DCOMP320 | Data Structures Project — Group G",
                 bg=BG, fg=TEXT, font=("Segoe UI", 11, "bold")).pack(side="left")
        pill = tk.Frame(top, bg=PILL, padx=10, pady=4)
        pill.pack(side="right")
        dot = tk.Canvas(pill, width=10, height=10, bg=PILL, highlightthickness=0)
        dot.create_oval(1, 1, 9, 9, fill=BLUE, outline="")
        dot.pack(side="left", padx=(0, 6))
        tk.Label(pill, text="Python 3.8+", bg=PILL, fg=TEXT,
                 font=("Segoe UI", 8)).pack(side="left")

    # ------------------------------------------------------------ dashboard
    def show_dashboard(self):
        self.set_active("dashboard")
        for child in self.content.winfo_children():
            child.destroy()
        wrap = tk.Frame(self.content, bg=BG)
        wrap.pack(fill="both", expand=True, padx=22, pady=(4, 12))

        hero = tk.Frame(wrap, bg=BG)
        hero.pack(fill="x")
        left = tk.Frame(hero, bg=BG)
        left.pack(side="left")
        tk.Label(left, text="Data Structures & Algorithms", bg=BG, fg=TEXT,
                 font=("Segoe UI", 22, "bold")).pack(anchor="w")
        tk.Label(left, text="Explore. Run. Learn.", bg=BG, fg=MUTED,
                 font=("Segoe UI", 11)).pack(anchor="w", pady=(3, 0))
        uni = tk.Frame(hero, bg=BG)
        uni.pack(side="right", padx=(24, 0))
        tk.Label(uni, text="LIMKOKWING", bg=BG, fg=TEXT,
                 font=("Times New Roman", 16, "bold")).pack(anchor="e")
        tk.Label(uni, text="UNIVERSITY OF CREATIVE TECHNOLOGY", bg=BG,
                 fg=MUTED, font=("Segoe UI", 6)).pack(anchor="e")
        tk.Label(uni, text="SIERRA LEONE", bg=BG, fg=MUTED,
                 font=("Segoe UI", 8)).pack(anchor="e", pady=(2, 0))

        row = tk.Frame(wrap, bg=BG)
        row.pack(fill="x", pady=(18, 14))
        for i, (key, title, sub) in enumerate(self.CARDS):
            row.columnconfigure(i, weight=1, uniform="cards")
            tile = tk.Frame(row, bg=CARD, height=184,
                            highlightbackground=BORDER, highlightthickness=1)
            tile.grid(row=0, column=i, sticky="nsew",
                      padx=(0 if i == 0 else 10, 0))
            tile.grid_propagate(False)
            icon = tk.Canvas(tile, width=64, height=58, bg=CARD,
                             highlightthickness=0)
            icon.pack(pady=(16, 4))
            draw_icon(icon, key)
            tk.Label(tile, text=title, bg=CARD, fg=TEXT,
                     font=("Segoe UI", 11, "bold"), wraplength=180,
                     justify="center").pack()
            tk.Label(tile, text=sub, bg=CARD, fg=MUTED,
                     font=("Segoe UI", 8), wraplength=190,
                     justify="center").pack(pady=(3, 0))

            def enter(e, t=tile):
                t.configure(highlightbackground=LIME, highlightthickness=2)

            def leave(e, t=tile):
                t.configure(highlightbackground=BORDER, highlightthickness=1)

            for widget in (tile, icon, *tile.winfo_children()):
                widget.bind("<Button-1>", lambda e, k=key: self.navigate(k))
                widget.bind("<Enter>", enter)
                widget.bind("<Leave>", leave)

        controls = tk.Frame(wrap, bg=BG)
        controls.pack(fill="x", pady=(2, 14))
        tk.Label(controls, text="Number of Disks (Hanoi):", bg=BG, fg=TEXT,
                 font=("Segoe UI", 10)).pack(side="left")
        box = ttk.Combobox(controls, textvariable=self.disks_var, width=3,
                           values=[str(i) for i in range(1, 11)],
                           state="readonly", font=("Segoe UI", 10))
        box.pack(side="left", padx=(10, 18), ipady=2)
        make_button(controls, "▶  Run All Problems (Option 5)",
                    self.run_all, accent=True, pad=(16, 9)).pack(side="left")

        bottom = tk.Frame(wrap, bg=BG)
        bottom.pack(fill="both", expand=True)
        bottom.columnconfigure(0, weight=1, uniform="bottom")
        bottom.columnconfigure(1, weight=1, uniform="bottom")
        bottom.rowconfigure(0, weight=1)

        recent = card(bottom)
        recent.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        head = tk.Frame(recent, bg=CARD)
        head.pack(fill="x", padx=16, pady=(14, 4))
        tk.Label(head, text="◷", bg=CARD, fg=LIME,
                 font=("Segoe UI Symbol", 14)).pack(side="left", padx=(0, 8))
        tk.Label(head, text="Recent Run", bg=CARD, fg=TEXT,
                 font=("Segoe UI", 10, "bold")).pack(side="left")
        tk.Label(recent, textvariable=self.recent_var, bg=CARD, fg=MUTED,
                 font=("Segoe UI", 9), justify="left", anchor="w").pack(
            fill="x", padx=18, pady=(4, 14))

        about = card(bottom)
        about.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        head2 = tk.Frame(about, bg=CARD)
        head2.pack(fill="x", padx=16, pady=(14, 4))
        tk.Label(head2, text="▥", bg=CARD, fg=LIME,
                 font=("Segoe UI Symbol", 14)).pack(side="left", padx=(0, 8))
        tk.Label(head2, text="About This Project", bg=CARD, fg=TEXT,
                 font=("Segoe UI", 10, "bold")).pack(side="left")
        tk.Label(about, text=(
            "A complete GUI for DCOMP320 Data Structures and Algorithm. "
            "Includes Tower of Hanoi, Binary Tree Traversals, Huffman Coding "
            "and Dijkstra & Prim, with an option to run all modules at once."),
            bg=CARD, fg=MUTED, font=("Segoe UI", 9), justify="left",
            wraplength=400, anchor="w").pack(fill="x", padx=18, pady=(4, 14))

    # ------------------------------------------------------------ navigation
    def navigate(self, key):
        if key == "dashboard":
            self.show_dashboard()
            return
        self.set_active(key)
        if key == "all":
            self.run_all()
        elif key == "history":
            self.open_history()
        elif key == "settings":
            self.open_settings()
        else:
            self.open_module(key)

    def open_module(self, key):
        existing = self.windows.get(key)
        if existing is not None and existing.winfo_exists():
            existing.deiconify()
            existing.lift()
            return
        cls = {"hanoi": HanoiWindow, "tree": TreeWindow,
               "huffman": HuffmanWindow, "graphs": GraphsWindow}[key]
        self.windows[key] = cls(self)
        try:
            disks = parse_disks(self.disks_var.get())
        except ValueError:
            disks = 3
        self.record_run(TITLES[key], collect_output(key, disks),
                        "Completed Successfully")
        self.set_status("Opened %s" % TITLES[key])

    def run_all(self):
        try:
            disks = parse_disks(self.disks_var.get())
        except ValueError as exc:
            messagebox.showwarning("Check the number of disks", str(exc),
                                   parent=self)
            self.set_status("Wrong disk count - nothing was run")
            return
        existing = self.windows.get("all")
        if existing is not None and existing.winfo_exists():
            existing.deiconify()
            existing.lift()
            existing.restart()
            return
        self.set_active("all")
        self.windows["all"] = RunAllWindow(self, disks)

    def open_history(self):
        existing = self.windows.get("history")
        if existing is not None and existing.winfo_exists():
            existing.deiconify()
            existing.lift()
            return
        self.set_active("history")
        self.windows["history"] = HistoryWindow(self)

    def open_settings(self):
        existing = self.windows.get("settings")
        if existing is not None and existing.winfo_exists():
            existing.deiconify()
            existing.lift()
            return
        self.set_active("settings")
        self.windows["settings"] = SettingsWindow(self)

    def record_run(self, title, text, status):
        stamp = datetime.now().strftime("%d %b %Y · %H:%M")
        self.history.append({"time": stamp, "title": title,
                             "text": text, "status": status})
        self.recent_var.set("Last Run: %s\nStatus: %s" % (stamp, status))

    def set_status(self, text):
        self.status_var.set(text)

    def make_text(self, parent, height=8, wrap="word"):
        # width=1 stops the Text from demanding 80 characters of space and
        # squeezing the drawing canvas next to it inside a grid layout.
        text = tk.Text(parent, bg=CARD_2, fg=TEXT, insertbackground=LIME,
                       font=("Consolas", self.output_font), relief="flat",
                       bd=0, padx=10, pady=8, height=height, width=1,
                       wrap=wrap, selectbackground="#2b4468")
        self.text_widgets.append(text)
        return text

    def apply_font(self, size):
        self.output_font = size
        alive = []
        for widget in self.text_widgets:
            try:
                widget.configure(font=("Consolas", size))
                alive.append(widget)
            except tk.TclError:
                pass
        self.text_widgets = alive


# ---------------------------------------------------------------- problem 1
class HanoiWindow(BaseWindow):
    def __init__(self, app):
        super().__init__(app, "hanoi", "Tower of Hanoi — Problem 1", "♜", 940, 610)
        self.n_var = tk.StringVar(value=app.disks_var.get())
        self.moves_var = tk.StringVar()
        self.current_var = tk.StringVar(value="Ready")
        self.n = 3
        self.moves = []
        self.frames = []
        self.idx = 0
        self.playing = False
        self.timer = None
        self._build_body()
        self._load()

    def _build_body(self):
        top = card(self.body)
        top.pack(fill="x", pady=(0, 12))
        bar = tk.Frame(top, bg=CARD, padx=14, pady=10)
        bar.pack(fill="x")
        tk.Label(bar, text="Number of Disks:", bg=CARD, fg=TEXT,
                 font=("Segoe UI", 9)).pack(side="left")
        box = ttk.Combobox(bar, textvariable=self.n_var, width=3,
                           values=[str(i) for i in range(1, 11)],
                           state="readonly", font=("Segoe UI", 10))
        box.pack(side="left", padx=(8, 16), ipady=1)
        box.bind("<<ComboboxSelected>>", lambda e: self._load())
        self.start_btn = make_button(bar, "▶  Start", self.toggle, accent=True)
        self.start_btn.pack(side="left", padx=(0, 6))
        make_button(bar, "‹  Previous", lambda: self.step(-1)).pack(side="left", padx=3)
        make_button(bar, "Next  ›", lambda: self.step(1)).pack(side="left", padx=3)
        make_button(bar, "↺  Reset", self._load).pack(side="left", padx=3)
        tk.Label(bar, textvariable=self.moves_var, bg=CARD, fg=TEXT,
                 font=("Consolas", 10)).pack(side="right")

        stage = card(self.body)
        stage.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(stage, bg=CARD, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, padx=1, pady=1)
        self.canvas.bind("<Configure>", lambda e: self._draw())

        foot = tk.Frame(self.body, bg=BG)
        foot.pack(fill="x", pady=(8, 0))
        tk.Label(foot, textvariable=self.current_var, bg=BG, fg=MUTED,
                 font=("Segoe UI", 9)).pack(side="left")
        tk.Label(foot, text="Minimum moves = 2\u207f \u2212 1", bg=BG,
                 fg=MUTED, font=("Segoe UI", 9)).pack(side="right")

    def _load(self):
        self.stop()
        self.n = parse_disks(self.n_var.get())
        self.app.disks_var.set(str(self.n))
        self.moves, self.frames = hanoi_states(self.n)
        self.idx = 0
        self._refresh()

    def _refresh(self):
        total = len(self.moves)
        self.moves_var.set("Moves: %d / %d" % (self.idx, total))
        if self.idx == 0:
            self.current_var.set("Ready — press Start for the animation")
        elif self.idx == total:
            self.current_var.set("Solved in %d moves." % total)
        else:
            disk, frm, to = self.moves[self.idx - 1]
            self.current_var.set("Current Move: disk %d  %s → %s" % (disk, frm, to))
        self._draw()

    def step(self, delta):
        self.stop()
        self.idx = max(0, min(len(self.moves), self.idx + delta))
        self._refresh()

    def toggle(self):
        if self.playing:
            self.stop()
        else:
            if self.idx >= len(self.moves):
                self.idx = 0
            self.playing = True
            self.start_btn.configure(text="❚❚  Pause")
            self._tick()

    def _tick(self):
        if not self.playing:
            return
        if self.idx < len(self.moves):
            self.idx += 1
            self._refresh()
            if self.idx == len(self.moves):
                self.stop()
                self.app.record_run(TITLES["hanoi"],
                                    collect_output("hanoi", self.n),
                                    "n = %d — solved" % self.n)
                self.app.set_status("Tower of Hanoi solved (n = %d)" % self.n)
                return
            self.timer = self.after(520, self._tick)

    def stop(self):
        self.playing = False
        if self.timer is not None:
            try:
                self.after_cancel(self.timer)
            except tk.TclError:
                pass
            self.timer = None
        if hasattr(self, "start_btn"):
            self.start_btn.configure(text="▶  Start")

    def _draw(self):
        c = self.canvas
        c.delete("all")
        w = max(c.winfo_width(), 420)
        h = max(c.winfo_height(), 300)
        base = h - 34
        xs = [w * 0.2, w * 0.5, w * 0.8]
        round_rect(c, 24, base, w - 24, base + 10, 4, fill="#2d415e", outline="")
        for x, label in zip(xs, "ABC"):
            c.create_line(x, base, x, 62, fill="#3a5070", width=7)
            c.create_text(x, base + 22, text=label, fill=MUTED,
                          font=("Segoe UI", 9, "bold"))
        if self.frames:
            state = self.frames[self.idx]
            maxw = min(150, w * 0.25)
            for (name, x) in zip("ABC", xs):
                for level, disk in enumerate(state[name]):
                    dw = 34 + (maxw - 34) * (disk / max(self.n, 1))
                    y = base - 5 - (level + 1) * 15
                    round_rect(c, x - dw / 2, y, x + dw / 2, y + 13, 5,
                               fill=DISK_COLORS[(disk - 1) % len(DISK_COLORS)],
                               outline="")

    def close(self):
        self.stop()
        super().close()


# ---------------------------------------------------------------- problem 2
class TreeWindow(BaseWindow):
    def __init__(self, app):
        super().__init__(app, "tree", "Binary Tree Traversals — Problem 2", "⑂", 1020, 640)
        self.results = traversal_results()
        self.buttons = {}
        self._build_body()

    def _build_body(self):
        tabs = tk.Frame(self.body, bg=BG)
        tabs.pack(fill="x", pady=(0, 10))
        for name in self.results:
            btn = make_button(tabs, name, lambda n=name: self._select(n))
            btn.pack(side="left", padx=(0, 8))
            self.buttons[name] = btn
        row = tk.Frame(self.body, bg=BG)
        row.pack(fill="both", expand=True)
        row.columnconfigure(0, weight=3)
        row.columnconfigure(1, weight=2)
        row.rowconfigure(0, weight=1)
        left = card(row)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        self.canvas = tk.Canvas(left, bg=CARD, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, padx=1, pady=1)
        self.canvas.bind("<Configure>", lambda e: self._draw())
        right = card(row)
        right.grid(row=0, column=1, sticky="nsew")
        tk.Label(right, text="Traversal output", bg=CARD, fg=MUTED,
                 font=("Segoe UI", 9)).pack(anchor="w", padx=14, pady=(12, 2))
        self.out = self.app.make_text(right, height=8)
        self.out.pack(fill="both", expand=True, padx=12, pady=(2, 6))
        self.out.configure(state="disabled")
        self.parity = tk.Label(right, text="", bg=CARD, fg=GREEN,
                               font=("Segoe UI", 9), anchor="w")
        self.parity.pack(fill="x", padx=14, pady=(0, 12))
        self._select("Pre-order")

    def _select(self, name):
        for key, btn in self.buttons.items():
            active = key == name
            btn.configure(bg=LIME if active else PILL,
                          fg=DARK if active else TEXT,
                          activebackground=LIME_DARK if active else HOVER)
        rec, itr = self.results[name]
        self.out.configure(state="normal")
        self.out.delete("1.0", "end")
        self.out.insert("1.0", " ".join(str(v) for v in rec))
        self.out.configure(state="disabled")
        if name == "Level-order":
            self.parity.configure(text="Queue (first in, first out) — 31 nodes",
                                  fg=BLUE)
        else:
            self.parity.configure(text="Recursive == Iterative : %s" % (rec == itr),
                                  fg=GREEN if rec == itr else RED)

    def _draw(self):
        c = self.canvas
        c.delete("all")
        w = max(c.winfo_width(), 520)
        h = max(c.winfo_height(), 340)
        pos = {}
        for value in range(1, 32):
            level = value.bit_length() - 1
            count = 2 ** level
            index = value - count
            x = (index + 0.5) * (w - 80) / count + 40
            y = 40 + level * (h - 80) / 5
            pos[value] = (x, y)
        for value in range(2, 32):
            parent = value // 2
            c.create_line(*pos[parent], *pos[value], fill="#2e4566", width=2)
        for value, (x, y) in pos.items():
            c.create_oval(x - 14, y - 14, x + 14, y + 14, fill=CARD_2,
                          outline="#3d5a7d", width=2)
            c.create_text(x, y, text=str(value), fill=TEXT,
                          font=("Segoe UI", 8, "bold"))


# ---------------------------------------------------------------- problem 3
class HuffmanWindow(BaseWindow):
    def __init__(self, app):
        super().__init__(app, "huffman", "Huffman Coding — Problem 3", "</>", 1040, 730)
        self.root, self.table, self.total = huffman_tables()
        self.freqs = dict(FREQS)
        self._build_body()

    def _build_body(self):
        row = tk.Frame(self.body, bg=BG)
        row.pack(fill="both", expand=True)
        row.columnconfigure(0, weight=2)
        row.columnconfigure(1, weight=3)
        row.rowconfigure(0, weight=1)
        left = card(row)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        tk.Label(left, text="Frequencies", bg=CARD, fg=MUTED,
                 font=("Segoe UI", 9)).pack(anchor="w", padx=14, pady=(12, 2))
        grid = tk.Frame(left, bg=CARD)
        grid.pack(fill="x", padx=14)
        for i, (sym, freq) in enumerate(sorted(self.freqs.items())):
            tk.Label(grid, text=sym, bg=CARD, fg=TEXT, width=4, anchor="w",
                     font=("Consolas", 9)).grid(row=i, column=0, sticky="w")
            tk.Label(grid, text=str(freq), bg=CARD, fg=MUTED, width=5, anchor="e",
                     font=("Consolas", 9)).grid(row=i, column=1, sticky="e")
        tk.Label(left, text="Code table", bg=CARD, fg=MUTED,
                 font=("Segoe UI", 9)).pack(anchor="w", padx=14, pady=(12, 2))
        codes = "   ".join("%s = %s" % (s, self.table[s]) for s in sorted(self.table))
        tk.Label(left, text=codes, bg=CARD, fg=TEXT, font=("Consolas", 9),
                 wraplength=300, justify="left").pack(anchor="w", padx=14)
        tk.Label(left, text="Sample file (46 chars): %d bits" % self.total,
                 bg=CARD, fg=LIME, font=("Segoe UI", 9, "bold")).pack(
            anchor="w", padx=14, pady=(14, 2))
        tk.Label(left, text="Fixed 3-bit code: 138 bits — saves 42",
                 bg=CARD, fg=MUTED, font=("Segoe UI", 9)).pack(
            anchor="w", padx=14, pady=(0, 12))

        right = card(row)
        right.grid(row=0, column=1, sticky="nsew")
        tk.Label(right, text="Huffman tree (left = 0, right = 1)", bg=CARD,
                 fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", padx=14,
                                                      pady=(12, 2))
        self.canvas = tk.Canvas(right, bg=CARD, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, padx=1, pady=1)
        self.canvas.bind("<Configure>", lambda e: self._draw())

        bottom = card(self.body)
        bottom.pack(fill="x", pady=(12, 0))
        inner = tk.Frame(bottom, bg=CARD, padx=14, pady=12)
        inner.pack(fill="x")
        tk.Label(inner, text="Encode", bg=CARD, fg=MUTED,
                 font=("Segoe UI", 9)).grid(row=0, column=0, sticky="w")
        self.encode_var = tk.StringVar(value="abcde")
        tk.Entry(inner, textvariable=self.encode_var, bg=CARD_2, fg=TEXT,
                 insertbackground=LIME, relief="flat", bd=0, width=18,
                 font=("Consolas", 10)).grid(row=0, column=1, padx=8, ipady=5)
        make_button(inner, "Encode", self._encode, accent=True).grid(row=0, column=2)
        self.encode_out = tk.Label(inner, text="", bg=CARD, fg=LIME,
                                   font=("Consolas", 9), anchor="w",
                                   wraplength=520, justify="left")
        self.encode_out.grid(row=1, column=0, columnspan=3, sticky="w", pady=(8, 0))
        tk.Label(inner, text="Decode", bg=CARD, fg=MUTED,
                 font=("Segoe UI", 9)).grid(row=2, column=0, sticky="w", pady=(8, 0))
        self.decode_var = tk.StringVar(value=huffman.encode("abcde", self.table))
        tk.Entry(inner, textvariable=self.decode_var, bg=CARD_2, fg=TEXT,
                 insertbackground=LIME, relief="flat", bd=0, width=32,
                 font=("Consolas", 10)).grid(row=2, column=1, padx=8, ipady=5,
                                             pady=(8, 0))
        make_button(inner, "Decode", self._decode).grid(row=2, column=2, pady=(8, 0))
        self.decode_out = tk.Label(inner, text="", bg=CARD, fg=TEXT,
                                   font=("Consolas", 9), anchor="w")
        self.decode_out.grid(row=3, column=0, columnspan=3, sticky="w", pady=(8, 0))
        self._encode()

    def _draw(self):
        c = self.canvas
        c.delete("all")
        w = max(c.winfo_width(), 480)
        h = max(c.winfo_height(), 300)
        pos = {}
        edges = []
        counter = [0]

        def walk(node, depth):
            if node.symbol is not None:
                x = 40 + counter[0] * max(46, (w - 80) / 5)
                counter[0] += 1
            else:
                walk(node.left, depth + 1)
                walk(node.right, depth + 1)
                x = (pos[node.left][0] + pos[node.right][0]) / 2
            y = 32 + depth * max(40, (h - 70) / 4)
            pos[node] = (x, y)
            if node.left:
                edges.append((node, node.left, "0"))
                edges.append((node, node.right, "1"))

        walk(self.root, 0)
        for parent, child, bit in edges:
            x1, y1 = pos[parent]
            x2, y2 = pos[child]
            c.create_line(x1, y1, x2, y2, fill="#31507a", width=2)
            c.create_text((x1 + x2) / 2, (y1 + y2) / 2 - 6, text=bit,
                          fill=MUTED, font=("Segoe UI", 8))
        for node, (x, y) in pos.items():
            if node.symbol is not None:
                fill, outline, label = CARD_2, LIME, "%s\n%d" % (node.symbol, node.freq)
            else:
                fill, outline, label = "#182b45", "#3d5a7d", str(node.freq)
            c.create_oval(x - 18, y - 16, x + 18, y + 16, fill=fill,
                          outline=outline, width=2)
            c.create_text(x, y, text=label, fill=TEXT,
                          font=("Segoe UI", 7, "bold"), justify="center")

    def _encode(self):
        text = self.encode_var.get().strip()
        bad = [ch for ch in text if ch not in self.table]
        if bad:
            self.encode_out.configure(text="Only a, b, c, d and e are in the tree.",
                                      fg=RED)
            return
        bits = huffman.encode(text, self.table)
        self.encode_out.configure(text="Encoded (%d bits): %s" % (len(bits), bits),
                                  fg=LIME)
        self.decode_var.set(bits)
        self.decode_out.configure(text="")

    def _decode(self):
        bits = self.decode_var.get().strip()
        if any(ch not in "01" for ch in bits):
            self.decode_out.configure(text="Bits must be 0 and 1 only.", fg=RED)
            return
        if not bits:
            self.decode_out.configure(text="", fg=TEXT)
            return
        text = huffman.decode(bits, self.root)
        self.decode_out.configure(text="Decoded: %s" % (text or "(incomplete code)"),
                                  fg=TEXT)


# ---------------------------------------------------------------- problem 4
class GraphsWindow(BaseWindow):
    def __init__(self, app):
        super().__init__(app, "graphs", "Dijkstra & Prim — Problem 4", "⬡", 1080, 700)
        self.mode = "Dijkstra"
        self.which_var = tk.StringVar(value="Figure 1")
        self.buttons = {}
        self._build_body()

    def _build_body(self):
        bar = card(self.body)
        bar.pack(fill="x", pady=(0, 12))
        inner = tk.Frame(bar, bg=CARD, padx=14, pady=10)
        inner.pack(fill="x")
        for name in ("Dijkstra", "Prim"):
            btn = make_button(inner, name, lambda n=name: self._set_mode(n),
                              accent=(name == self.mode))
            btn.pack(side="left", padx=(0, 8))
            self.buttons[name] = btn
        tk.Label(inner, text="Select Figure:", bg=CARD, fg=MUTED,
                 font=("Segoe UI", 9)).pack(side="left", padx=(18, 8))
        box = ttk.Combobox(inner, textvariable=self.which_var, width=10,
                           values=("Figure 1", "Figure 2"), state="readonly",
                           font=("Segoe UI", 10))
        box.pack(side="left")
        box.bind("<<ComboboxSelected>>", lambda e: self._render())

        row = tk.Frame(self.body, bg=BG)
        row.pack(fill="both", expand=True)
        row.columnconfigure(0, weight=3)
        row.columnconfigure(1, weight=2)
        row.rowconfigure(0, weight=1)
        left = card(row)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        self.canvas = tk.Canvas(left, bg=CARD, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, padx=1, pady=1)
        self.canvas.bind("<Configure>", lambda e: self._render())
        right = card(row)
        right.grid(row=0, column=1, sticky="nsew")
        self.headline = tk.Label(right, text="", bg=CARD, fg=LIME,
                                 font=("Segoe UI", 10, "bold"), anchor="w",
                                 justify="left", wraplength=360)
        self.headline.pack(fill="x", padx=14, pady=(14, 4))
        tk.Label(right, text="Details", bg=CARD, fg=MUTED,
                 font=("Segoe UI", 9)).pack(anchor="w", padx=14)
        self.out = self.app.make_text(right, height=14)
        self.out.pack(fill="both", expand=True, padx=12, pady=(2, 12))
        self.out.configure(state="disabled")
        self._render()

    def _set_mode(self, mode):
        self.mode = mode
        for name, btn in self.buttons.items():
            active = name == mode
            btn.configure(bg=LIME if active else PILL,
                          fg=DARK if active else TEXT,
                          activebackground=LIME_DARK if active else HOVER)
        self._render()

    def _render(self):
        if not hasattr(self, "canvas"):
            return
        which = 1 if self.which_var.get() == "Figure 1" else 2
        data = figure_summary(which)
        self._draw(data)
        if self.mode == "Dijkstra":
            path = " → ".join(data["path"])
            self.headline.configure(
                text="Shortest Path (Fig %d): %s = %d"
                     % (which, path, data["cost"]), fg=LIME)
            lines = ["From A to each vertex:"]
            for v in data["vertices"]:
                if v == "A":
                    continue
                p = " → ".join(graphs.build_path(data["prev"], v))
                lines.append("A → %-2s  cost %-2d  %s" % (v, data["dist"][v], p))
            detail = "\n".join(lines)
        else:
            self.headline.configure(
                text="MST Total (Fig %d): %d" % (which, data["total"]), fg=LIME)
            detail = "MST edges (%d):\n" % len(data["mst"])
            detail += "\n".join("  %s — %s  (cost %d)" % (u, v, w)
                                for u, v, w in data["mst"])
        self.out.configure(state="normal")
        self.out.delete("1.0", "end")
        self.out.insert("1.0", detail)
        self.out.configure(state="disabled")

    def _draw(self, data):
        c = self.canvas
        c.delete("all")
        w = max(c.winfo_width(), 520)
        h = max(c.winfo_height(), 380)
        verts = data["vertices"]
        n = len(verts)
        cx, cy = w / 2, h / 2
        radius = min(w, h) * 0.36
        pos = {}
        for i, v in enumerate(verts):
            angle = -math.pi / 2 + 2 * math.pi * i / n
            pos[v] = (cx + radius * math.cos(angle),
                      cy + radius * math.sin(angle))
        if self.mode == "Dijkstra":
            highlight = set()
            for a, b in zip(data["path"], data["path"][1:]):
                highlight.add(frozenset((a, b)))
        else:
            highlight = {frozenset((u, v)) for u, v, _ in data["mst"]}
        for u, v, weight in data["edges"]:
            x1, y1 = pos[u]
            x2, y2 = pos[v]
            hot = frozenset((u, v)) in highlight
            c.create_line(x1, y1, x2, y2,
                          fill=LIME if hot else "#2b405f",
                          width=3 if hot else 1)
            c.create_text((x1 + x2) / 2, (y1 + y2) / 2, text=str(weight),
                          fill=LIME if hot else MUTED,
                          font=("Segoe UI", 7))
        if self.mode == "Dijkstra":
            hot_nodes = set(data["path"])
        else:
            hot_nodes = {v for u, v, _ in data["mst"]} | {u for u, _, _ in data["mst"]}
        for v, (x, y) in pos.items():
            c.create_oval(x - 15, y - 15, x + 15, y + 15, fill=CARD_2,
                          outline=LIME if v in hot_nodes else "#3d5a7d",
                          width=2)
            c.create_text(x, y, text=v, fill=TEXT,
                          font=("Segoe UI", 9, "bold"))


# ---------------------------------------------------------------- run all
class RunAllWindow(BaseWindow):
    STEPS = [("hanoi", "Tower of Hanoi"),
             ("tree", "Binary Tree Traversals"),
             ("huffman", "Huffman Coding"),
             ("graphs", "Dijkstra & Prim")]

    def __init__(self, app, disks):
        self.disks = disks
        self.rows = {}
        self.text = ""
        self.running = False
        super().__init__(app, "all", "Run All Problems — Option 5", "▶", 800, 720)
        self._build_body()
        self.after(250, self.restart)

    def _build_body(self):
        tk.Label(self.body, text="Executing all modules...", bg=BG, fg=MUTED,
                 font=("Segoe UI", 10)).pack(anchor="w", pady=(0, 8))
        board = card(self.body)
        board.pack(fill="x")
        for key, label in self.STEPS:
            row = tk.Frame(board, bg=CARD, padx=14, pady=7)
            row.pack(fill="x")
            icon = tk.Label(row, text="○", bg=CARD, fg=MUTED, width=2,
                            font=("Segoe UI", 10))
            icon.pack(side="left")
            tk.Label(row, text=label, bg=CARD, fg=TEXT,
                     font=("Segoe UI", 10)).pack(side="left", padx=6)
            status = tk.Label(row, text="Waiting", bg=CARD, fg=MUTED,
                              font=("Segoe UI", 9))
            status.pack(side="right")
            self.rows[key] = (icon, status)
        self.progress = ttk.Progressbar(board, style="Lime.Horizontal.TProgressbar",
                                        maximum=100, value=0)
        self.progress.pack(fill="x", padx=14, pady=(6, 12))

        logcard = card(self.body)
        logcard.pack(fill="both", expand=True, pady=(12, 10))
        tk.Label(logcard, text="Run log", bg=CARD, fg=MUTED,
                 font=("Segoe UI", 9)).pack(anchor="w", padx=14, pady=(10, 2))
        self.log = self.app.make_text(logcard, height=8)
        self.log.pack(fill="both", expand=True, padx=12, pady=(2, 12))
        self.log.configure(state="disabled")

        foot = tk.Frame(self.body, bg=BG)
        foot.pack(fill="x")
        self.save_btn = make_button(foot, "Save Output", self.save,
                                    accent=True, pad=(16, 9))
        self.save_btn.pack(side="right")
        self.save_btn.configure(state="disabled")
        self.note = tk.Label(foot, text="", bg=BG, fg=MUTED,
                             font=("Segoe UI", 8))
        self.note.pack(side="left")

    def restart(self):
        if self.running:
            return
        self.running = True
        self.text = ""
        self.save_btn.configure(state="disabled")
        self.progress["value"] = 0
        for icon, status in self.rows.values():
            icon.configure(text="○", fg=MUTED)
            status.configure(text="Waiting", fg=MUTED)
        self._log("")
        self._log("[INFO] Starting all modules with n = %d..." % self.disks)
        self._step(0)

    def _step(self, index):
        if index >= len(self.STEPS):
            self._finish()
            return
        key, label = self.STEPS[index]
        try:
            output = collect_output(key, self.disks)
        except Exception as exc:                      # keep the window alive
            self._log("[ERROR] %s: %s" % (label, exc))
            self.rows[key][1].configure(text="Failed", fg=RED)
            self.running = False
            return
        self.text += output
        icon, status = self.rows[key]
        icon.configure(text="✓", fg=GREEN)
        status.configure(text="Completed", fg=GREEN)
        self.progress["value"] = (index + 1) * 100 / len(self.STEPS)
        self._log("[INFO] %s completed (%d characters)." % (label, len(output)))
        self.after(420, lambda: self._step(index + 1))

    def _finish(self):
        self.running = False
        self._log("[SUCCESS] All problems executed!")
        self.save_btn.configure(state="normal")
        self.note.configure(text="%d characters captured — same text as the console."
                                 % len(self.text))
        self.app.record_run("Run All Problems", self.text,
                            "all four problems (n = %d)" % self.disks)
        self.app.set_status("Run All finished (n = %d)" % self.disks)

    def _log(self, line):
        self.log.configure(state="normal")
        if line:
            self.log.insert("end", line + "\n")
        else:
            self.log.delete("1.0", "end")
        self.log.configure(state="disabled")
        self.log.see("end")

    def save(self):
        if not self.text.strip():
            messagebox.showinfo("Nothing to save", "Run the problems first.",
                                parent=self)
            return
        out_dir = os.path.join(os.path.dirname(os.path.dirname(
            os.path.abspath(__file__))), "output")
        path = filedialog.asksaveasfilename(
            parent=self, title="Save output", defaultextension=".txt",
            initialfile="gui_run_all.txt",
            initialdir=out_dir if os.path.isdir(out_dir) else None,
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
        if not path:
            return
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(self.text)
        self.note.configure(text="Saved to %s" % path)
        self.app.set_status("Saved run output to %s" % path)


# ---------------------------------------------------------------- history
class HistoryWindow(BaseWindow):
    def __init__(self, app):
        super().__init__(app, "history", "Output History", "◷", 940, 620)
        self._build_body()
        self.refresh()

    def _build_body(self):
        row = tk.Frame(self.body, bg=BG)
        row.pack(fill="both", expand=True)
        row.columnconfigure(0, weight=2)
        row.columnconfigure(1, weight=3)
        row.rowconfigure(0, weight=1)
        left = card(row)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        tk.Label(left, text="Runs this session", bg=CARD, fg=MUTED,
                 font=("Segoe UI", 9)).pack(anchor="w", padx=12, pady=(10, 4))
        self.listbox = tk.Listbox(left, bg=CARD_2, fg=TEXT, relief="flat",
                                  bd=0, highlightthickness=0,
                                  selectbackground=LIME, selectforeground=DARK,
                                  activestyle="none", font=("Segoe UI", 9))
        self.listbox.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.listbox.bind("<<ListboxSelect>>", self._show)
        right = card(row)
        right.grid(row=0, column=1, sticky="nsew")
        tk.Label(right, text="Saved output", bg=CARD, fg=MUTED,
                 font=("Segoe UI", 9)).pack(anchor="w", padx=12, pady=(10, 2))
        self.out = self.app.make_text(right, height=14)
        self.out.pack(fill="both", expand=True, padx=10, pady=(2, 8))
        self.out.configure(state="disabled")
        bar = tk.Frame(self.body, bg=BG)
        bar.pack(fill="x", pady=(10, 0))
        make_button(bar, "Save selected...", self.save).pack(side="right")
        make_button(bar, "Clear history", self.clear).pack(side="right", padx=8)

    def refresh(self):
        self.listbox.delete(0, "end")
        for item in reversed(self.app.history):
            self.listbox.insert("end", "%s   %s" % (item["time"], item["title"]))
        if self.app.history:
            self.listbox.selection_set(0)
            self._show(None)

    def _current(self):
        selection = self.listbox.curselection()
        if not selection:
            return None
        return self.app.history[len(self.app.history) - 1 - selection[0]]

    def _show(self, event):
        item = self._current()
        if item is None:
            return
        self.out.configure(state="normal")
        self.out.delete("1.0", "end")
        self.out.insert("1.0", item["text"])
        self.out.configure(state="disabled")

    def save(self):
        item = self._current()
        if item is None:
            messagebox.showinfo("Nothing to save", "Select a run first.",
                                parent=self)
            return
        path = filedialog.asksaveasfilename(
            parent=self, title="Save output", defaultextension=".txt",
            initialfile="gui_output.txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
        if not path:
            return
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(item["text"])
        self.app.set_status("Saved history item to %s" % path)

    def clear(self):
        self.app.history.clear()
        self.app.recent_var.set("Last Run: —\nStatus: Ready")
        self.refresh()
        self.out.configure(state="normal")
        self.out.delete("1.0", "end")
        self.out.configure(state="disabled")
        self.app.set_status("Output history cleared")


# ---------------------------------------------------------------- settings
class SettingsWindow(BaseWindow):
    def __init__(self, app):
        super().__init__(app, "settings", "Settings", "⚙", 580, 470)
        self.size_var = tk.IntVar(value=app.output_font)
        self._build_body()

    def _build_body(self):
        panel = card(self.body)
        panel.pack(fill="x")
        tk.Label(panel, text="Output font size", bg=CARD, fg=TEXT,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=14,
                                                     pady=(12, 4))
        for size, label in ((9, "Small"), (10, "Medium"), (12, "Large")):
            tk.Radiobutton(panel, text=label, variable=self.size_var, value=size,
                           command=self._apply, bg=CARD, fg=TEXT,
                           selectcolor=CARD_2, activebackground=CARD,
                           activeforeground=TEXT, font=("Segoe UI", 9),
                           highlightthickness=0).pack(anchor="w", padx=24)

        panel2 = card(self.body)
        panel2.pack(fill="x", pady=(12, 0))
        tk.Label(panel2, text="Session", bg=CARD, fg=TEXT,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=14,
                                                     pady=(12, 4))
        tk.Label(panel2, text="Output history and the Recent Run card live "
                              "only in this session.", bg=CARD, fg=MUTED,
                 font=("Segoe UI", 9), justify="left",
                 wraplength=480).pack(anchor="w", padx=14)
        make_button(panel2, "Clear output history", self._clear).pack(
            anchor="w", padx=14, pady=(8, 14))

        tk.Label(self.body, text="DCOMP320 Group G · GUI version 2\n"
                                  "Tkinter over the same four modules",
                 bg=BG, fg=MUTED, font=("Segoe UI", 8), justify="left").pack(
            anchor="w", pady=(14, 0))

    def _apply(self):
        self.app.apply_font(self.size_var.get())
        self.app.set_status("Output font size set to %d" % self.size_var.get())

    def _clear(self):
        self.app.history.clear()
        self.app.recent_var.set("Last Run: —\nStatus: Ready")
        self.app.set_status("Output history cleared")


def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser(
        description="DCOMP320 Group G - dashboard front end")
    parser.add_argument("--problem", choices=("hanoi", "tree", "huffman",
                                              "graphs", "all"),
                        help="open this problem as soon as the window appears")
    parser.add_argument("--disks", type=int, default=3, choices=range(1, 11),
                        metavar="1-10", help="number of disks (default 3)")
    args = parser.parse_args(argv)
    app = App()
    if args.problem:
        app.disks_var.set(str(args.disks))
        app.after(400, lambda: app.navigate(args.problem))
    app.mainloop()


if __name__ == "__main__":
    main()
