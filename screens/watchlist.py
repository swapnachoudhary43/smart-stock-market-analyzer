"""
screens/watchlist.py  v2.0
"""

import tkinter as tk
from tkinter import ttk, messagebox
from db.database import get_watchlist, delete_watchlist_item, add_to_watchlist


class WatchlistTab(tk.Frame):

    BG     = "#070B14"
    BG2    = "#0C1220"
    BG3    = "#111827"
    ACCENT = "#3BFFA0"
    ACCENT2= "#38BDF8"
    RED    = "#F43F5E"
    FG     = "#F1F5F9"
    FG2    = "#B6C1D0"
    FG3    = "#B1BBC9"
    BORDER = "#1E293B"
    BORDER2= "#334155"

    def __init__(self, parent, username, app, **kwargs):
        super().__init__(parent, bg=self.BG)
        self.username = username
        self._build()
        self._load()

    def _build(self):
        # Add bar
        top = tk.Frame(self, bg=self.BG2, highlightthickness=1,
                       highlightbackground=self.BORDER)
        top.pack(fill="x", padx=20, pady=(16, 12))
        tk.Frame(top, bg=self.ACCENT, height=2).pack(fill="x")

        form = tk.Frame(top, bg=self.BG2)
        form.pack(fill="x", padx=16, pady=12)
        tk.Label(form, text="ADD TO WATCHLIST",
                 font=("Segoe UI Bold", 8),
                 bg=self.BG2, fg=self.FG3).pack(side="left", padx=(0, 14))
        tk.Label(form, text="SYMBOL",
                 font=("Segoe UI Bold", 7),
                 bg=self.BG2, fg=self.FG3).pack(side="left", padx=(0, 6))
        self._sym_var = tk.StringVar()
        e = tk.Entry(form, textvariable=self._sym_var,
                     font=("Segoe UI Bold", 12),
                     bg=self.BG3, fg=self.ACCENT,
                     insertbackground=self.ACCENT,
                     relief="flat", width=10,
                     highlightthickness=1,
                     highlightbackground=self.BORDER2,
                     highlightcolor=self.ACCENT)
        e.pack(side="left", ipady=6, ipadx=8, padx=(0, 14))
        e.bind("<Return>", lambda ev: self._add())
        add_btn = tk.Button(form, text="+ ADD",
                             font=("Segoe UI Bold", 9),
                             bg=self.ACCENT, fg=self.BG,
                             relief="flat", cursor="hand2",
                             padx=14, pady=6, command=self._add)
        add_btn.pack(side="left")

        # Table
        tbl = tk.Frame(self, bg=self.BG2, highlightthickness=1,
                       highlightbackground=self.BORDER)
        tbl.pack(fill="both", expand=True, padx=20, pady=(0, 16))
        tk.Frame(tbl, bg=self.ACCENT2, height=2).pack(fill="x")

        style = ttk.Style()
        style.configure("Watch.Treeview",
                        background=self.BG2, foreground=self.FG2,
                        fieldbackground=self.BG2, rowheight=30,
                        font=("Segoe UI", 10), borderwidth=0)
        style.configure("Watch.Treeview.Heading",
                        background=self.BG3, foreground=self.ACCENT,
                        font=("Segoe UI Bold", 9), relief="flat")
        style.map("Watch.Treeview", background=[("selected", "#0d1e30")])

        cols = ("Symbol", "Company", "Added On")
        self._tree = ttk.Treeview(tbl, columns=cols,
                                   show="headings", style="Watch.Treeview")
        for col, w in zip(cols, [120, 300, 180]):
            self._tree.heading(col, text=col)
            self._tree.column(col, width=w, anchor="center")

        sb = ttk.Scrollbar(tbl, orient="vertical", command=self._tree.yview)
        self._tree.configure(yscrollcommand=sb.set)
        self._tree.pack(side="left", fill="both", expand=True, padx=4, pady=4)
        sb.pack(side="right", fill="y")

        del_btn = tk.Button(tbl, text="🗑  Remove Selected",
                             font=("Segoe UI", 8),
                             bg=self.BG2, fg=self.RED,
                             relief="flat", cursor="hand2",
                             padx=10, pady=4, command=self._delete)
        del_btn.pack(anchor="e", padx=12, pady=(4, 8))

    def _load(self):
        for r in self._tree.get_children():
            self._tree.delete(r)
        for item_id, symbol, company, added_at in get_watchlist(self.username):
            self._tree.insert("", "end", iid=str(item_id),
                              values=(symbol, company, added_at[:10]))

    def _add(self):
        sym = self._sym_var.get().strip().upper()
        if not sym:
            messagebox.showwarning("Input", "Enter a symbol.")
            return
        add_to_watchlist(self.username, sym, sym)
        self._sym_var.set("")
        self._load()

    def _delete(self):
        selected = self._tree.selection()
        if not selected:
            messagebox.showwarning("Delete", "Select a row.")
            return
        for iid in selected:
            delete_watchlist_item(int(iid))
        self._load()