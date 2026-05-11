"""screens/analyzer.py  v3.0 — Typography overhaul"""
import tkinter as tk
from tkinter import ttk, messagebox
import threading, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import theme as T

try:
    import yfinance as yf
    import pandas as pd
    import numpy as np
    from sklearn.linear_model import LinearRegression
    import matplotlib
    matplotlib.use("TkAgg")
    import matplotlib.pyplot as plt
    import matplotlib.ticker as mticker
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    LIBS_OK = True
except ImportError:
    LIBS_OK = False

from db.database import add_search, add_to_watchlist


class AnalyzerTab(tk.Frame):

    PERIODS = ["1mo", "3mo", "6mo", "1y", "2y", "5y"]

    def __init__(self, parent, username, app, **kwargs):
        super().__init__(parent, bg=T.BG)
        self.username = username
        self.app      = app
        self._df      = None
        self._build()

    def _build(self):
        # ── Search bar ────────────────────────────────────
        bar = tk.Frame(self, bg=T.BG2, highlightthickness=1,
                       highlightbackground=T.BORDER)
        bar.pack(fill="x", padx=20, pady=(16, 12))
        tk.Frame(bar, bg=T.ACCENT, height=3).pack(fill="x")

        inner = tk.Frame(bar, bg=T.BG2)
        inner.pack(fill="x", padx=18, pady=14)

        tk.Label(inner, text="SYMBOL", font=T.L1,
                 bg=T.BG2, fg=T.FG3).pack(side="left", padx=(0, 8))

        sym_wrap = tk.Frame(inner, bg=T.ACCENT, padx=2, pady=2)
        sym_wrap.pack(side="left")
        self._symbol_var = tk.StringVar(value="AAPL")
        sym_e = tk.Entry(sym_wrap, textvariable=self._symbol_var,
                         font=(T.F, 15, "bold"),
                         bg=T.BG3, fg=T.ACCENT,
                         insertbackground=T.ACCENT,
                         relief="flat", width=9)
        sym_e.pack(ipady=8, ipadx=10)
        sym_e.bind("<Return>", lambda e: self._fetch())

        tk.Label(inner, text="PERIOD", font=T.L1,
                 bg=T.BG2, fg=T.FG3).pack(side="left", padx=(20, 8))

        self._period_var = tk.StringVar(value="6mo")
        style = ttk.Style()
        style.theme_use("default")
        style.configure("P.TCombobox", fieldbackground=T.BG3, background=T.BG3,
                        foreground=T.WHITE, arrowcolor=T.ACCENT,
                        bordercolor=T.BORDER2, selectbackground=T.BG3,
                        selectforeground=T.WHITE)
        cb = ttk.Combobox(inner, textvariable=self._period_var,
                          values=self.PERIODS, width=6, state="readonly",
                          font=(T.F, 11), style="P.TCombobox")
        cb.pack(side="left", padx=(0, 18), ipady=5)

        analyze_btn = tk.Button(inner, text="  ANALYZE  →",
                                 font=(T.F, 11, "bold"),
                                 bg=T.ACCENT, fg=T.BG,
                                 relief="flat", cursor="hand2",
                                 padx=18, pady=10, bd=0,
                                 command=self._fetch)
        analyze_btn.pack(side="left", padx=(0, 10))
        analyze_btn.bind("<Enter>", lambda e: analyze_btn.config(bg=T.ACCENT2))
        analyze_btn.bind("<Leave>", lambda e: analyze_btn.config(bg=T.ACCENT))

        watch_btn = tk.Button(inner, text="+ Watchlist",
                               font=(T.F, 10),
                               bg=T.BG3, fg=T.ACCENT2,
                               relief="flat", cursor="hand2",
                               padx=14, pady=10,
                               highlightthickness=1,
                               highlightbackground=T.ACCENT2,
                               command=self._add_watchlist)
        watch_btn.pack(side="left")

        self._status_var = tk.StringVar(value="Ready — Enter a symbol and click ANALYZE")
        tk.Label(inner, textvariable=self._status_var,
                 font=(T.F, 9), bg=T.BG2, fg=T.FG2).pack(side="right")

        # ── Info Cards ────────────────────────────────────
        cards_row = tk.Frame(self, bg=T.BG)
        cards_row.pack(fill="x", padx=20, pady=(0, 12))

        card_defs = [
            ("price",  "CURRENT PRICE", "#FFFFFF",  "#3BFFA0"),
            ("change", "CHANGE",        "#FFFFFF",  "#3BFFA0"),
            ("open",   "OPEN",          "#FFFFFF",  "#38BDF8"),
            ("high",   "DAY HIGH",      "#3BFFA0",  "#3BFFA0"),
            ("low",    "DAY LOW",       "#F43F5E",  "#F43F5E"),
            ("volume", "VOLUME",        "#FFFFFF",  "#38BDF8"),
            ("signal", "SIGNAL",        "#F59E0B",  "#F59E0B"),
        ]
        self._cards = {}
        for key, label, val_color, strip_color in card_defs:
            card = tk.Frame(cards_row, bg=T.BG2, highlightthickness=1,
                            highlightbackground=T.BORDER)
            card.pack(side="left", fill="x", expand=True, padx=3)
            tk.Frame(card, bg=strip_color, height=3).pack(fill="x")
            tk.Label(card, text=label, font=(T.F, 7, "bold"),
                     bg=T.BG2, fg="#AEB7C1").pack(pady=(10, 3))
            val = tk.Label(card, text="—", font=(T.F, 15, "bold"),
                           bg=T.BG2, fg=val_color)
            val.pack(pady=(0, 10))
            self._cards[key] = (val, val_color)

        # ── Body ──────────────────────────────────────────
        body = tk.Frame(self, bg=T.BG)
        body.pack(fill="both", expand=True, padx=20, pady=(0, 16))

        # Chart area
        self._chart_wrap = tk.Frame(body, bg=T.BG2, highlightthickness=1,
                                    highlightbackground=T.BORDER)
        self._chart_wrap.pack(side="left", fill="both", expand=True)
        ph = tk.Frame(self._chart_wrap, bg=T.BG2)
        ph.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(ph, text="📊", font=("Segoe UI Emoji", 44),
                 bg=T.BG2, fg=T.FG3).pack()
        tk.Label(ph, text="Enter a symbol and click ANALYZE",
                 font=(T.F, 13), bg=T.BG2, fg=T.FG2).pack(pady=(10, 5))
        tk.Label(ph, text="AAPL  ·  TSLA  ·  GOOGL  ·  TCS.NS  ·  RELIANCE.NS",
                 font=(T.F, 10), bg=T.BG2, fg=T.FG3).pack()

        # Right panel
        right = tk.Frame(body, bg=T.BG, width=310)
        right.pack(side="right", fill="y", padx=(14, 0))
        right.pack_propagate(False)

        # ML card
        ml_card = tk.Frame(right, bg=T.BG2, highlightthickness=1,
                           highlightbackground=T.BORDER)
        ml_card.pack(fill="x", pady=(0, 12))
        tk.Frame(ml_card, bg=T.ACCENT3, height=3).pack(fill="x")
        tk.Label(ml_card, text="🤖  ML PREDICTION", font=(T.F, 11, "bold"),
                 bg=T.BG2, fg=T.ACCENT3).pack(pady=(12, 6))
        self._pred_var = tk.StringVar(value="Run analysis to\nget price prediction")
        tk.Label(ml_card, textvariable=self._pred_var,
                 font=(T.F, 10), bg=T.BG2, fg=T.FG,
                 justify="center", wraplength=280).pack(pady=(0, 14))

        # Table
        tk.Label(right, text="RECENT DATA", font=T.L1,
                 bg=T.BG, fg=T.FG3).pack(anchor="w", pady=(4, 6))

        tbl_wrap = tk.Frame(right, bg=T.BG2, highlightthickness=1,
                            highlightbackground=T.BORDER)
        tbl_wrap.pack(fill="both", expand=True)

        style.configure("Ana.Treeview", background=T.BG2, foreground=T.FG,
                        fieldbackground=T.BG2, rowheight=26, font=(T.F, 9), borderwidth=0)
        style.configure("Ana.Treeview.Heading", background=T.BG3, foreground=T.ACCENT,
                        font=(T.F, 9, "bold"), relief="flat")
        style.map("Ana.Treeview", background=[("selected", "#1a2e25")])

        cols = ("Date", "Close", "Volume")
        self._tree = ttk.Treeview(tbl_wrap, columns=cols, show="headings",
                                   style="Ana.Treeview", height=18)
        for col, w in zip(cols, [100, 85, 105]):
            self._tree.heading(col, text=col)
            self._tree.column(col, width=w, anchor="center")
        sb = ttk.Scrollbar(tbl_wrap, orient="vertical", command=self._tree.yview)
        self._tree.configure(yscrollcommand=sb.set)
        self._tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

    def _fetch(self):
        sym = self._symbol_var.get().strip().upper()
        if not sym:
            messagebox.showwarning("Input", "Enter a symbol.")
            return
        self._status_var.set(f"⏳  Fetching {sym}...")
        self.update_idletasks()
        threading.Thread(target=self._fetch_thread, args=(sym,), daemon=True).start()

    def _fetch_thread(self, symbol):
        try:
            period = self._period_var.get()
            ticker = yf.Ticker(symbol)
            df     = ticker.history(period=period)
            if df.empty:
                self.after(0, lambda: messagebox.showerror("Not Found",
                           f"No data for '{symbol}'."))
                self.after(0, lambda: self._status_var.set("❌  Symbol not found"))
                return
            info = {}
            try:
                fi = ticker.fast_info
                info["price"]  = f"${fi.last_price:.2f}"
                info["open"]   = f"${fi.open:.2f}"
                info["high"]   = f"${fi.day_high:.2f}"
                info["low"]    = f"${fi.day_low:.2f}"
                info["volume"] = f"{int(fi.three_month_average_volume):,}"
                prev = df["Close"].iloc[-2] if len(df) > 1 else df["Close"].iloc[-1]
                chg  = fi.last_price - prev
                pct  = (chg / prev) * 100
                info["change"]     = f"{'+'if chg>=0 else ''}{chg:.2f} ({pct:+.1f}%)"
                info["change_pos"] = chg >= 0
            except Exception:
                last = df["Close"].iloc[-1]
                info["price"]  = f"${last:.2f}"
                info["open"]   = f"${df['Open'].iloc[-1]:.2f}"
                info["high"]   = f"${df['High'].iloc[-1]:.2f}"
                info["low"]    = f"${df['Low'].iloc[-1]:.2f}"
                info["volume"] = f"{int(df['Volume'].iloc[-1]):,}"
                info["change"] = "—"
                info["change_pos"] = True
            company = symbol
            try:
                company = ticker.info.get("longName", symbol)
            except Exception:
                pass
            self._df = df
            self.after(0, lambda: self._update_ui(symbol, company, df, info))
        except Exception as e:
            self.after(0, lambda: messagebox.showerror("Error", str(e)))
            self.after(0, lambda: self._status_var.set("❌  Error fetching data"))

    def _update_ui(self, symbol, company, df, info):
        for key, (lbl, default_color) in self._cards.items():
            val   = info.get(key, "—")
            color = default_color
            if key == "change":
                color = "#3BFFA0" if info.get("change_pos", True) else "#F43F5E"
            elif key in ("price", "open", "volume"):
                color = "#FFFFFF"   # bright white for neutral values
            lbl.config(text=val, fg=color)
        signal, pred_text, sig_color = self._ml_predict(df)
        self._pred_var.set(pred_text)
        self._cards["signal"][0].config(text=signal, fg=sig_color)
        for row in self._tree.get_children():
            self._tree.delete(row)
        for date, row in df.tail(30).iloc[::-1].iterrows():
            self._tree.insert("", "end", values=(
                str(date)[:10], f"${row['Close']:.2f}", f"{int(row['Volume']):,}"))
        self._draw_chart(symbol, company, df)
        add_search(self.username, symbol, company)
        self._status_var.set(f"✅  {company} ({symbol})  ·  {len(df)} sessions loaded")

    def _ml_predict(self, df):
        try:
            closes = df["Close"].values
            X = np.arange(len(closes)).reshape(-1, 1)
            model = LinearRegression().fit(X, closes)
            predicted = model.predict([[len(closes)]])[0]
            current   = closes[-1]
            change    = ((predicted - current) / current) * 100
            sma20 = np.mean(closes[-20:]) if len(closes) >= 20 else np.mean(closes)
            sma50 = np.mean(closes[-50:]) if len(closes) >= 50 else np.mean(closes)
            if sma20 > sma50 and change > 0:
                signal, sig_color = "BUY ↑", T.ACCENT
            elif sma20 < sma50 and change < 0:
                signal, sig_color = "SELL ↓", T.RED
            else:
                signal, sig_color = "HOLD →", T.ACCENT3
            pred_text = (f"Next Close Estimate\n${predicted:.2f}  "
                         f"({'+'if change>0 else ''}{change:.1f}%)\n\n"
                         f"SMA-20:  ${sma20:.2f}\n"
                         f"SMA-50:  ${sma50:.2f}\n"
                         f"R² Score:  {model.score(X,closes):.3f}")
            return signal, pred_text, sig_color
        except Exception as e:
            return "HOLD →", f"Prediction unavailable\n{e}", T.ACCENT3

    def _draw_chart(self, symbol, company, df):
        for w in self._chart_wrap.winfo_children():
            w.destroy()
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8.5, 5.8),
                                        gridspec_kw={"height_ratios": [3, 1]},
                                        facecolor=T.BG2)
        fig.subplots_adjust(left=0.07, right=0.98, top=0.93, bottom=0.07, hspace=0.08)
        dates  = df.index
        closes = df["Close"].values
        volume = df["Volume"].values

        ax1.set_facecolor(T.BG)
        ax1.plot(dates, closes, color=T.ACCENT, linewidth=2, zorder=3, label="Close")
        ax1.fill_between(dates, closes, closes.min()*0.995, color=T.ACCENT, alpha=0.07, zorder=2)
        if len(closes) >= 20:
            sma20 = pd.Series(closes).rolling(20).mean()
            ax1.plot(dates, sma20, color=T.ACCENT2, linewidth=1.2,
                     linestyle="--", alpha=0.7, label="SMA 20", zorder=3)
        if len(closes) >= 50:
            sma50 = pd.Series(closes).rolling(50).mean()
            ax1.plot(dates, sma50, color=T.ACCENT3, linewidth=1.2,
                     linestyle="--", alpha=0.7, label="SMA 50", zorder=3)
        ax1.set_title(f"{company}  ({symbol})", color=T.WHITE, fontsize=12,
                      fontweight="bold", loc="left", pad=12, fontfamily=T.F)
        ax1.yaxis.set_major_formatter(mticker.FormatStrFormatter("$%.0f"))
        ax1.tick_params(colors=T.FG2, labelsize=9, length=0)
        ax1.set_xticklabels([])
        for s in ax1.spines.values(): s.set_visible(False)
        ax1.grid(color=T.BORDER, linewidth=0.6)
        ax1.legend(fontsize=9, facecolor=T.BG2, labelcolor=T.FG,
                   edgecolor=T.BORDER, loc="upper left")

        ax2.set_facecolor(T.BG)
        vol_colors = [T.ACCENT if i == 0 or closes[i] >= closes[i-1] else T.RED
                      for i in range(len(closes))]
        ax2.bar(dates, volume, color=vol_colors, alpha=0.6, width=1.2, zorder=2)
        ax2.set_ylabel("Volume", color=T.FG2, fontsize=9, labelpad=4, fontfamily=T.F)
        ax2.yaxis.set_major_formatter(
            mticker.FuncFormatter(lambda x, _: f"{x/1e6:.0f}M" if x>=1e6 else f"{x/1e3:.0f}K"))
        ax2.tick_params(colors=T.FG2, labelsize=8, length=0)
        ax2.tick_params(axis="x", labelrotation=25)
        for s in ax2.spines.values(): s.set_visible(False)
        ax2.grid(color=T.BORDER, linewidth=0.5, axis="y")

        canvas = FigureCanvasTkAgg(fig, master=self._chart_wrap)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=2, pady=2)
        plt.close(fig)

    def _add_watchlist(self):
        sym = self._symbol_var.get().strip().upper()
        if not sym:
            messagebox.showwarning("Input", "Enter a symbol first.")
            return
        add_to_watchlist(self.username, sym, sym)
        messagebox.showinfo("Watchlist ✅", f"{sym} added to your watchlist!")