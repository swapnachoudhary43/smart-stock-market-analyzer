"""screens/history.py  v2.0"""

import tkinter as tk
from tkinter import ttk, messagebox
from db.database import get_search_history, clear_search_history


class HistoryTab(tk.Frame):

    BG     = "#070B14"
    BG2    = "#0C1220"
    BG3    = "#111827"
    ACCENT = "#3BFFA0"
    ACCENT2= "#38BDF8"
    ACCENT3= "#F59E0B"
    RED    = "#F43F5E"
    FG     = "#F1F5F9"
    FG2    = "#C1C9D3"
    FG3    = "#BAC0C8"
    BORDER = "#1E293B"

    def __init__(self, parent, username, app, **kwargs):
        super().__init__(parent, bg=self.BG)
        self.username = username
        self._build()
        self._load()

    def _build(self):
        hdr = tk.Frame(self, bg=self.BG)
        hdr.pack(fill="x", padx=20, pady=(16, 12))
        tk.Label(hdr, text="SEARCH HISTORY",
                 font=("Segoe UI Bold", 14),
                 bg=self.BG, fg=self.FG).pack(side="left")
        clear_btn = tk.Button(hdr, text="🗑  Clear All",
                               font=("Segoe UI", 9),
                               bg=self.BG2, fg=self.RED,
                               relief="flat", cursor="hand2",
                               padx=12, pady=5,
                               highlightthickness=1,
                               highlightbackground=self.RED,
                               command=self._clear)
        clear_btn.pack(side="right")

        tbl = tk.Frame(self, bg=self.BG2, highlightthickness=1,
                       highlightbackground=self.BORDER)
        tbl.pack(fill="both", expand=True, padx=20, pady=(0, 16))
        tk.Frame(tbl, bg=self.ACCENT3, height=2).pack(fill="x")

        style = ttk.Style()
        style.configure("Hist.Treeview",
                        background=self.BG2, foreground=self.FG2,
                        fieldbackground=self.BG2, rowheight=28,
                        font=("Segoe UI", 10), borderwidth=0)
        style.configure("Hist.Treeview.Heading",
                        background=self.BG3, foreground=self.ACCENT,
                        font=("Segoe UI Bold", 9), relief="flat")
        style.map("Hist.Treeview", background=[("selected","#1a2e25")])

        cols = ("Symbol", "Company", "Searched At")
        self._tree = ttk.Treeview(tbl, columns=cols,
                                   show="headings", style="Hist.Treeview")
        for col, w in zip(cols, [120, 300, 220]):
            self._tree.heading(col, text=col)
            self._tree.column(col, width=w, anchor="center")

        sb = ttk.Scrollbar(tbl, orient="vertical", command=self._tree.yview)
        self._tree.configure(yscrollcommand=sb.set)
        self._tree.pack(side="left", fill="both", expand=True, padx=4, pady=4)
        sb.pack(side="right", fill="y")

    def _load(self):
        for r in self._tree.get_children():
            self._tree.delete(r)
        for symbol, company, searched_at in get_search_history(self.username):
            self._tree.insert("", "end", values=(symbol, company, searched_at))

    def _clear(self):
        if messagebox.askyesno("Clear", "Clear all search history?"):
            clear_search_history(self.username)
            self._load()