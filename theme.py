# theme.py — App-wide design tokens (High Contrast Dark Theme)

F       = "Segoe UI"        # Base font family

# Backgrounds
BG      = "#0F1923"         # Main background
BG2     = "#131F2E"         # Card / panel background
BG3     = "#1A2A3A"         # Input / combobox background

# Borders
BORDER  = "#2A3F58"         # slightly brighter for visibility
BORDER2 = "#3A5070"

# Accent colours
ACCENT  = "#3BFFA0"         # Green  — primary accent / BUY
ACCENT2 = "#38BDF8"         # Blue   — secondary accent
ACCENT3 = "#F59E0B"         # Amber  — ML / HOLD signal
RED     = "#F43F5E"         # Red    — SELL signal / down day

# Text  ← main fix: much brighter values
WHITE   = "#FFFFFF"
FG      = "#E8F4FF"         # Primary text    — near-white, easy to read
FG2     = "#A8C4D8"         # Secondary text  — clearly readable on dark bg
FG3     = "#6A90AA"         # Labels/hints    — visible but not distracting

# Reusable font tuples
L1      = (F, 9, "bold")    # Small caps label