"""
screens/login.py  v2.0
─────────────────────────
Premium login screen — Bloomberg terminal meets modern fintech.
Left: animated ticker branding panel
Right: clean minimal auth form
"""

import tkinter as tk
from tkinter import messagebox
from db.database import login_user, register_user


class LoginScreen(tk.Frame):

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
    FONT    = "Segoe UI"

    TICKERS = [
        ("AAPL",  "+2.4%", "#3BFFA0"),
        ("TSLA",  "-1.2%", "#F43F5E"),
        ("GOOGL", "+0.8%", "#3BFFA0"),
        ("MSFT",  "+3.1%", "#3BFFA0"),
        ("AMZN",  "-0.4%", "#F43F5E"),
        ("NVDA",  "+5.7%", "#3BFFA0"),
        ("TCS",   "+1.3%", "#3BFFA0"),
        ("RELIANCE","-0.9%","#F43F5E"),
    ]

    def __init__(self, parent, app, **kwargs):
        super().__init__(parent, bg=self.BG)
        self.app   = app
        self._mode = "login"
        self._ticker_idx = 0
        self._build()

    # ─────────────────────────────────────────────────────
    def _build(self):
        # ── LEFT PANEL ────────────────────────────────────
        left = tk.Frame(self, bg=self.BG2, width=520)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)

        # Top accent line
        tk.Frame(left, bg=self.ACCENT, height=3).pack(fill="x")

        # Logo area
        logo_area = tk.Frame(left, bg=self.BG2)
        logo_area.place(relx=0.5, rely=0.22, anchor="center")

        # Icon circle
        icon_frame = tk.Frame(logo_area, bg=self.ACCENT,
                              width=72, height=72)
        icon_frame.pack()
        icon_frame.pack_propagate(False)
        tk.Label(icon_frame, text="📈",
                 font=("Segoe UI Emoji", 32),
                 bg=self.ACCENT, fg=self.BG).place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(logo_area, text="SMART STOCK",
                 font=("Segoe UI Bold", 28),
                 bg=self.BG2, fg=self.FG).pack(pady=(16, 0))

        tk.Label(logo_area, text="MARKET ANALYZER",
                 font=("Segoe UI", 13),
                 bg=self.BG2, fg=self.ACCENT2).pack()

        tk.Label(logo_area,
                 text="Investment Assistant  ·  v2.0",
                 font=("Segoe UI", 9),
                 bg=self.BG2, fg=self.FG3).pack(pady=(6, 0))

        # Divider
        div = tk.Frame(left, bg=self.BORDER2, height=1)
        div.place(relx=0.1, rely=0.46, relwidth=0.8)

        # Live ticker strip
        ticker_frame = tk.Frame(left, bg=self.BG2)
        ticker_frame.place(relx=0.5, rely=0.58, anchor="center", relwidth=0.85)

        tk.Label(ticker_frame, text="MARKET PULSE",
                 font=("Segoe UI Bold", 8),
                 bg=self.BG2, fg=self.FG3).pack(anchor="w", pady=(0, 8))

        self._ticker_labels = []
        for sym, chg, color in self.TICKERS:
            row = tk.Frame(ticker_frame, bg=self.BG3,
                           highlightthickness=1,
                           highlightbackground=self.BORDER)
            row.pack(fill="x", pady=2)
            tk.Label(row, text=f"  {sym}",
                     font=("Segoe UI Semibold", 10),
                     bg=self.BG3, fg=self.FG,
                     width=12, anchor="w").pack(side="left", pady=6)
            tk.Label(row, text=chg + "  ",
                     font=("Segoe UI Bold", 10),
                     bg=self.BG3, fg=color,
                     anchor="e").pack(side="right", pady=6)

        # Bottom badge
        badge = tk.Frame(left, bg=self.BG2)
        badge.place(relx=0.5, rely=0.94, anchor="center")
        tk.Label(badge,
                 text="🔒  Secured  ·  Python 3.10  ·  SQLite3",
                 font=("Segoe UI", 8),
                 bg=self.BG2, fg=self.FG3).pack()

        # ── RIGHT PANEL ───────────────────────────────────
        right = tk.Frame(self, bg=self.BG)
        right.pack(side="right", fill="both", expand=True)

        # Top right accent dots
        dots = tk.Frame(right, bg=self.BG)
        dots.place(relx=0.92, rely=0.06, anchor="center")
        for color in [self.ACCENT, self.ACCENT2, self.ACCENT3]:
            tk.Frame(dots, bg=color, width=8, height=8).pack(side="left", padx=2)

        # Form container
        self._form_container = tk.Frame(right, bg=self.BG)
        self._form_container.place(relx=0.5, rely=0.5, anchor="center")
        self._render_form()

    # ─────────────────────────────────────────────────────
    def _render_form(self):
        for w in self._form_container.winfo_children():
            w.destroy()

        f = self._form_container
        f.config(width=380)

        # Mode indicator pills
        pill_row = tk.Frame(f, bg=self.BG3,
                            highlightthickness=1,
                            highlightbackground=self.BORDER2)
        pill_row.pack(fill="x", pady=(0, 28))

        for mode, label in [("login", "Sign In"), ("register", "Register")]:
            active = (mode == self._mode)
            btn = tk.Button(pill_row,
                            text=label,
                            font=("Segoe UI Semibold", 10),
                            bg=self.ACCENT if active else self.BG3,
                            fg=self.BG if active else self.FG2,
                            relief="flat", cursor="hand2",
                            padx=24, pady=8,
                            command=lambda m=mode: self._set_mode(m))
            btn.pack(side="left", fill="x", expand=True)

        # Title
        title = "Welcome back" if self._mode == "login" else "Create account"
        tk.Label(f, text=title,
                 font=("Segoe UI Bold", 22),
                 bg=self.BG, fg=self.FG).pack(anchor="w")

        sub = "Sign in to your trading dashboard" if self._mode == "login" \
              else "Start tracking your investments"
        tk.Label(f, text=sub,
                 font=("Segoe UI", 10),
                 bg=self.BG, fg=self.FG2).pack(anchor="w", pady=(2, 24))

        # Email (register only)
        if self._mode == "register":
            self._email_entry = self._field(f, "EMAIL ADDRESS", "your@email.com")

        # Username & password
        self._user_entry = self._field(f, "USERNAME", "Enter your username")
        self._pass_entry = self._field(f, "PASSWORD", "Enter your password", show="●")

        # Submit button
        btn_text = "SIGN IN  →" if self._mode == "login" else "CREATE ACCOUNT  →"
        submit = tk.Button(f, text=btn_text,
                           font=("Segoe UI Bold", 11),
                           bg=self.ACCENT, fg=self.BG,
                           relief="flat", cursor="hand2",
                           pady=12, bd=0,
                           command=self._submit)
        submit.pack(fill="x", pady=(8, 0))
        submit.bind("<Enter>", lambda e: submit.config(bg=self.ACCENT2))
        submit.bind("<Leave>", lambda e: submit.config(bg=self.ACCENT))

        # Bind enter key
        self.app.bind("<Return>", lambda e: self._submit())

        # Footer
        tk.Frame(f, bg=self.BORDER, height=1).pack(fill="x", pady=(20, 12))
        footer_text = "Demo: register first, then sign in" \
                      if self._mode == "login" else "Already have an account? Sign In above"
        tk.Label(f, text=footer_text,
                 font=("Segoe UI", 8),
                 bg=self.BG, fg=self.FG3).pack()

    # ─────────────────────────────────────────────────────
    def _field(self, parent, label, placeholder, show=None):
        """Create a labeled input field."""
        wrapper = tk.Frame(parent, bg=self.BG)
        wrapper.pack(fill="x", pady=(0, 14))

        tk.Label(wrapper, text=label,
                 font=("Segoe UI Bold", 8),
                 bg=self.BG, fg=self.FG3).pack(anchor="w", pady=(0, 5))

        entry_bg = tk.Frame(wrapper, bg=self.BORDER2,
                            highlightthickness=0)
        entry_bg.pack(fill="x")

        e = tk.Entry(entry_bg,
                     font=("Segoe UI", 11),
                     bg=self.BG3, fg=self.FG,
                     insertbackground=self.ACCENT,
                     relief="flat", bd=0,
                     show=show if show else "")
        e.pack(fill="x", padx=1, pady=1, ipady=10, ipadx=12)

        # Focus highlight
        def on_focus_in(ev):
            entry_bg.config(bg=self.ACCENT)
        def on_focus_out(ev):
            entry_bg.config(bg=self.BORDER2)

        e.bind("<FocusIn>",  on_focus_in)
        e.bind("<FocusOut>", on_focus_out)

        return e

    # ─────────────────────────────────────────────────────
    def _set_mode(self, mode):
        self._mode = mode
        self._render_form()

    def _submit(self):
        username = self._user_entry.get().strip()
        password = self._pass_entry.get().strip()

        if not username:
            messagebox.showerror("Error", "Please enter your username.")
            return
        if not password:
            messagebox.showerror("Error", "Please enter your password.")
            return

        if self._mode == "login":
            if login_user(username, password):
                self.app.show_dashboard(username)
            else:
                messagebox.showerror("Login Failed", "Invalid username or password.")
        else:
            email = self._email_entry.get().strip() if hasattr(self, "_email_entry") else ""
            ok, msg = register_user(username, password, email)
            if ok:
                messagebox.showinfo("Success ✅", msg + "\nYou can now sign in.")
                self._set_mode("login")
            else:
                messagebox.showerror("Failed", msg)