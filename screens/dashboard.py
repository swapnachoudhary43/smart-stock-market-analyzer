"""
screens/dashboard.py  v2.0
───────────────────────────
Premium dashboard — sleek sidebar with active indicator bar,
top header with live clock, smooth tab switching.
"""

import tkinter as tk
from tkinter import messagebox
import datetime


class DashboardScreen(tk.Frame):

    BG      = "#070B14"
    BG2     = "#0C1220"
    BG3     = "#111827"
    ACCENT  = "#3BFFA0"
    ACCENT2 = "#38BDF8"
    ACCENT3 = "#F59E0B"
    RED     = "#F43F5E"
    FG      = "#F1F5F9"
    FG2     = "#94A3B8"
    FG3     = "#475569"
    BORDER  = "#1E293B"
    BORDER2 = "#334155"

    NAV = [
        ("analyzer",  "⬡", "Analyzer",  "Live Analysis"),
        ("portfolio", "◈", "Portfolio", "My Holdings"),
        ("watchlist", "◉", "Watchlist", "Watch Stocks"),
        ("history",   "≡", "History",   "Search Logs"),
        ("about",     "◎", "About",     "Project Info"),
    ]

    def __init__(self, parent, app, username, **kwargs):
        super().__init__(parent, bg=self.BG)
        self.app      = app
        self.username = username
        self._active  = "analyzer"
        self._nav_items = {}
        self._build()

    # ─────────────────────────────────────────────────────
    def _build(self):
        # ── SIDEBAR ───────────────────────────────────────
        self._sidebar = tk.Frame(self, bg=self.BG2, width=220)
        self._sidebar.pack(side="left", fill="y")
        self._sidebar.pack_propagate(False)

        # Top accent bar
        tk.Frame(self._sidebar, bg=self.ACCENT, height=3).pack(fill="x")

        # Logo
        logo = tk.Frame(self._sidebar, bg=self.BG2)
        logo.pack(fill="x", pady=(20, 0), padx=20)

        logo_icon = tk.Frame(logo, bg=self.ACCENT, width=36, height=36)
        logo_icon.pack(side="left")
        logo_icon.pack_propagate(False)
        tk.Label(logo_icon, text="📈",
                 font=("Segoe UI Emoji", 16),
                 bg=self.ACCENT, fg=self.BG).place(relx=0.5, rely=0.5, anchor="center")

        logo_txt = tk.Frame(logo, bg=self.BG2)
        logo_txt.pack(side="left", padx=(10, 0))
        tk.Label(logo_txt, text="SMART STOCK",
                 font=("Segoe UI Bold", 11),
                 bg=self.BG2, fg=self.FG).pack(anchor="w")
        tk.Label(logo_txt, text="ANALYZER",
                 font=("Segoe UI", 8),
                 bg=self.BG2, fg=self.ACCENT2).pack(anchor="w")

        # User badge
        tk.Frame(self._sidebar, bg=self.BORDER, height=1).pack(
            fill="x", padx=20, pady=(18, 0))

        user_card = tk.Frame(self._sidebar, bg=self.BG3,
                             highlightthickness=1,
                             highlightbackground=self.BORDER)
        user_card.pack(fill="x", padx=14, pady=12)

        avatar = tk.Frame(user_card, bg=self.ACCENT2, width=32, height=32)
        avatar.pack(side="left", padx=(10, 8), pady=10)
        avatar.pack_propagate(False)
        initial = self.username[0].upper()
        tk.Label(avatar, text=initial,
                 font=("Segoe UI Bold", 14),
                 bg=self.ACCENT2, fg=self.BG).place(relx=0.5, rely=0.5, anchor="center")

        info = tk.Frame(user_card, bg=self.BG3)
        info.pack(side="left", pady=10)
        tk.Label(info, text=self.username,
                 font=("Segoe UI Semibold", 10),
                 bg=self.BG3, fg=self.FG).pack(anchor="w")
        tk.Label(info, text="● Active",
                 font=("Segoe UI", 8),
                 bg=self.BG3, fg=self.ACCENT).pack(anchor="w")

        # Nav section label
        tk.Label(self._sidebar, text="NAVIGATION",
                 font=("Segoe UI Bold", 7),
                 bg=self.BG2, fg=self.FG3).pack(anchor="w", padx=20, pady=(8, 6))

        # Nav buttons
        for key, icon, label, sub in self.NAV:
            self._make_nav_btn(key, icon, label, sub)

        # Spacer
        tk.Frame(self._sidebar, bg=self.BG2).pack(fill="y", expand=True)

        # Logout
        tk.Frame(self._sidebar, bg=self.BORDER, height=1).pack(fill="x", padx=16, pady=8)
        logout = tk.Frame(self._sidebar, bg=self.BG2, cursor="hand2")
        logout.pack(fill="x", padx=14, pady=(0, 16))
        logout.bind("<Button-1>", lambda e: self._logout())
        tk.Label(logout, text="⏻  Logout",
                 font=("Segoe UI Semibold", 10),
                 bg=self.BG2, fg=self.RED,
                 cursor="hand2").pack(anchor="w", padx=10, pady=8)
        logout.bind("<Enter>", lambda e: logout.config(bg="#1a0a0e"))
        logout.bind("<Leave>", lambda e: logout.config(bg=self.BG2))

        # ── MAIN AREA ─────────────────────────────────────
        main = tk.Frame(self, bg=self.BG)
        main.pack(side="right", fill="both", expand=True)

        # Top header bar
        header = tk.Frame(main, bg=self.BG2, height=52)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Frame(header, bg=self.BORDER, height=1).pack(side="bottom", fill="x")

        self._page_title = tk.Label(header, text="⬡  Analyzer",
                                     font=("Segoe UI Bold", 13),
                                     bg=self.BG2, fg=self.FG)
        self._page_title.pack(side="left", padx=24, pady=14)

        # Clock
        self._clock_var = tk.StringVar()
        tk.Label(header, textvariable=self._clock_var,
                 font=("Segoe UI", 9),
                 bg=self.BG2, fg=self.FG3).pack(side="right", padx=24)
        self._tick_clock()

        # Status dot
        tk.Label(header, text="● LIVE",
                 font=("Segoe UI Bold", 8),
                 bg=self.BG2, fg=self.ACCENT).pack(side="right", padx=(0, 8))

        # Content pane
        self._content = tk.Frame(main, bg=self.BG)
        self._content.pack(fill="both", expand=True)

        self._switch_tab("analyzer")

    # ─────────────────────────────────────────────────────
    def _make_nav_btn(self, key, icon, label, sub):
        frame = tk.Frame(self._sidebar, bg=self.BG2, cursor="hand2")
        frame.pack(fill="x", padx=10, pady=2)

        # Active indicator bar
        indicator = tk.Frame(frame, bg=self.BG2, width=4)
        indicator.pack(side="left", fill="y")

        content = tk.Frame(frame, bg=self.BG2)
        content.pack(side="left", fill="both", expand=True, padx=(6, 0))

        icon_lbl = tk.Label(content, text=icon,
                            font=("Segoe UI", 14),
                            bg=self.BG2, fg=self.FG3)
        icon_lbl.pack(side="left", padx=(8, 6), pady=10)

        txt_frame = tk.Frame(content, bg=self.BG2)
        txt_frame.pack(side="left", pady=8)

        main_lbl = tk.Label(txt_frame, text=label,
                            font=("Segoe UI Semibold", 10),
                            bg=self.BG2, fg=self.FG2)
        main_lbl.pack(anchor="w")

        sub_lbl = tk.Label(txt_frame, text=sub,
                           font=("Segoe UI", 7),
                           bg=self.BG2, fg=self.FG3)
        sub_lbl.pack(anchor="w")

        self._nav_items[key] = {
            "frame": frame, "indicator": indicator,
            "icon": icon_lbl, "main": main_lbl,
            "sub": sub_lbl, "content": content,
            "txt": txt_frame
        }

        # Click & hover
        for widget in [frame, content, txt_frame, icon_lbl, main_lbl, sub_lbl]:
            widget.bind("<Button-1>", lambda e, k=key: self._switch_tab(k))
            widget.bind("<Enter>",    lambda e, k=key: self._hover(k, True))
            widget.bind("<Leave>",    lambda e, k=key: self._hover(k, False))

    # ─────────────────────────────────────────────────────
    def _hover(self, key, entering):
        if key == self._active:
            return
        items = self._nav_items[key]
        color = self.BG3 if entering else self.BG2
        for w in [items["frame"], items["content"], items["txt"]]:
            w.config(bg=color)
        for w in [items["icon"], items["main"], items["sub"]]:
            w.config(bg=color)

    def _switch_tab(self, key):
        self._active = key

        # Update all nav items
        for k, items in self._nav_items.items():
            active = (k == key)
            bg = self.BG3 if active else self.BG2
            items["indicator"].config(bg=self.ACCENT if active else self.BG2)
            items["frame"].config(bg=bg)
            items["content"].config(bg=bg)
            items["txt"].config(bg=bg)
            items["icon"].config(bg=bg, fg=self.ACCENT if active else self.FG3)
            items["main"].config(bg=bg, fg=self.FG if active else self.FG2,
                                  font=("Segoe UI Bold" if active else "Segoe UI Semibold", 10))
            items["sub"].config(bg=bg)

        # Update page title
        labels = {k: f"{icon}  {label}" for k, icon, label, _ in self.NAV}
        self._page_title.config(text=labels.get(key, key))

        # Clear & load content
        for w in self._content.winfo_children():
            w.destroy()

        from screens.analyzer  import AnalyzerTab
        from screens.portfolio import PortfolioTab
        from screens.watchlist import WatchlistTab
        from screens.history   import HistoryTab
        from screens.about     import AboutTab

        tab_map = {
            "analyzer":  AnalyzerTab,
            "portfolio": PortfolioTab,
            "watchlist": WatchlistTab,
            "history":   HistoryTab,
            "about":     AboutTab,
        }
        TabClass = tab_map.get(key, AnalyzerTab)
        tab = TabClass(self._content, username=self.username, app=self.app)
        tab.pack(fill="both", expand=True)

    # ─────────────────────────────────────────────────────
    def _tick_clock(self):
        now = datetime.datetime.now().strftime("%a %d %b  %H:%M:%S")
        self._clock_var.set(now)
        self.after(1000, self._tick_clock)

    def _logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.app.show_login()