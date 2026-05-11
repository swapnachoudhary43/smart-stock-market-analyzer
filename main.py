"""
============================================================
  SMART STOCK MARKET ANALYZER & INVESTMENT ASSISTANT
  Premium Trading Terminal UI — Redesigned v2.0
  Python 3.10 | Tkinter | SQLite3 | ML | yfinance
============================================================
"""

import tkinter as tk
from screens.login     import LoginScreen
from screens.dashboard import DashboardScreen
from db.database       import init_db


class SmartStockApp(tk.Tk):

    # ── Design Tokens ─────────────────────────────────────
    BG       = "#070B14"      # deep navy black
    BG2      = "#0C1220"      # card background
    BG3      = "#111827"      # elevated surface
    ACCENT   = "#3BFFA0"      # electric mint green
    ACCENT2  = "#38BDF8"      # sky blue
    ACCENT3  = "#F59E0B"      # amber gold
    RED      = "#F43F5E"      # rose red
    FG       = "#F1F5F9"      # near white
    FG2      = "#94A3B8"      # slate muted
    FG3      = "#475569"      # dimmer muted
    BORDER   = "#1E293B"      # subtle border
    BORDER2  = "#334155"      # visible border
    FONT     = "Segoe UI"
    FONT_M   = "Segoe UI Semibold"
    FONT_B   = "Segoe UI Bold"

    def __init__(self):
        super().__init__()
        self.title("Smart Stock Market Analyzer")
        self.geometry("1280x800")
        self.minsize(1100, 700)
        self.configure(bg=self.BG)

        # Center on screen
        self.update_idletasks()
        x = (self.winfo_screenwidth()  - 1280) // 2
        y = (self.winfo_screenheight() - 800)  // 2
        self.geometry(f"1280x800+{x}+{y}")

        self.current_user  = None
        self.current_frame = None

        init_db()
        self.show_login()

    def show_login(self):
        self._switch(LoginScreen)

    def show_dashboard(self, username):
        self.current_user = username
        self._switch(DashboardScreen, username=username)

    def _switch(self, ScreenClass, **kwargs):
        if self.current_frame:
            self.current_frame.destroy()
        self.current_frame = ScreenClass(self, app=self, **kwargs)
        self.current_frame.pack(fill="both", expand=True)


if __name__ == "__main__":
    app = SmartStockApp()
    app.mainloop()