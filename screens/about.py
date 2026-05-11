"""screens/about.py  """

import tkinter as tk


class AboutTab(tk.Frame):

    BG      = "#070B14"
    BG2     = "#0C1220"
    BG3     = "#202A41"
    ACCENT  = "#3BFFA0"
    ACCENT2 = "#38BDF8"
    ACCENT3 = "#F59E0B"
    RED     = "#F43F5E"
    FG      = "#F1F5F9"
    FG2     = "#B1C4DF"
    FG3     = "#C3CAD3"
    BORDER  = "#1E293B"

    def __init__(self, parent, username, app, **kwargs):
        super().__init__(parent, bg=self.BG)
        self._build()

    def _build(self):
        center = tk.Frame(self, bg=self.BG)
        center.place(relx=0.5, rely=0.5, anchor="center")

        # Icon
        icon_bg = tk.Frame(center, bg=self.ACCENT, width=80, height=80)
        icon_bg.pack()
        icon_bg.pack_propagate(False)
        tk.Label(icon_bg, text="📈",
                 font=("Segoe UI Emoji", 36),
                 bg=self.ACCENT, fg=self.BG).place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(center, text="SMART STOCK MARKET ANALYZER",
                 font=("Segoe UI Bold", 22),
                 bg=self.BG, fg=self.FG).pack(pady=(16, 2))

        tk.Label(center, text="& INVESTMENT ASSISTANT ",
                 font=("Segoe UI", 12),
                 bg=self.BG, fg=self.ACCENT2).pack(pady=(0, 24))

        # Accent line
        tk.Frame(center, bg=self.ACCENT, height=2, width=400).pack(pady=(0, 24))

        # Feature grid
        features = [
            ("📡", "Live Market Data",    "Real-time OHLCV via yfinance",     self.ACCENT),
            ("🤖", "ML Prediction",       "Linear Regression price model",     self.ACCENT3),
            ("📊", "Interactive Charts",  "Price + Volume + SMA overlays",     self.ACCENT2),
            ("🟢", "Buy/Sell Signals",    "SMA crossover signal engine",       self.ACCENT),
            ("💼", "Portfolio Tracker",   "Holdings, P&L & allocation chart",  self.ACCENT2),
            ("🗄", "SQLite3 Database",    "Persistent local data storage",     self.ACCENT3),
        ]
        grid = tk.Frame(center, bg=self.BG)
        grid.pack(pady=(0, 20))

        for i, (icon, title, desc, color) in enumerate(features):
            col = i % 3
            row = i // 3
            card = tk.Frame(grid, bg=self.BG2,
                            highlightthickness=1,
                            highlightbackground=self.BORDER,
                            width=230, height=90)
            card.grid(row=row, column=col, padx=8, pady=8)
            card.pack_propagate(False)
            tk.Frame(card, bg=color, height=2).pack(fill="x")
            tk.Label(card, text=f"{icon}  {title}",
                     font=("Segoe UI Bold", 10),
                     bg=self.BG2, fg=color).pack(pady=(10, 2))
            tk.Label(card, text=desc,
                     font=("Segoe UI", 10),
                     bg=self.BG2, fg=self.FG3,
                     wraplength=200).pack()

        # Tech stack
        stack_frame = tk.Frame(center, bg=self.BG3,
                               highlightthickness=1,
                               highlightbackground=self.BORDER)
        stack_frame.pack(fill="x", pady=(4, 0))
        tk.Label(stack_frame,
                 text="Python 3.10   ·   Tkinter   ·   SQLite3   ·   yfinance   ·   scikit-learn   ·   matplotlib   ·   pandas",
                 font=("Segoe UI", 10),
                 bg=self.BG3, fg=self.FG3).pack(pady=10)