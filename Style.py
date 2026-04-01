import tkinter as tk
from tkinter import ttk

# ── Palette ──────────────────────────────────────────────────────────────────
BG_ROOT   = "#1a1b1e"   # window background
BG_PANEL  = "#1f2023"   # panel background
BG_CARD   = "#25272b"   # card / inner frame
BG_INPUT  = "#2c2e33"   # entry / listbox background
BG_CANVAS = "#16171a"   # 3-D viewport background

FG_BASE   = "#c9cdd6"   # default text
FG_DIM    = "#6b7280"   # muted / labels
FG_ACCENT = "#7c9bf7"   # primary accent (slate-blue)
FG_SEL    = "#ffffff"   # selected text
FG_DANGER = "#e06c75"   # delete / danger

BORDER    = "#2e3036"   # 1-px border colour
SEP       = "#33363d"   # separator

FONT_MONO   = ("JetBrains Mono", 9)
FONT_MONO_B = ("JetBrains Mono", 9,  "bold")
FONT_MONO_S = ("JetBrains Mono", 8)
FONT_HEAD   = ("JetBrains Mono", 10, "bold")

W_LEFT  = 240
W_RIGHT = 320


def apply_theme(root: tk.Misc) -> None:
    """Apply the flat monochromatic theme to a Tk widget tree."""
    style = ttk.Style(root)
    style.theme_use("clam")

    root.configure(bg=BG_ROOT)

    # ── global defaults ──
    style.configure(".",
        background=BG_PANEL, foreground=FG_BASE,
        font=FONT_MONO, relief="flat", borderwidth=0,
        troughcolor=BG_ROOT, selectbackground=FG_ACCENT,
        selectforeground=FG_SEL)

    # ── TFrame ──
    style.configure("TFrame",
        background=BG_PANEL)
    style.configure("Card.TFrame",
        background=BG_CARD, relief="flat")

    # ── TLabel ──
    style.configure("TLabel",
        background=BG_PANEL, foreground=FG_BASE, font=FONT_MONO)
    style.configure("Dim.TLabel",
        background=BG_PANEL, foreground=FG_DIM, font=FONT_MONO_S)
    style.configure("Head.TLabel",
        background=BG_PANEL, foreground=FG_ACCENT, font=FONT_HEAD)
    style.configure("Card.TLabel",
        background=BG_CARD, foreground=FG_BASE, font=FONT_MONO)

    # ── TLabelframe ──
    style.configure("TLabelframe",
        background=BG_PANEL, bordercolor=BORDER,
        lightcolor=BORDER, darkcolor=BORDER,
        relief="solid", borderwidth=1)
    style.configure("TLabelframe.Label",
        background=BG_PANEL, foreground=FG_ACCENT, font=FONT_MONO_B)

    # ── TButton ──
    style.configure("TButton",
        background=BG_CARD, foreground=FG_BASE,
        bordercolor=BORDER, lightcolor=BORDER, darkcolor=BORDER,
        relief="solid", borderwidth=1,
        focusthickness=0, padding=(6, 3), font=FONT_MONO)
    style.map("TButton",
        background=[("pressed", BG_INPUT), ("active", "#2e3138")],
        foreground=[("pressed", FG_SEL),   ("active",  FG_SEL)])

    style.configure("Accent.TButton",
        background=FG_ACCENT, foreground="#0d0d0d",
        bordercolor=FG_ACCENT, font=FONT_MONO_B)
    style.map("Accent.TButton",
        background=[("pressed", "#5a7de8"), ("active", "#91abf9")],
        foreground=[("pressed", "#0d0d0d"), ("active", "#0d0d0d")])

    style.configure("Danger.TButton",
        background=BG_CARD, foreground=FG_DANGER,
        bordercolor=FG_DANGER, font=FONT_MONO)
    style.map("Danger.TButton",
        background=[("pressed", FG_DANGER), ("active", BG_INPUT)],
        foreground=[("pressed", FG_SEL),    ("active", FG_DANGER)])

    # ── TEntry ──
    style.configure("TEntry",
        fieldbackground=BG_INPUT, foreground=FG_SEL,
        bordercolor=BORDER, lightcolor=BORDER, darkcolor=BORDER,
        insertcolor=FG_ACCENT, relief="solid", borderwidth=1,
        font=FONT_MONO)
    style.map("TEntry",
        bordercolor=[("focus", FG_ACCENT)])

    # ── TCombobox ──
    style.configure("TCombobox",
        fieldbackground=BG_INPUT, foreground=FG_SEL,
        selectbackground=FG_ACCENT, font=FONT_MONO)
    style.map("TCombobox",
        fieldbackground=[("readonly", BG_INPUT)],
        bordercolor=[("focus", FG_ACCENT)])

    # ── TRadiobutton / TCheckbutton ──
    for cls in ("TRadiobutton", "TCheckbutton"):
        style.configure(cls, background=BG_PANEL, foreground=FG_BASE, font=FONT_MONO)
        style.map(cls,
            background=[("active", BG_PANEL)],
            indicatorcolor=[("selected", FG_ACCENT), ("!selected", BG_INPUT)])

    # ── Treeview ──
    style.configure("Treeview",
        background=BG_INPUT, fieldbackground=BG_INPUT,
        foreground=FG_BASE, borderwidth=0, rowheight=22,
        font=FONT_MONO)
    style.map("Treeview",
        background=[("selected", FG_ACCENT)],
        foreground=[("selected", FG_SEL)])
    style.configure("Treeview.Heading",
        background=BG_CARD, foreground=FG_DIM,
        font=FONT_MONO_S, relief="flat")

    # ── Scrollbar ──
    style.configure("Vertical.TScrollbar",
        background=BG_CARD, bordercolor=BG_ROOT,
        arrowcolor=FG_DIM, troughcolor=BG_ROOT, width=8)
    style.configure("Horizontal.TScrollbar",
        background=BG_CARD, bordercolor=BG_ROOT,
        arrowcolor=FG_DIM, troughcolor=BG_ROOT, width=8)

    # ── TSeparator ──
    style.configure("TSeparator", background=SEP)
