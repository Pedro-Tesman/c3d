import tkinter as tk
from tkinter import ttk

BG_ROOT   = "#111213"
BG_PANEL  = "#16171a" # fundo de TUDO.
BG_CARD   = "#1c1d20" # cor dos botoes
BG_INPUT  = "#222426" # cor das entradas (treeview + propriedades)
BG_CANVAS = "#ffffff" # cor do canvas

FG_BASE   = "#9ea3ac" # cor dos textos
FG_DIM    = "#4a4f58" # "titulo" das entradas (treeview + propriedades)
FG_ACCENT = "#5c7cba"
FG_SEL    = "#cdd2da" # cor dos textos (treeview + propriedades)
FG_DANGER = "#8f4a50"

BORDER    = "#252729" # cor das bordas dos botões 
SEP       = "#1f2124"

FONT_MONO   = ("JetBrains Mono", 9)
FONT_MONO_B = ("JetBrains Mono", 9,  "bold")
FONT_MONO_S = ("JetBrains Mono", 8)
FONT_HEAD   = ("JetBrains Mono", 10, "bold")

W_LEFT  = 240
W_RIGHT = 240


def apply_theme(root: tk.Misc) -> None:
    style = ttk.Style(root)
    style.theme_use("clam")

    root.configure(bg=BG_ROOT)


    #global
    style.configure(".",
        background=BG_PANEL, foreground=FG_BASE,
        font=FONT_MONO, relief="flat", borderwidth=0,
        troughcolor=BG_ROOT, selectbackground=FG_ACCENT,
        selectforeground=FG_SEL)

    style.configure("Panel.TFrame",
        background=BG_PANEL, relief="flat", borderwidth=0,
        lightcolor=BG_PANEL, darkcolor=BG_PANEL,
    )

    style.configure("TFrame",
        background=BG_PANEL, relief="flat", borderwidth=0)
    style.configure("Card.TFrame",
        background=BG_CARD, relief="flat", borderwidth=0)

    style.configure("TLabel",
        background=BG_PANEL, foreground=FG_BASE, font=FONT_MONO)
    style.configure("Dim.TLabel",
        background=BG_PANEL, foreground=FG_DIM, font=FONT_MONO_S)
    style.configure("Head.TLabel",
        background=BG_PANEL, foreground=FG_ACCENT, font=FONT_HEAD)
    style.configure("Card.TLabel",
        background=BG_CARD, foreground=FG_BASE, font=FONT_MONO)

    style.configure("Panel.TLabelframe",
        background=BG_PANEL, 
        bordercolor=BORDER,      # Cor da borda
        lightcolor=BORDER,       # Tira o efeito 3D claro
        darkcolor=BORDER,        # Tira o efeito 3D escuro
        relief="solid",          # Borda sólida
        borderwidth=1            # Espessura de 1px
    )
    style.configure("Panel.TLabelframe.Label",
        background=BG_PANEL, 
        foreground=FG_ACCENT,    # A cor rosada/vermelha da sua imagem (ou troque por FG_ACCENT)
        font=FONT_HEAD
    )

    style.configure("TLabelframe",
        background=BG_PANEL, bordercolor=BORDER,
        lightcolor=BG_PANEL, darkcolor=BG_PANEL,
        relief="solid", borderwidth=1)
    style.configure("TLabelframe.Label",
        background=BG_PANEL, foreground=FG_DIM, font=FONT_MONO_S)

    style.configure("TButton",
        background=BG_CARD, foreground=FG_BASE,
        bordercolor=BORDER, lightcolor=BORDER, darkcolor=BORDER,
        relief="solid", borderwidth=1,
        focusthickness=0, padding=(6, 3), font=FONT_MONO)
    style.map("TButton",
        background=[("pressed", BG_INPUT), ("active", "#212326")],
        foreground=[("pressed", FG_SEL),   ("active",  FG_SEL)])

    style.configure("Accent.TButton",
        background=FG_ACCENT, foreground="#0d0e10",
        bordercolor=FG_ACCENT, font=FONT_MONO_B)
    style.map("Accent.TButton",
        background=[("pressed", "#4a6aa0"), ("active", "#6a8ccc")],
        foreground=[("pressed", "#0d0e10"), ("active", "#0d0e10")])

    style.configure("Danger.TButton",
        background=BG_CARD, foreground=FG_DANGER,
        bordercolor=BORDER, font=FONT_MONO)
    style.map("Danger.TButton",
        background=[("pressed", "#301418"), ("active", BG_INPUT)],
        foreground=[("pressed", "#c26068"), ("active", "#b05060")])

    style.configure("TEntry",
        fieldbackground=BG_INPUT, foreground=FG_SEL,
        bordercolor=BORDER, lightcolor=BORDER, darkcolor=BORDER,
        insertcolor=FG_ACCENT, relief="solid", borderwidth=1,
        font=FONT_MONO)
    style.map("TEntry",
        bordercolor=[("focus", FG_ACCENT)])

    style.configure("TCombobox",
        fieldbackground=BG_INPUT, foreground=FG_SEL,
        selectbackground=FG_ACCENT, font=FONT_MONO,
        bordercolor=BORDER, lightcolor=BORDER, darkcolor=BORDER,
        arrowcolor=FG_DIM)
    style.map("TCombobox",
        fieldbackground=[("readonly", BG_INPUT)],
        bordercolor=[("focus", FG_ACCENT)],
        foreground=[("readonly", FG_SEL)])

    for cls in ("TRadiobutton", "TCheckbutton"):
        style.configure(cls, background=BG_PANEL, foreground=FG_BASE, font=FONT_MONO)
        style.map(cls,
            background=[("active", BG_PANEL)],
            indicatorcolor=[("selected", FG_ACCENT), ("!selected", BG_INPUT)])

    """
    - fieldbackground: parte atrás de cada texto
    - foreground: cor do texto
    - background: cor do fundo de cada texto
    """
    style.configure("Treeview",
        background="#020202", fieldbackground="#020202",
        foreground=FG_BASE, borderwidth=0, rowheight=24,
        font=FONT_MONO)
    style.map("Treeview",
        background=[("selected", FG_BASE)],
        foreground=[("selected", "#020202")])

    style.configure("Vertical.TScrollbar",
        background=BG_CARD, bordercolor=BG_ROOT,
        arrowcolor=FG_DIM, troughcolor=BG_ROOT, width=6)
    style.configure("Horizontal.TScrollbar",
        background=BG_CARD, bordercolor=BG_ROOT,
        arrowcolor=FG_DIM, troughcolor=BG_ROOT, width=6)

    style.configure("TSeparator", background=SEP)
