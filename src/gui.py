"""
gui.py  -  Graphical front end for the DCOMP320 Group G project.

Run:  py src/gui.py
      py src/gui.py --problem all --disks 3    (open with a problem already run)

The GUI is a thin layer over the same modules the console program uses
(tower_of_hanoi, tree_traversals, huffman, graphs), so every number it
shows is identical to the report.
"""
import contextlib
import io
import os
import sys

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
from tkinter import filedialog, messagebox

import graphs
import huffman
import tower_of_hanoi
import tree_traversals

BG = "#0d0d0b"
PANEL = "#151513"
PANEL_2 = "#1e1e1a"
HOVER = "#2a2a25"
TEXT = "#e9e9e2"
MUTED = "#8f8f84"
LIME = "#c8f048"
LIME_DARK = "#9dbf2e"

DISK_MESSAGE = "Please type a whole number from 1 to 10."
TITLES = {
    "hanoi": "Problem 1 - Tower of Hanoi",
    "tree": "Problem 2 - Tree Traversals",
    "huffman": "Problem 3 - Huffman Coding",
    "graphs": "Problem 4 - Dijkstra and Prim",
    "all": "all four problems",
}

WELCOME = """DCOMP320 FINAL PROJECT - GROUP G
Data Structures and Algorithms

Choose a problem on the left, or press Alt+5 to run all four.

Every result shown here comes from the same modules the console
program uses, so the numbers match the report exactly.
"""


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


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("DCOMP320 Group G - Data Structures Project")
        self.configure(bg=BG)
        self.geometry("1120x740")
        self.minsize(980, 640)
        self._centre()
        self.disks_var = tk.StringVar(value="3")
        self.status_var = tk.StringVar(value="Ready")
        self._build()
        self._set_output(WELCOME)
        self._bind_keys()

    def _centre(self):
        self.update_idletasks()
        w, h = 1120, 740
        x = max(0, (self.winfo_screenwidth() - w) // 2)
        y = max(0, (self.winfo_screenheight() - h) // 3)
        self.geometry("%dx%d+%d+%d" % (w, h, x, y))

    def _build(self):
        tk.Frame(self, bg=LIME, height=3).pack(fill="x")
        self._build_header()
        self._build_status()
        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True)
        self._build_sidebar(body)
        self._build_main(body)

    def _build_header(self):
        head = tk.Frame(self, bg=BG, padx=22, pady=16)
        head.pack(fill="x")
        left = tk.Frame(head, bg=BG)
        left.pack(side="left")
        title = tk.Frame(left, bg=BG)
        title.pack(anchor="w")
        tk.Label(title, text="DCOMP320", bg=BG, fg=LIME,
                 font=("Segoe UI", 16, "bold")).pack(side="left")
        tk.Label(title, text="  Final Project - Group G", bg=BG, fg=TEXT,
                 font=("Segoe UI", 16)).pack(side="left")
        tk.Label(left, text="Tower of Hanoi  ·  Tree Traversals  ·  Huffman Coding  ·  Dijkstra & Prim",
                 bg=BG, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", pady=(2, 0))
        tk.Label(head, text="30 November 2026", bg=BG, fg=MUTED,
                 font=("Segoe UI", 9)).pack(side="right")

    def _nav_button(self, parent, text, command, accent=False):
        bg = LIME if accent else PANEL_2
        fg = "#0d0d0b" if accent else TEXT
        hover = LIME_DARK if accent else HOVER
        btn = tk.Button(parent, text=text, command=command, anchor="w",
                        bg=bg, fg=fg, activebackground=hover,
                        activeforeground=fg, relief="flat", bd=0,
                        padx=14, pady=7, cursor="hand2",
                        font=("Segoe UI", 10, "bold" if accent else "normal"))
        btn.bind("<Enter>", lambda e: btn.configure(bg=hover))
        btn.bind("<Leave>", lambda e: btn.configure(bg=bg))
        btn.pack(fill="x", padx=14, pady=2)
        return btn

    def _build_sidebar(self, parent):
        side = tk.Frame(parent, bg=PANEL, width=270)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)

        tk.Label(side, text="PROBLEMS", bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=18, pady=(16, 4))
        self._nav_button(side, "1   Tower of Hanoi", lambda: self.run_problem("hanoi"))
        self._nav_button(side, "2   Tree Traversals", lambda: self.run_problem("tree"))
        self._nav_button(side, "3   Huffman Coding", lambda: self.run_problem("huffman"))
        self._nav_button(side, "4   Dijkstra & Prim", lambda: self.run_problem("graphs"))

        tk.Frame(side, bg="#2a2a25", height=1).pack(fill="x", padx=16, pady=10)
        self._nav_button(side, "5   Run All Problems", lambda: self.run_problem("all"), accent=True)
        self._nav_button(side, "Clear Output", self.clear_output)
        self._nav_button(side, "Save Output...", self.save_output)
        self._nav_button(side, "Exit", self.destroy)

    def _build_main(self, parent):
        main = tk.Frame(parent, bg=BG)
        main.pack(side="left", fill="both", expand=True, padx=(18, 22), pady=(0, 10))

        controls = tk.Frame(main, bg=BG)
        controls.pack(fill="x", pady=(4, 10))
        tk.Label(controls, text="Number of disks (Problem 1 and Run All):",
                 bg=BG, fg=TEXT, font=("Segoe UI", 10)).pack(side="left")
        self.disks_entry = tk.Spinbox(
            controls, from_=1, to=10, width=4, textvariable=self.disks_var,
            font=("Segoe UI", 11, "bold"), justify="center",
            bg=PANEL_2, fg=TEXT, insertbackground=LIME, relief="flat", bd=0,
            buttonbackground=PANEL_2, highlightthickness=1,
            highlightbackground="#34342e", highlightcolor=LIME)
        self.disks_entry.pack(side="left", padx=10, ipady=3)
        tk.Label(controls, text="Alt+1 to Alt+5 run from the keyboard",
                 bg=BG, fg=MUTED, font=("Segoe UI", 8)).pack(side="left", padx=8)

        pane = tk.Frame(main, bg=PANEL)
        pane.pack(fill="both", expand=True)
        self.output = tk.Text(pane, bg=BG, fg=TEXT, insertbackground=LIME,
                              font=("Consolas", 10), relief="flat", bd=0,
                              padx=16, pady=14, wrap="none", state="disabled",
                              selectbackground="#3a3a30")
        scroll = tk.Scrollbar(pane, command=self.output.yview,
                              bg=PANEL_2, troughcolor=BG, activebackground=LIME,
                              relief="flat", bd=0, width=12)
        self.output.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.output.pack(side="left", fill="both", expand=True)

        self.output.tag_configure("banner", foreground=LIME,
                                  font=("Consolas", 10, "bold"))

    def _build_status(self):
        bar = tk.Frame(self, bg=PANEL, padx=18, pady=6)
        bar.pack(fill="x", side="bottom")
        tk.Label(bar, textvariable=self.status_var, bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 8)).pack(side="left")
        tk.Label(bar, text="py src/gui.py", bg=PANEL, fg=MUTED,
                 font=("Consolas", 8)).pack(side="right")

    def _bind_keys(self):
        for i, name in enumerate(("hanoi", "tree", "huffman", "graphs", "all"), 1):
            self.bind_all("<Alt-Key-%d>" % i,
                          lambda e, p=name: self.run_problem(p))
        self.bind_all("<Control-s>", lambda e: self.save_output())

    def _set_output(self, text):
        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.insert("1.0", text)
        self.output.configure(state="disabled")
        self.update_idletasks()
        self.output.see("1.0")
        self.output.yview_moveto(0.0)

    def _set_status(self, text):
        self.status_var.set(text)

    def run_problem(self, problem):
        disks = 3
        if problem in ("hanoi", "all"):
            try:
                disks = parse_disks(self.disks_var.get())
            except ValueError as exc:
                messagebox.showwarning("Check the number of disks", str(exc),
                                       parent=self)
                self.disks_entry.focus_set()
                self.disks_entry.selection_range(0, "end")
                self._set_status("Wrong disk count - nothing was run")
                return
        self._set_status("Running %s..." % TITLES[problem])
        self.update_idletasks()
        try:
            text = collect_output(problem, disks)
        except Exception as exc:            # never leave a half-drawn window
            messagebox.showerror("Something went wrong",
                                 "%s: %s" % (type(exc).__name__, exc), parent=self)
            self._set_status("Stopped with an error")
            return
        self._set_output(text)
        suffix = " (n = %d)" % disks if problem in ("hanoi", "all") else ""
        self._set_status("Done - %s%s" % (TITLES[problem], suffix))

    def clear_output(self):
        self._set_output("")
        self._set_status("Output cleared")

    def save_output(self):
        text = self.output.get("1.0", "end-1c")
        if not text.strip():
            messagebox.showinfo("Nothing to save", "Run a problem first.",
                                parent=self)
            return
        out_dir = os.path.join(os.path.dirname(os.path.dirname(
            os.path.abspath(__file__))), "output")
        path = filedialog.asksaveasfilename(
            parent=self, title="Save output", defaultextension=".txt",
            initialfile="gui_output.txt",
            initialdir=out_dir if os.path.isdir(out_dir) else None,
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
        if not path:
            return
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
        self._set_status("Saved to %s" % path)


def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser(
        description="DCOMP320 Group G - graphical front end")
    parser.add_argument("--problem", choices=("hanoi", "tree", "huffman", "graphs", "all"),
                        help="open the window with this problem already run")
    parser.add_argument("--disks", type=int, default=3, choices=range(1, 11),
                        metavar="1-10", help="number of disks for problem 1 (default 3)")
    args = parser.parse_args(argv)

    app = App()
    if args.problem:
        app.disks_var.set(str(args.disks))
        app.after(300, lambda: app.run_problem(args.problem))
    app.mainloop()


if __name__ == "__main__":
    main()
