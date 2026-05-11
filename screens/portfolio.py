"""
screens/portfolio.py  v2.0
───────────────────────────
Premium portfolio tracker with P&L cards and pie chart.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading

try:
    import yfinance as yf
    import matplotlib
    matplotlib.use("TkAgg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    LIBS_OK = True
except ImportError:
    LIBS_OK = False

from db.database import add_to_portfolio, get_portfolio, delete_portfolio_item


class PortfolioTab(tk.Frame):

    BG      = "#070B14"
    BG2     = "#0C1220"
    BG3     = "#111827"
    ACCENT  = "#3BFFA0"
    ACCENT2 = "#38BDF8"
    ACCENT3 = "#F59E0B"
    RED     = "#F43F5E"
    FG      = "#F1F5F9"
    FG2     = "#B4BCC6"
    FG3     = "#B7C5D7"
    BORDER  = "#1E293B"
    BORDER2 = "#334155"

    def __init__(self, parent, username, app, **kwargs):
        super().__init__(parent, bg=self.BG)
        self.username = username
        self.app      = app
        self._build()
        self._load()

    # ─────────────────────────────────────────────────────
    def _build(self):
        # Header + add form
        top = tk.Frame(self, bg=self.BG2,
                       highlightthickness=1,
                       highlightbackground=self.BORDER)
        top.pack(fill="x", padx=20, pady=(16, 12))
        tk.Frame(top, bg=self.ACCENT2, height=2).pack(fill="x")

        form = tk.Frame(top, bg=self.BG2)
        form.pack(fill="x", padx=16, pady=12)

        tk.Label(form, text="ADD HOLDING",
                 font=("Segoe UI Bold", 8),
                 bg=self.BG2, fg=self.FG3).pack(side="left", padx=(0, 16))

        self._add_vars = {}
        for label, width, placeholder in [
            ("Symbol", 8, "AAPL"),
            ("Shares", 7, "10"),
            ("Buy Price $", 9, "150.00")
        ]:
            tk.Label(form, text=label.upper(),
                     font=("Segoe UI Bold", 7),
                     bg=self.BG2, fg=self.FG3).pack(side="left", padx=(0, 4))
            var = tk.StringVar()
            e = tk.Entry(form, textvariable=var,
                         font=("Segoe UI", 10),
                         bg=self.BG3, fg=self.FG,
                         insertbackground=self.ACCENT,
                         relief="flat", width=width,
                         highlightthickness=1,
                         highlightbackground=self.BORDER2,
                         highlightcolor=self.ACCENT)
            e.pack(side="left", ipady=6, ipadx=6, padx=(0, 14))
            self._add_vars[label] = var

        add_btn = tk.Button(form, text="+ ADD",
                             font=("Segoe UI Bold", 9),
                             bg=self.ACCENT, fg=self.BG,
                             relief="flat", cursor="hand2",
                             padx=14, pady=6,
                             command=self._add_stock)
        add_btn.pack(side="left", padx=(0, 10))

        refresh_btn = tk.Button(form, text="⟳ Refresh P&L",
                                 font=("Segoe UI", 9),
                                 bg=self.BG3, fg=self.ACCENT2,
                                 relief="flat", cursor="hand2",
                                 padx=12, pady=6,
                                 highlightthickness=1,
                                 highlightbackground=self.ACCENT2,
                                 command=self._refresh_pnl)
        refresh_btn.pack(side="left")

        # Body
        body = tk.Frame(self, bg=self.BG)
        body.pack(fill="both", expand=True, padx=20, pady=(0, 16))

        # Table
        tbl_wrap = tk.Frame(body, bg=self.BG2,
                            highlightthickness=1,
                            highlightbackground=self.BORDER)
        tbl_wrap.pack(side="left", fill="both", expand=True)
        tk.Frame(tbl_wrap, bg=self.ACCENT3, height=2).pack(fill="x")

        tk.Label(tbl_wrap, text="HOLDINGS",
                 font=("Segoe UI Bold", 8),
                 bg=self.BG2, fg=self.FG3).pack(anchor="w", padx=14, pady=(8, 4))

        style = ttk.Style()
        style.configure("Port.Treeview",
                        background=self.BG2, foreground=self.FG2,
                        fieldbackground=self.BG2, rowheight=28,
                        font=("Segoe UI", 9), borderwidth=0)
        style.configure("Port.Treeview.Heading",
                        background=self.BG3, foreground=self.ACCENT,
                        font=("Segoe UI Bold", 8), relief="flat")
        style.map("Port.Treeview", background=[("selected", "#1a2e25")])

        cols = ("Symbol", "Shares", "Buy Price", "Current", "P&L", "P&L %", "Added")
        self._tree = ttk.Treeview(tbl_wrap, columns=cols,
                                   show="headings", style="Port.Treeview")
        for col, w in zip(cols, [80, 70, 90, 90, 90, 80, 100]):
            self._tree.heading(col, text=col)
            self._tree.column(col, width=w, anchor="center")

        sb = ttk.Scrollbar(tbl_wrap, orient="vertical", command=self._tree.yview)
        self._tree.configure(yscrollcommand=sb.set)
        self._tree.pack(side="left", fill="both", expand=True, padx=4, pady=4)
        sb.pack(side="right", fill="y")

        del_btn = tk.Button(tbl_wrap, text="🗑  Remove Selected",
                             font=("Segoe UI", 8),
                             bg=self.BG2, fg=self.RED,
                             relief="flat", cursor="hand2",
                             padx=10, pady=4,
                             command=self._delete)
        del_btn.pack(anchor="e", padx=12, pady=(4, 8))

        # Right panel
        right = tk.Frame(body, bg=self.BG, width=280)
        right.pack(side="right", fill="y", padx=(12, 0))
        right.pack_propagate(False)

        # Summary cards
        self._sum_labels = {}
        sum_defs = [
            ("Total Invested", self.ACCENT2),
            ("Current Value",  self.FG),
            ("Total P&L",      self.ACCENT),
            ("Return %",       self.ACCENT),
        ]
        for label, color in sum_defs:
            card = tk.Frame(right, bg=self.BG2,
                            highlightthickness=1,
                            highlightbackground=self.BORDER)
            card.pack(fill="x", pady=3)
            inner = tk.Frame(card, bg=self.BG2)
            inner.pack(fill="x", padx=14, pady=8)
            tk.Label(inner, text=label.upper(),
                     font=("Segoe UI Bold", 7),
                     bg=self.BG2, fg=self.FG3).pack(anchor="w")
            lbl = tk.Label(inner, text="—",
                           font=("Segoe UI Bold", 14),
                           bg=self.BG2, fg=color)
            lbl.pack(anchor="w")
            self._sum_labels[label] = lbl

        # Pie chart
        self._pie_frame = tk.Frame(right, bg=self.BG2,
                                   highlightthickness=1,
                                   highlightbackground=self.BORDER)
        self._pie_frame.pack(fill="both", expand=True, pady=(8, 0))
        tk.Frame(self._pie_frame, bg=self.ACCENT3, height=2).pack(fill="x")
        tk.Label(self._pie_frame, text="ALLOCATION",
                 font=("Segoe UI Bold", 8),
                 bg=self.BG2, fg=self.FG3).pack(pady=(8, 0))
        tk.Label(self._pie_frame, text="Add holdings &\nRefresh P&L",
                 font=("Segoe UI", 9),
                 bg=self.BG2, fg=self.FG3,
                 justify="center").place(relx=0.5, rely=0.6, anchor="center")

    # ─────────────────────────────────────────────────────
    def _add_stock(self):
        sym    = self._add_vars["Symbol"].get().strip().upper()
        shares = self._add_vars["Shares"].get().strip()
        price  = self._add_vars["Buy Price $"].get().strip()
        if not sym or not shares or not price:
            messagebox.showwarning("Input", "Fill all fields.")
            return
        try:
            add_to_portfolio(self.username, sym, sym, float(shares), float(price))
            for v in self._add_vars.values():
                v.set("")
            self._load()
        except ValueError:
            messagebox.showerror("Error", "Shares and Price must be numbers.")

    def _load(self):
        for r in self._tree.get_children():
            self._tree.delete(r)
        for r in get_portfolio(self.username):
            item_id, symbol, company, shares, buy_price, added_at = r
            self._tree.insert("", "end", iid=str(item_id), values=(
                symbol, f"{shares:.1f}", f"${buy_price:.2f}",
                "—", "—", "—", added_at[:10]
            ))

    def _refresh_pnl(self):
        rows = get_portfolio(self.username)
        if not rows:
            messagebox.showinfo("Portfolio", "No holdings yet.")
            return
        symbols = list(set(r[1] for r in rows))
        threading.Thread(target=self._fetch_prices, args=(rows, symbols), daemon=True).start()

    def _fetch_prices(self, rows, symbols):
        prices = {}
        for sym in symbols:
            try:
                prices[sym] = yf.Ticker(sym).fast_info.last_price
            except Exception:
                prices[sym] = None
        self.after(0, lambda: self._update_pnl(rows, prices))

    def _update_pnl(self, rows, prices):
        total_inv = total_cur = 0
        allocation = {}
        for r in self._tree.get_children():
            self._tree.delete(r)

        for item_id, symbol, company, shares, buy_price, added_at in rows:
            invested = shares * buy_price
            total_inv += invested
            current = prices.get(symbol)

            if current:
                cur_val = shares * current
                pnl     = cur_val - invested
                pct     = (pnl / invested) * 100
                total_cur += cur_val
                allocation[symbol] = cur_val
                tag = "up" if pnl >= 0 else "dn"
                self._tree.insert("", "end", iid=str(item_id), tags=(tag,), values=(
                    symbol, f"{shares:.1f}", f"${buy_price:.2f}",
                    f"${current:.2f}", f"${pnl:+.2f}", f"{pct:+.1f}%",
                    added_at[:10]
                ))
            else:
                total_cur += invested
                allocation[symbol] = invested
                self._tree.insert("", "end", iid=str(item_id), values=(
                    symbol, f"{shares:.1f}", f"${buy_price:.2f}",
                    "—", "—", "—", added_at[:10]
                ))

        self._tree.tag_configure("up", foreground=self.ACCENT)
        self._tree.tag_configure("dn", foreground=self.RED)

        total_pnl = total_cur - total_inv
        ret_pct   = (total_pnl / total_inv * 100) if total_inv else 0
        c = self.ACCENT if total_pnl >= 0 else self.RED

        self._sum_labels["Total Invested"].config(text=f"${total_inv:,.2f}", fg=self.ACCENT2)
        self._sum_labels["Current Value"].config(text=f"${total_cur:,.2f}", fg=self.FG)
        self._sum_labels["Total P&L"].config(text=f"${total_pnl:+,.2f}", fg=c)
        self._sum_labels["Return %"].config(text=f"{ret_pct:+.2f}%", fg=c)

        self._draw_pie(allocation)

    def _draw_pie(self, allocation):
        for w in self._pie_frame.winfo_children():
            w.destroy()
        tk.Frame(self._pie_frame, bg=self.ACCENT3, height=2).pack(fill="x")
        tk.Label(self._pie_frame, text="ALLOCATION",
                 font=("Segoe UI Bold", 8),
                 bg=self.BG2, fg=self.FG3).pack(pady=(8, 0))
        if not allocation:
            return
        fig, ax = plt.subplots(figsize=(2.8, 2.8), facecolor=self.BG2)
        ax.set_facecolor(self.BG2)
        colors = ["#3BFFA0","#38BDF8","#F59E0B","#F43F5E","#A78BFA","#34D399","#FB923C"]
        wedges, _, autotexts = ax.pie(
            list(allocation.values()),
            labels=list(allocation.keys()),
            autopct="%1.0f%%",
            colors=colors[:len(allocation)],
            startangle=140,
            textprops={"color": "#F1F5F9", "fontsize": 7.5}
        )
        for at in autotexts:
            at.set_fontsize(7)
            at.set_color(self.BG)
        fig.tight_layout(pad=0.5)
        canvas = FigureCanvasTkAgg(fig, master=self._pie_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=4, pady=4)
        plt.close(fig)

    def _delete(self):
        selected = self._tree.selection()
        if not selected:
            messagebox.showwarning("Delete", "Select a row first.")
            return
        if messagebox.askyesno("Remove", "Remove selected holding?"):
            for iid in selected:
                delete_portfolio_item(int(iid))
            self._load()