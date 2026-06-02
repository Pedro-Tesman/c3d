import tkinter as tk
from tkinter import ttk, colorchooser, filedialog, messagebox
from Geometrics import *
from Style import *
from DescritorOBJ import DescritorOBJ

class CreationWindow(tk.Toplevel):
    """ Classe que representa a janela criada ao modelar um novo objeto"""
    def __init__(self, root, e, add_cb):
        super().__init__(root)
        self.title("Novo objeto")
        self.geometry("320x700")

        self.e = e
        self.add_cb = add_cb

        main_frame = ttk.Frame(self, padding='15')
        main_frame.pack(fill=tk.BOTH, expand=False)
    
        # NOME
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 10))

        self.lbl_nome = ttk.Label(header_frame, text="Nome:")
        self.lbl_nome.pack(side=tk.LEFT, padx=5)

        self.var_nome = tk.StringVar(value=self._name_obj())
        self.entry_nome = ttk.Entry(header_frame, textvariable=self.var_nome, width=30)
        self.entry_nome.pack(side=tk.LEFT, padx=5)

        # CORES
        cores_frame = ttk.Frame(main_frame)
        cores_frame.pack(fill=tk.X, pady=(0, 10))

        self.lbl_contorno = ttk.Label(cores_frame, text="Contorno:")
        self.lbl_contorno.pack(side=tk.LEFT, padx=5)
        self.var_con = tk.StringVar(value="black")
        self.btn_con = tk.Button(cores_frame, bg=self.var_con.get(), width=1, command=self._escolher_contorno)
        self.btn_con.pack(side=tk.LEFT, padx=5)

        self.lbl_enchimento = ttk.Label(cores_frame, text="Preenchimento:")
        self.lbl_enchimento.pack(side=tk.LEFT, padx=(20, 0))
        self.var_enc = tk.StringVar(value="black")
        self.btn_enc = tk.Button(cores_frame, bg=self.var_enc.get(), width=1, command=self._escolher_preenchimento)
        self.btn_enc.pack(side=tk.LEFT, padx=5)

        # OPÇÃO DE TRANSPARÊNCIA
        transp_frame = ttk.Frame(main_frame)
        transp_frame.pack(fill=tk.X, pady=(0, 6))

        ttk.Label(transp_frame, text="Modo preenchimento:").pack(side=tk.LEFT, padx=5)

        self.var_transp = tk.StringVar(value="cor")
        ttk.Radiobutton(
            transp_frame, text="Cor", variable=self.var_transp, value="cor",
            command=self._on_transp_change
        ).pack(side=tk.LEFT, padx=4)
        ttk.Radiobutton(
            transp_frame, text="Transparente", variable=self.var_transp, value="transp",
            command=self._on_transp_change
        ).pack(side=tk.LEFT, padx=4)

        # FORMATO DO OBJETO
        tipo_frame = ttk.LabelFrame(main_frame, text="Tipo")
        tipo_frame.pack(fill=tk.X, pady=(0, 6))

        self.var_tipo = tk.StringVar(value="Polígono")

        self.rbtn_linha   = ttk.Radiobutton(tipo_frame, text="Linha",    variable=self.var_tipo, value="Linha")
        self.rbtn_polig   = ttk.Radiobutton(tipo_frame, text="Polígono", variable=self.var_tipo, value="Polígono")
        self.rbtn_bezier  = ttk.Radiobutton(tipo_frame, text="Bezier",   variable=self.var_tipo, value="Bezier")
        self.rbtn_bspline = ttk.Radiobutton(tipo_frame, text="BSpline",  variable=self.var_tipo, value="BSpline")

        self.rbtn_linha.grid(  row=0, column=0, sticky=tk.W, padx=10, pady=2)
        self.rbtn_polig.grid(  row=0, column=1, sticky=tk.W, padx=10, pady=2)
        self.rbtn_bezier.grid( row=1, column=0, sticky=tk.W, padx=10, pady=2)
        self.rbtn_bspline.grid(row=1, column=1, sticky=tk.W, padx=10, pady=2)

        tipo_frame.columnconfigure(0, weight=1)
        tipo_frame.columnconfigure(1, weight=1)

        # PROPRIEDADES
        self.vars = {
            "pos.x": tk.DoubleVar(), "pos.y": tk.DoubleVar(), "pos.z": tk.DoubleVar(),
            "rot.x": tk.DoubleVar(), "rot.y": tk.DoubleVar(), "rot.z": tk.DoubleVar(),
            "esc.x": tk.DoubleVar(value=1.0), "esc.y": tk.DoubleVar(value=1.0), "esc.z": tk.DoubleVar(value=1.0)
        }

        self._create_vector_input("Posição", vx='pos.x', vy='pos.y', vz='pos.z')
        self._create_vector_input("Rotação", vx='rot.x', vy='rot.y', vz='rot.z')
        self._create_vector_input("Escala",  vx='esc.x', vy='esc.y', vz='esc.z')

        # PONTOS
        self.pontos_frame = ttk.LabelFrame(self, text="Pontos:")
        self.pontos_frame.pack(fill=tk.BOTH, padx=15, pady=2)
        
        self.btn_add = ttk.Button(self.pontos_frame, text="+ Adicionar Ponto", command=self._add_ponto)
        self.btn_add.pack(side=tk.BOTTOM, fill=tk.X, padx=5, pady=5)

        self.canvas = tk.Canvas(self.pontos_frame, highlightthickness=0, width=100, height=100, bg=BG_PANEL)
        self.scroll = ttk.Scrollbar(self.pontos_frame, orient="vertical", command=self.canvas.yview)

        self.pontos_innerFrame = ttk.Frame(self.canvas)

        self.pontos_innerFrame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.create_window((0, 0), window=self.pontos_innerFrame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scroll.set)
        self.canvas.configure(scrollregion=self.canvas.bbox('all'))

        self.bind("<MouseWheel>", self._on_mouse_wheel)
        self.bind("<Button-4>", self._on_mouse_wheel)
        self.bind("<Button-5>", self._on_mouse_wheel)

        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self.pontos = []
        self._add_ponto()

        # ENTRADA POR TEXTO
        self.texto_frame = ttk.LabelFrame(self, text="Entrada por texto:")
        self.texto_frame.pack(fill=tk.X, padx=15, pady=2)

        ttk.Label(self.texto_frame, text="Formato: (x1,y1),(x2,y2),... ou (x,y,z),...", font=("Arial", 8)).pack(anchor=tk.W, padx=5, pady=(2,0))

        self.var_texto_pontos = tk.StringVar()
        self.entry_texto = ttk.Entry(self.texto_frame, textvariable=self.var_texto_pontos, width=40)
        self.entry_texto.pack(fill=tk.X, padx=5, pady=2)

        self.btn_parse = ttk.Button(self.texto_frame, text="Aplicar texto", command=self._parse_texto_pontos)
        self.btn_parse.pack(fill=tk.X, padx=5, pady=(0,5))
    
        # CANCELA / CONFIRMA
        self.btn_frame = ttk.Frame(self, height=10) 
        self.btn_frame.pack(fill=tk.BOTH, padx=15, pady=2)

        self.btn_cancel = ttk.Button(self.btn_frame, text=f"Cancelar", command=self.destroy, state=tk.NORMAL, width=15)
        self.btn_cancel.pack(side=tk.LEFT, fill=tk.X, padx=5, pady=5)

        self.btn_apply = ttk.Button(self.btn_frame, text=f"Criar objeto", command=self._create_obj, state=tk.NORMAL, width=15)
        self.btn_apply.pack(side=tk.RIGHT, fill=tk.X, padx=5, pady=5)
        
    def _on_mouse_wheel(self, event):
        try:
            if event.num == 5 or event.delta < 0:
                self.canvas.yview_scroll(1, "units")
            elif event.num == 4 or event.delta > 0:
                self.canvas.yview_scroll(-1, "units")
        except tk.TclError:
            pass

    def _escolher_contorno(self):
        cor = colorchooser.askcolor(title="Escolha o contorno")[1]
        if cor:
            self.var_con.set(cor)
            self.btn_con.config(bg=cor)

    def _escolher_preenchimento(self):
        cor = colorchooser.askcolor(title="Escolha o preenchimento")[1]
        if cor:
            self.var_enc.set(cor)
            self.btn_enc.config(bg=cor)

    def _on_transp_change(self):
        if self.var_transp.get() == "transp":
            self.btn_enc.config(state=tk.DISABLED)
        else:
            self.btn_enc.config(state=tk.NORMAL)

    def _create_vector_input(self, label_text, vx, vy, vz):
        frame = ttk.LabelFrame(self, text=label_text)
        frame.pack(fill=tk.X, padx=15, pady=2)

        ttk.Label(frame, text="X:").grid(row=0, column=2, padx=(25,0))
        ttk.Entry(frame, textvariable=self.vars[vx], width=5).grid(row=0, column=3, padx=2, pady=2)

        ttk.Label(frame, text="Y:").grid(row=0, column=4, padx=(25,0))
        ttk.Entry(frame, textvariable=self.vars[vy], width=5).grid(row=0, column=5, padx=2, pady=2)

        ttk.Label(frame, text="Z:").grid(row=0, column=6, padx=(25,0))
        ttk.Entry(frame, textvariable=self.vars[vz], width=5).grid(row=0, column=7, padx=2, pady=2)

    def _add_ponto(self):
        p_vars = [tk.DoubleVar(value=0.0) for _ in range(3)]
        self.pontos.append(p_vars)

        p_frame = ttk.Frame(self.pontos_innerFrame)
        p_frame.pack(fill=tk.X, padx=5, pady=2)

        lbl_idx = ttk.Label(p_frame, width=3)
        lbl_idx.pack(side=tk.LEFT)

        for i, axis in enumerate(['X:', 'Y:', 'Z:']):
            ttk.Label(p_frame, text=axis).pack(side=tk.LEFT, padx=(2, 1))
            ttk.Entry(p_frame, textvariable=p_vars[i], width=5).pack(side=tk.LEFT)

        btn_remove = ttk.Button(p_frame, text='-', width=2, command=lambda f=p_frame, v=p_vars: self._remove_ponto(f, v))
        btn_remove.pack(side=tk.RIGHT, padx=(10, 0))

        self._recalcular_indices()

        self.canvas.update_idletasks()
        self.canvas.yview_moveto(1.0)

    def _remove_ponto(self, f, v):
        if len(self.pontos) <= 1:
            return

        f.destroy()
        self.pontos.remove(v)

        self._recalcular_indices()

    def _recalcular_indices(self):
        for idx, p_frame in enumerate(self.pontos_innerFrame.winfo_children()):
            label_indice = p_frame.winfo_children()[0]
            label_indice.config(text=f"P{idx + 1}")

    def _parse_texto_pontos(self):
        """Parseia pontos no formato (x1,y1),(x2,y2),... ou (x1,y1,z1),(x2,y2,z2),..."""
        import re

        texto = self.var_texto_pontos.get().strip()
        if not texto:
            return

        # Encontra todos os grupos entre parênteses
        grupos = re.findall(r'\(([^)]+)\)', texto)

        if not grupos:
            messagebox.showerror("Erro", "Formato inválido. Use: (x1,y1),(x2,y2),...")
            return

        tipo = self.var_tipo.get()
        min_pontos = 4 if tipo in ("Bezier", "BSpline") else 1

        if len(grupos) < min_pontos:
            messagebox.showerror("Erro", f"Mínimo de {min_pontos} pontos para {tipo}.")
            return

        novos_pontos = []
        for grupo in grupos:
            valores = [v.strip() for v in grupo.split(',')]
            try:
                if len(valores) == 2:
                    novos_pontos.append((float(valores[0]), float(valores[1]), 0.0))
                elif len(valores) == 3:
                    novos_pontos.append((float(valores[0]), float(valores[1]), float(valores[2])))
                else:
                    messagebox.showerror("Erro", f"Ponto com {len(valores)} coordenadas: ({grupo})")
                    return
            except ValueError:
                messagebox.showerror("Erro", f"Valor inválido em: ({grupo})")
                return

        # Limpa pontos existentes
        for widget in self.pontos_innerFrame.winfo_children():
            widget.destroy()
        self.pontos.clear()

        # Adiciona os novos pontos
        for (x, y, z) in novos_pontos:
            p_vars = [tk.DoubleVar(value=x), tk.DoubleVar(value=y), tk.DoubleVar(value=z)]
            self.pontos.append(p_vars)

            p_frame = ttk.Frame(self.pontos_innerFrame)
            p_frame.pack(fill=tk.X, padx=5, pady=2)

            lbl_idx = ttk.Label(p_frame, width=3)
            lbl_idx.pack(side=tk.LEFT)

            for i, axis in enumerate(['X:', 'Y:', 'Z:']):
                ttk.Label(p_frame, text=axis).pack(side=tk.LEFT, padx=(2, 1))
                ttk.Entry(p_frame, textvariable=p_vars[i], width=5).pack(side=tk.LEFT)

            btn_remove = ttk.Button(p_frame, text='-', width=2, command=lambda f=p_frame, v=p_vars: self._remove_ponto(f, v))
            btn_remove.pack(side=tk.RIGHT, padx=(10, 0))

        self._recalcular_indices()

        self.canvas.update_idletasks()
        self.canvas.yview_moveto(0.0)

    def _name_obj(self):
        count = len(self.e.objetos) + 1
        
        while True:
            obj_name = "Obj" + str(count)

            for o in self.e.objetos:
                if o.label == obj_name:
                    count += 1
                    break
            else:
                return obj_name 

    def _create_obj(self):
        lbl = self.entry_nome.get()
        pos = (self.vars['pos.x'].get(), self.vars['pos.y'].get(), self.vars['pos.z'].get())
        rot = (self.vars['rot.x'].get(), self.vars['rot.y'].get(), self.vars['rot.z'].get())
        esc = (self.vars['esc.x'].get(), self.vars['esc.y'].get(), self.vars['esc.z'].get())
        
        pontos = []
        for i in self.pontos:
            ponto = (i[0].get(), i[1].get(), i[2].get())
            pontos.append(Ponto3D(*ponto))

        tipo = self.var_tipo.get()

        if tipo in ("Bezier", "BSpline") and len(pontos) < 4:
            messagebox.showerror("Erro", f"Mínimo de 4 pontos de controle para {tipo}.")
            return

        cor_con = self.var_con.get()
        cor_enc = self.var_enc.get() if self.var_transp.get() == "cor" else None

        self.add_cb(lbl, pos, rot, esc, pontos, cor_con, cor_enc, tipo)

        self.destroy()

class SuperficieWindow(tk.Toplevel):
    """Janela de criação de superfícies cúbicas de Bézier ou B-Spline.

    Suporta dois modos de entrada:
      - Matriz NxN (4 <= N <= 20): o usuário insere uma única grade de pontos
        de controle e o SGI subdivide automaticamente em retalhos 4x4.
      - Retalhos manuais 4x4: o modo clássico, um retalho por vez.

    Formato de entrada (ambos os modos):
        (x,y,z),(x,y,z),...;(x,y,z),...;...
        Linhas separadas por ';', pontos por '(x,y,z)'.
    """

    def __init__(self, root, e, add_cb):
        super().__init__(root)
        self.title("Nova Superfície")
        self.geometry("620x780")
        self.resizable(True, True)

        self.e = e
        self.add_cb = add_cb
        self._retalho_vars: list[tk.StringVar] = []   # StringVar de cada retalho manual

        main = ttk.Frame(self, padding=12)
        main.pack(fill=tk.BOTH, expand=True)

        # -- Nome -------------------------------------------------------------
        nome_f = ttk.Frame(main)
        nome_f.pack(fill=tk.X, pady=(0, 6))
        ttk.Label(nome_f, text="Nome:").pack(side=tk.LEFT, padx=(0, 4))
        self.var_nome = tk.StringVar(value=self._name_obj())
        ttk.Entry(nome_f, textvariable=self.var_nome, width=30).pack(side=tk.LEFT)

        # -- Tipo -------------------------------------------------------------
        tipo_f = ttk.LabelFrame(main, text="Tipo de Superfície")
        tipo_f.pack(fill=tk.X, pady=(0, 6))
        self.var_tipo = tk.StringVar(value="BSpline")
        ttk.Radiobutton(tipo_f, text="Bézier",  variable=self.var_tipo, value="Bezier").pack(side=tk.LEFT, padx=10, pady=4)
        ttk.Radiobutton(tipo_f, text="B-Spline", variable=self.var_tipo, value="BSpline").pack(side=tk.LEFT, padx=10, pady=4)

        # -- Gpoints e Cor ----------------------------------------------------
        cfg_f = ttk.Frame(main)
        cfg_f.pack(fill=tk.X, pady=(0, 6))

        ttk.Label(cfg_f, text="Resolução (gpoints):").pack(side=tk.LEFT, padx=(0, 4))
        self.var_gpoints = tk.IntVar(value=15)
        ttk.Spinbox(cfg_f, from_=3, to=50, textvariable=self.var_gpoints, width=5).pack(side=tk.LEFT, padx=(0, 16))

        ttk.Label(cfg_f, text="Contorno:").pack(side=tk.LEFT, padx=(0, 4))
        self.var_con = tk.StringVar(value="#4488FF")
        self.btn_con = tk.Button(cfg_f, bg=self.var_con.get(), width=2, command=self._escolher_cor)
        self.btn_con.pack(side=tk.LEFT)

        ttk.Label(cfg_f, text="Preench.:").pack(side=tk.LEFT, padx=(10, 4))
        self.var_enc = tk.StringVar(value="")
        self.btn_enc = tk.Button(cfg_f, bg="#888888", width=2, command=self._escolher_enc)
        self.btn_enc.pack(side=tk.LEFT)
        self.var_transp = tk.BooleanVar(value=True)
        ttk.Checkbutton(cfg_f, text="Transparente", variable=self.var_transp,
                        command=self._on_transp).pack(side=tk.LEFT, padx=6)

        # -- Seletor de modo de entrada ----------------------------------------
        modo_f = ttk.LabelFrame(main, text="Modo de Entrada")
        modo_f.pack(fill=tk.X, pady=(0, 6))
        self.var_modo = tk.StringVar(value="nxn")
        ttk.Radiobutton(modo_f, text="Matriz NxN (subdivisão automática)",
                        variable=self.var_modo, value="nxn",
                        command=self._on_modo_change).pack(side=tk.LEFT, padx=10, pady=4)
        ttk.Radiobutton(modo_f, text="Retalhos manuais 4x4",
                        variable=self.var_modo, value="manual",
                        command=self._on_modo_change).pack(side=tk.LEFT, padx=10, pady=4)

        # -- Container que alterna entre os dois modos -------------------------
        self._mode_container = ttk.Frame(main)
        self._mode_container.pack(fill=tk.BOTH, expand=True, pady=(0, 6))

        # --- MODO NxN --------------------------------------------------------
        self._nxn_frame = ttk.LabelFrame(self._mode_container,
                                          text="Matriz NxN de pontos de controle (4 <= N <= 20)")
        hint_nxn = ("Formato: N linhas de N pontos separadas por ';'\n"
                     "Cada ponto: (x,y,z)   Ex: (0,0,0),(1,0,0),(2,0,0),(3,0,0),(4,0,0)\n"
                     "O SGI subdivide automaticamente em retalhos 4x4 com janela deslizante.")
        ttk.Label(self._nxn_frame, text=hint_nxn, font=("Courier", 8),
                  foreground=FG_DIM).pack(anchor=tk.W, padx=6, pady=(4, 2))

        self.var_nxn_text = tk.StringVar()
        # Área de texto grande para a matriz NxN
        txt_frame = ttk.Frame(self._nxn_frame)
        txt_frame.pack(fill=tk.BOTH, expand=True, padx=6, pady=4)
        self._nxn_text = tk.Text(txt_frame, height=12, width=70, font=("Courier", 9),
                                  wrap=tk.NONE, bg=BG_PANEL, fg=FG_BASE)
        nxn_scroll_y = ttk.Scrollbar(txt_frame, orient="vertical", command=self._nxn_text.yview)
        nxn_scroll_x = ttk.Scrollbar(txt_frame, orient="horizontal", command=self._nxn_text.xview)
        self._nxn_text.configure(yscrollcommand=nxn_scroll_y.set,
                                  xscrollcommand=nxn_scroll_x.set)
        self._nxn_text.grid(row=0, column=0, sticky="nsew")
        nxn_scroll_y.grid(row=0, column=1, sticky="ns")
        nxn_scroll_x.grid(row=1, column=0, sticky="ew")
        txt_frame.rowconfigure(0, weight=1)
        txt_frame.columnconfigure(0, weight=1)

        # Exemplo padrão 5x5
        exemplo_5x5 = (
            "(0,0,0),(1,0,0),(2,0,0),(3,0,0),(4,0,0);\n"
            "(0,1,0),(1,1,1),(2,1,1),(3,1,1),(4,1,0);\n"
            "(0,2,0),(1,2,1),(2,2,2),(3,2,1),(4,2,0);\n"
            "(0,3,0),(1,3,1),(2,3,1),(3,3,1),(4,3,0);\n"
            "(0,4,0),(1,4,0),(2,4,0),(3,4,0),(4,4,0)"
        )
        self._nxn_text.insert("1.0", exemplo_5x5)

        info_lbl_f = ttk.Frame(self._nxn_frame)
        info_lbl_f.pack(fill=tk.X, padx=6, pady=(0, 4))
        self._nxn_info = ttk.Label(info_lbl_f, text="", font=("Arial", 9), foreground=FG_ACCENT)
        self._nxn_info.pack(side=tk.LEFT)

        # --- MODO RETALHOS MANUAIS -------------------------------------------
        self._manual_frame = ttk.LabelFrame(self._mode_container,
                                             text="Retalhos (matriz 4x4 de pontos de controle)")
        hint_manual = ("Formato por retalho: 4 linhas separadas por  ';'\n"
                       "Cada linha: (x,y,z),(x,y,z),(x,y,z),(x,y,z)\n"
                       "Exemplo linha:  (0,0,0),(1,0,0),(2,0,0),(3,0,0)")
        ttk.Label(self._manual_frame, text=hint_manual, font=("Courier", 8),
                  foreground=FG_DIM).pack(anchor=tk.W, padx=6, pady=(4, 2))

        # Canvas scrollável para os retalhos
        self._ret_canvas = tk.Canvas(self._manual_frame, highlightthickness=0,
                                     bg=BG_PANEL, height=280)
        _scroll = ttk.Scrollbar(self._manual_frame, orient="vertical",
                                command=self._ret_canvas.yview)
        self._ret_inner = ttk.Frame(self._ret_canvas)
        self._ret_inner.bind(
            "<Configure>",
            lambda e: self._ret_canvas.configure(
                scrollregion=self._ret_canvas.bbox("all")))
        self._ret_canvas.create_window((0, 0), window=self._ret_inner, anchor="nw")
        self._ret_canvas.configure(yscrollcommand=_scroll.set)
        self._ret_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        _scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self._ret_canvas.bind("<Button-4>", lambda e: self._ret_canvas.yview_scroll(-1, "units"))
        self._ret_canvas.bind("<Button-5>", lambda e: self._ret_canvas.yview_scroll(1, "units"))

        # Botões de retalho
        btn_manual_f = ttk.Frame(self._manual_frame)
        btn_manual_f.pack(fill=tk.X, padx=6, pady=4)
        ttk.Button(btn_manual_f, text="+ Adicionar retalho",
                   command=self._add_retalho).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(btn_manual_f, text="− Remover último",
                   command=self._remove_last_retalho).pack(side=tk.LEFT)

        # -- Botões finais -----------------------------------------------------
        final_f = ttk.Frame(main)
        final_f.pack(fill=tk.X)
        ttk.Button(final_f, text="Cancelar", command=self.destroy).pack(side=tk.LEFT)
        ttk.Button(final_f, text="Criar Superfície", style="Accent.TButton",
                   command=self._criar).pack(side=tk.RIGHT)

        # Mostra o modo inicial (NxN)
        self._on_modo_change()

    # -- troca de modo ---------------------------------------------------------
    def _on_modo_change(self):
        modo = self.var_modo.get()
        if modo == "nxn":
            self._manual_frame.pack_forget()
            self._nxn_frame.pack(in_=self._mode_container, fill=tk.BOTH, expand=True)
        else:
            self._nxn_frame.pack_forget()
            self._manual_frame.pack(in_=self._mode_container, fill=tk.BOTH, expand=True)
            if not self._retalho_vars:
                self._add_retalho(exemplo=True)

    # -- helpers de cor -------------------------------------------------------
    def _escolher_cor(self):
        cor = colorchooser.askcolor(title="Cor do Contorno")[1]
        if cor:
            self.var_con.set(cor)
            self.btn_con.config(bg=cor)

    def _escolher_enc(self):
        cor = colorchooser.askcolor(title="Cor do Preenchimento")[1]
        if cor:
            self.var_enc.set(cor)
            self.btn_enc.config(bg=cor)

    def _on_transp(self):
        if self.var_transp.get():
            self.btn_enc.config(state=tk.DISABLED)
        else:
            self.btn_enc.config(state=tk.NORMAL)

    # -- gestão de retalhos manuais -------------------------------------------
    def _add_retalho(self, exemplo=False):
        idx = len(self._retalho_vars) + 1
        var = tk.StringVar()

        if exemplo and idx == 1:
            # Retalho de exemplo: plano horizontal simples
            var.set(
                "(0,0,0),(1,0,0),(2,0,0),(3,0,0);"
                "(0,1,0),(1,1,1),(2,1,1),(3,1,0);"
                "(0,2,0),(1,2,1),(2,2,1),(3,2,0);"
                "(0,3,0),(1,3,0),(2,3,0),(3,3,0)"
            )

        self._retalho_vars.append(var)

        frame = ttk.LabelFrame(self._ret_inner, text=f"Retalho {idx}")
        frame.pack(fill=tk.X, padx=6, pady=4)

        ttk.Entry(frame, textvariable=var, width=60,
                  font=("Courier", 8)).pack(fill=tk.X, padx=4, pady=4)

        self._ret_canvas.update_idletasks()
        self._ret_canvas.yview_moveto(1.0)

    def _remove_last_retalho(self):
        if not self._retalho_vars:
            return
        self._retalho_vars.pop()
        children = self._ret_inner.winfo_children()
        if children:
            children[-1].destroy()

    # -- parsing --------------------------------------------------------------
    @staticmethod
    def _parse_retalho(texto: str):
        """
        Parseia um retalho no formato:
            (x,y,z),(x,y,z),(x,y,z),(x,y,z);...;...
        Retorna lista de 4 listas de 4 Ponto3D, ou lança ValueError.
        """
        import re
        linhas = [l.strip() for l in texto.strip().split(';')]
        if len(linhas) != 4:
            raise ValueError(f"Esperado 4 linhas separadas por ';', obtido {len(linhas)}")
        retalho = []
        for li, linha in enumerate(linhas):
            grupos = re.findall(r'\(([^)]+)\)', linha)
            if len(grupos) != 4:
                raise ValueError(
                    f"Linha {li+1}: esperados 4 pontos, obtidos {len(grupos)}")
            fila = []
            for g in grupos:
                vals = [v.strip() for v in g.split(',')]
                if len(vals) != 3:
                    raise ValueError(f"Ponto ({g}) não tem 3 coordenadas")
                fila.append(Ponto3D(float(vals[0]), float(vals[1]), float(vals[2])))
            retalho.append(fila)
        return retalho

    @staticmethod
    def _parse_matriz_nxn(texto: str):
        """
        Parseia uma matriz NxN (4 <= N <= 20) de pontos de controle.

        Formato:
            (x,y,z),(x,y,z),...;(x,y,z),...;...
            Linhas separadas por ';', cada linha com N pontos.

        Returns:
            Lista de N listas de N Ponto3D.
        Raises:
            ValueError se formato inválido ou dimensão fora de [4,20].
        """
        import re
        linhas_raw = [l.strip() for l in texto.strip().split(';') if l.strip()]
        n_rows = len(linhas_raw)

        if n_rows < 4:
            raise ValueError(f"Mínimo 4 linhas (obtido {n_rows})")
        if n_rows > 20:
            raise ValueError(f"Máximo 20 linhas (obtido {n_rows})")

        matriz = []
        n_cols = None
        for li, linha in enumerate(linhas_raw):
            grupos = re.findall(r'\(([^)]+)\)', linha)
            if n_cols is None:
                n_cols = len(grupos)
                if n_cols < 4:
                    raise ValueError(f"Mínimo 4 colunas (obtido {n_cols})")
                if n_cols > 20:
                    raise ValueError(f"Máximo 20 colunas (obtido {n_cols})")
            elif len(grupos) != n_cols:
                raise ValueError(
                    f"Linha {li+1}: esperados {n_cols} pontos, obtidos {len(grupos)}")

            fila = []
            for g in grupos:
                vals = [v.strip() for v in g.split(',')]
                if len(vals) != 3:
                    raise ValueError(f"Ponto ({g}) não tem 3 coordenadas")
                fila.append(Ponto3D(float(vals[0]), float(vals[1]), float(vals[2])))
            matriz.append(fila)

        if n_rows != n_cols:
            raise ValueError(f"Matriz deve ser quadrada: {n_rows} linhas x {n_cols} colunas")

        return matriz

    @staticmethod
    def _subdividir_nxn(matriz, n):
        """
        Subdivide uma matriz NxN de Ponto3D em retalhos 4x4 usando janela deslizante.

        Para B-Spline cúbica, cada retalho precisa de 4x4 pontos de controle.
        A janela avança de 1 em 1, gerando (N-3) x (N-3) retalhos.

        Args:
            matriz: Lista de N listas de N Ponto3D
            n: Dimensão N da matriz

        Returns:
            Lista de retalhos, cada um sendo uma lista de 4 listas de 4 Ponto3D
        """
        retalhos = []
        for i in range(n - 3):
            for j in range(n - 3):
                retalho = []
                for di in range(4):
                    linha = []
                    for dj in range(4):
                        linha.append(matriz[i + di][j + dj])
                    retalho.append(linha)
                retalhos.append(retalho)
        return retalhos

    # -- criação final --------------------------------------------------------
    def _name_obj(self):
        count = len(self.e.objetos) + 1
        while True:
            name = f"Sup{count}"
            for o in self.e.objetos:
                if o.label == name:
                    count += 1
                    break
            else:
                return name

    def _criar(self):
        modo = self.var_modo.get()

        if modo == "nxn":
            # -- Modo Matriz NxN ------------------------------------------
            texto = self._nxn_text.get("1.0", tk.END).strip()
            if not texto:
                messagebox.showerror("Erro", "Insira a matriz de pontos de controle.")
                return
            try:
                matriz = self._parse_matriz_nxn(texto)
            except ValueError as ex:
                messagebox.showerror("Erro", f"Matriz NxN: {ex}")
                return

            n = len(matriz)
            retalhos = self._subdividir_nxn(matriz, n)
            n_retalhos = len(retalhos)

            self._nxn_info.config(
                text=f"Matriz {n}x{n} -> {n_retalhos} retalho(s) 4x4  "
                     f"[{n-3}x{n-3} grade]")

        else:
            # -- Modo Retalhos Manuais ------------------------------------
            if not self._retalho_vars:
                messagebox.showerror("Erro", "Adicione pelo menos um retalho.")
                return

            retalhos = []
            for i, var in enumerate(self._retalho_vars):
                texto = var.get().strip()
                if not texto:
                    messagebox.showerror("Erro", f"Retalho {i+1} está vazio.")
                    return
                try:
                    retalho = self._parse_retalho(texto)
                except ValueError as ex:
                    messagebox.showerror("Erro", f"Retalho {i+1}: {ex}")
                    return
                retalhos.append(retalho)

        nome   = self.var_nome.get()
        tipo   = self.var_tipo.get()
        gp     = int(self.var_gpoints.get())
        con    = self.var_con.get()
        enc    = None if self.var_transp.get() else self.var_enc.get()

        self.add_cb(nome, tipo, gp, retalhos, con, enc)
        self.destroy()



class Transformacao(tk.Toplevel):
    """Janela de transformação com fila de operações sequenciais."""

    _TIPO_LABELS = {
        "Posição":     ("dx", "dy", "dz"),
        "Rotação":     ("rx", "ry", "rz"),
        "Escala":      ("sx", "sy", "sz"),
        "Rotação Eixo": None,  # tratamento especial
    }

    def __init__(self, root, obj, apply_queue_cb):
        super().__init__(root)
        self.title("Transformação")
        self.geometry("340x560")
        self.resizable(False, True)

        self.obj = obj
        self.apply_queue_cb = apply_queue_cb

        self._queue: list[tuple[str, tuple]] = []

        main_frame = ttk.Frame(self, padding="12")
        main_frame.pack(fill=tk.BOTH, expand=True)

        tipo_frame = ttk.LabelFrame(main_frame, text="Tipo de transformação")
        tipo_frame.pack(fill=tk.X, padx=0, pady=(0, 8))

        self.var_tipo = tk.StringVar(value="Posição")
        for tipo in ("Posição", "Rotação", "Escala", "Rotação Eixo"):
            ttk.Radiobutton(
                tipo_frame, text=tipo,
                variable=self.var_tipo, value=tipo,
                command=self._on_tipo_change
            ).pack(side=tk.LEFT, padx=6, pady=6)

        # Frame padrão (3 campos: Posição, Rotação, Escala)
        self.entry_frame = ttk.LabelFrame(main_frame, text="Valores")
        self.entry_frame.pack(fill=tk.X, padx=0, pady=(0, 4))

        self.entry_vars: list[tk.DoubleVar] = []
        self.entry_labels: list[ttk.Label] = []
        self.entry_widgets: list[ttk.Entry] = []

        for i in range(3):
            lbl = ttk.Label(self.entry_frame, text="", width=4, anchor=tk.E)
            lbl.grid(row=0, column=i * 2, padx=(8 if i == 0 else 6, 2), pady=8)
            var = tk.DoubleVar(value=0.0)
            ent = ttk.Entry(self.entry_frame, textvariable=var, width=7)
            ent.grid(row=0, column=i * 2 + 1, padx=(0, 6), pady=8)
            self.entry_labels.append(lbl)
            self.entry_vars.append(var)
            self.entry_widgets.append(ent)

        # Frame especial para Rotação Eixo (7 campos)
        self.eixo_frame = ttk.LabelFrame(main_frame, text="Eixo Arbitário (ponto + direção + ângulo)")
        _eixo_fields = [
            ("px", 0.0), ("py", 0.0), ("pz", 0.0),
            ("dx", 0.0), ("dy", 0.0), ("dz", 1.0),
            ("θ°",  0.0),
        ]
        self.eixo_vars: list[tk.DoubleVar] = []
        for col, (nome, val) in enumerate(_eixo_fields):
            row_e = col // 4
            col_e = col % 4
            ttk.Label(self.eixo_frame, text=f"{nome}:").grid(
                row=row_e, column=col_e*2, padx=(6,1), pady=4, sticky=tk.E)
            v = tk.DoubleVar(value=val)
            ttk.Entry(self.eixo_frame, textvariable=v, width=6).grid(
                row=row_e, column=col_e*2+1, padx=(0,4), pady=4)
            self.eixo_vars.append(v)

        self._on_tipo_change()

        self.btn_add = ttk.Button(
            main_frame, text="+ Adicionar à fila",
            command=self._add_transform
        )
        self.btn_add.pack(fill=tk.X, padx=0, pady=(0, 6))

        self.transf_frame = ttk.LabelFrame(main_frame, text="Fila de transformações")
        self.transf_frame.pack(fill=tk.BOTH, expand=True, padx=0, pady=(0, 8))

        self._queue_canvas = tk.Canvas(
            self.transf_frame, highlightthickness=0,
            bg=BG_CARD, height=180
        )
        self._queue_scrollbar = ttk.Scrollbar(
            self.transf_frame, orient="vertical",
            command=self._queue_canvas.yview
        )
        self._queue_inner = ttk.Frame(self._queue_canvas)
        self._queue_inner.bind(
            "<Configure>",
            lambda e: self._queue_canvas.configure(
                scrollregion=self._queue_canvas.bbox("all")
            )
        )
        self._queue_canvas.create_window((0, 0), window=self._queue_inner, anchor="nw")
        self._queue_canvas.configure(yscrollcommand=self._queue_scrollbar.set)
        self._queue_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self._queue_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self._queue_canvas.bind_all("<MouseWheel>", self._on_mouse_wheel)
        self._queue_canvas.bind_all("<Button-4>", self._on_mouse_wheel)
        self._queue_canvas.bind_all("<Button-5>", self._on_mouse_wheel)

        btn_row = ttk.Frame(main_frame)
        btn_row.pack(fill=tk.X, padx=0)

        self.btn_clear = ttk.Button(
            btn_row, text="Limpar fila",
            command=self._clear_queue, style="Danger.TButton"
        )
        self.btn_clear.pack(side=tk.LEFT, padx=(0, 4))

        self.btn_apply = ttk.Button(
            btn_row, text="Aplicar transformações",
            command=self._apply_changes, style="Accent.TButton"
        )
        self.btn_apply.pack(side=tk.RIGHT)


    def _on_tipo_change(self):
        tipo = self.var_tipo.get()
        if tipo == "Rotação Eixo":
            self.entry_frame.pack_forget()
            self.eixo_frame.pack(fill=tk.X, padx=0, pady=(0, 4))
        else:
            self.eixo_frame.pack_forget()
            self.entry_frame.pack(fill=tk.X, padx=0, pady=(0, 4))
            axis_names = self._TIPO_LABELS[tipo]
            for i, name in enumerate(axis_names):
                self.entry_labels[i].config(text=f"{name}:")
                self.entry_vars[i].set(1.0 if tipo == "Escala" else 0.0)

    def _on_mouse_wheel(self, event):
        if event.num == 5 or event.delta < 0:
            self._queue_canvas.yview_scroll(1, "units")
        elif event.num == 4 or event.delta > 0:
            self._queue_canvas.yview_scroll(-1, "units")

    def _rebuild_queue_display(self):
        for w in self._queue_inner.winfo_children():
            w.destroy()

        if not self._queue:
            lbl = ttk.Label(
                self._queue_inner, text="Nenhuma transformação na fila.",
                foreground=FG_DIM, font=FONT_MONO_S
            )
            lbl.pack(padx=10, pady=16)
            return

        axis_map = {
            "Posição": ("dx", "dy", "dz"),
            "Rotação": ("rx", "ry", "rz"),
            "Escala":  ("sx", "sy", "sz"),
            "Rotação Eixo": ("px","py","pz","dx","dy","dz","θ°"),
        }

        for idx, (tipo, vals) in enumerate(self._queue):
            row = ttk.Frame(self._queue_inner, style="Card.TFrame")
            row.pack(fill=tk.X, padx=6, pady=2)

            ttk.Label(
                row, text=f"{idx+1:02d}", width=3,
                foreground=FG_DIM, font=FONT_MONO_S,
                style="Card.TLabel"
            ).pack(side=tk.LEFT, padx=(6, 4), pady=4)

            ttk.Label(
                row, text=tipo, width=10,
                foreground=FG_ACCENT, font=FONT_MONO_B,
                style="Card.TLabel"
            ).pack(side=tk.LEFT, padx=(0, 6), pady=4)

            axes = axis_map.get(tipo, ())
            for ax, v in zip(axes, vals):
                ttk.Label(
                    row, text=f"{ax}={v:+.2f}",
                    foreground=FG_BASE, font=FONT_MONO_S,
                    style="Card.TLabel"
                ).pack(side=tk.LEFT, padx=3, pady=4)

            def _remove(i=idx):
                self._queue.pop(i)
                self._rebuild_queue_display()

            ttk.Button(
                row, text="x", width=2, command=_remove
            ).pack(side=tk.RIGHT, padx=4, pady=2)

    def _add_transform(self):
        tipo = self.var_tipo.get()
        try:
            if tipo == "Rotação Eixo":
                vals = tuple(v.get() for v in self.eixo_vars)  # 7 valores
            else:
                vals = tuple(v.get() for v in self.entry_vars)  # 3 valores
        except tk.TclError:
            return

        self._queue.append((tipo, vals))
        self._rebuild_queue_display()

        self._queue_canvas.update_idletasks()
        self._queue_canvas.yview_moveto(1.0)

    def _clear_queue(self):
        self._queue.clear()
        self._rebuild_queue_display()

    def _apply_changes(self):
        if not self._queue:
            return
        
        self.apply_queue_cb(self.obj, self._queue)
        self.destroy()


class NavigationPanel(ttk.Frame):
    """ Painel de navegação """
    def __init__(self, root, move_cb, rot_cb, zoom_cb, clip_strategy_cb=None, projection_mode_cb=None):
        super().__init__(root, width=220, style="Panel.TFrame")
 
        self.label = ttk.Label(self, text="Navegação", font=("Arial", 10, "bold"))
        self.label.pack(anchor=tk.W, padx=5, pady=5)
 
        clip_frame = ttk.LabelFrame(self, text="Clipagem de Retas", style="Panel.TLabelframe")
        clip_frame.pack(side=tk.LEFT, padx=(10, 4), pady=4, anchor=tk.CENTER)
 
        self.var_clip = tk.StringVar(value="Liang-Barsky")
 
        def _on_clip_change():
            if clip_strategy_cb:
                clip_strategy_cb(self.var_clip.get())
 
        ttk.Radiobutton(
            clip_frame, text="Cohen-Sutherland",
            variable=self.var_clip, value="Cohen-Sutherland",
            command=_on_clip_change
        ).pack(anchor=tk.W, padx=8, pady=2)
 
        ttk.Radiobutton(
            clip_frame, text="Liang-Barsky",
            variable=self.var_clip, value="Liang-Barsky",
            command=_on_clip_change
        ).pack(anchor=tk.W, padx=8, pady=2)
 
        # -- Projeção ----------------------------------------------------------
        proj_frame = ttk.LabelFrame(self, text="Projeção", style="Panel.TLabelframe")
        proj_frame.pack(side=tk.LEFT, padx=(4, 10), pady=4, anchor=tk.CENTER)

        self.var_proj = tk.StringVar(value="perspectiva")

        def _on_proj_change():
            if projection_mode_cb:
                projection_mode_cb(self.var_proj.get())

        ttk.Radiobutton(
            proj_frame, text="Perspectiva",
            variable=self.var_proj, value="perspectiva",
            command=_on_proj_change
        ).pack(anchor=tk.W, padx=8, pady=2)

        ttk.Radiobutton(
            proj_frame, text="Ortogonal",
            variable=self.var_proj, value="ortogonal",
            command=_on_proj_change
        ).pack(anchor=tk.W, padx=8, pady=2)

        # -- COP / Zoom (grande-angular ↔ teleobjetiva) ------------------------
        zoom_frame = ttk.LabelFrame(self, text="COP (cdv)", style="Panel.TLabelframe")
        zoom_frame.pack(side=tk.RIGHT, padx=10, anchor=tk.CENTER)

        ttk.Label(zoom_frame, text="Grande Angular", font=("Arial", 7)).pack(pady=(2, 0))
        ttk.Button(zoom_frame, text="+ Z (grande ang.)", width=16,
                   command=lambda: zoom_cb('z')).pack(pady=1, padx=4)
        ttk.Button(zoom_frame, text="- X (teleobjetiva)", width=16,
                   command=lambda: zoom_cb('x')).pack(pady=1, padx=4)
        ttk.Label(zoom_frame, text="Teleobjetiva", font=("Arial", 7)).pack(pady=(0, 2))

        ctrl_frame = ttk.Frame(self)
        ctrl_frame.pack(expand=True, pady=(0, 10))
 
        # botões externos (rotação)
        ttk.Button(ctrl_frame, text="↺ U", width=5, command=lambda: rot_cb('u')).grid(row=0, column=0, sticky=tk.SE, padx=2, pady=2)
        ttk.Button(ctrl_frame, text="▲ I", width=5, command=lambda: rot_cb('i')).grid(row=0, column=1, sticky=tk.S, padx=2, pady=2)
        ttk.Button(ctrl_frame, text="↻ O", width=5, command=lambda: rot_cb('o')).grid(row=0, column=2, sticky=tk.SW, padx=2, pady=2)
        ttk.Button(ctrl_frame, text="↶ J", width=5, command=lambda: rot_cb('j')).grid(row=1, column=0, sticky=tk.E, padx=2, pady=2)
        ttk.Button(ctrl_frame, text="↷ L", width=5, command=lambda: rot_cb('l')).grid(row=1, column=2, sticky=tk.W, padx=2, pady=2)
        ttk.Button(ctrl_frame, text="⃕▼ K", width=5, command=lambda: rot_cb('k')).grid(row=2, column=1, sticky=tk.N, padx=2, pady=2)
 
        # botões internos (movimentação)
        mov_frame = ttk.Frame(ctrl_frame, relief=tk.FLAT, borderwidth=0)
        mov_frame.grid(row=1, column=1, padx=6, pady=6)
 
        ttk.Button(mov_frame, text="Q ▼", width=4, command=lambda: move_cb('q')).grid(row=0, column=0, padx=1, pady=1)
        ttk.Button(mov_frame, text="W 🡁", width=4, command=lambda: move_cb('w')).grid(row=0, column=1, padx=1, pady=1)
        ttk.Button(mov_frame, text="E ▲", width=4, command=lambda: move_cb('e')).grid(row=0, column=2, padx=1, pady=1)
        ttk.Button(mov_frame, text="A ◀", width=4, command=lambda: move_cb('a')).grid(row=1, column=0, padx=1, pady=1)
        ttk.Button(mov_frame, text="S 🡃", width=4, command=lambda: move_cb('s')).grid(row=1, column=1, padx=1, pady=1)
        ttk.Button(mov_frame, text="D ▶", width=4, command=lambda: move_cb('d')).grid(row=1, column=2, padx=1, pady=1)
        
       
class DisplayFilePanel(ttk.LabelFrame):
    """ Classe que lista todos os objetos em cena """
    def __init__(self, root, e, select_cb):
        super().__init__(root, width=200, style="Panel.TLabelframe", text="Display File")
        self.pack_propagate(False)

        self.e = e
        self.select_cb = select_cb
        self._build()

    def _build(self):
        self.tree = ttk.Treeview(self, show="tree")
        self.tree.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)
        self.tree.bind("<<TreeviewSelect>>", self._on_tree_select)

    def refresh(self):
        for o in self.tree.get_children():
            self.tree.delete(o)

        for i, o in enumerate(self.e.objetos):
            self.tree.insert("", tk.END, text=o.label, iid=str(i))

    def _on_tree_select(self, event):
        selected = self.tree.selection()
        if selected:
            idx = int(selected[0])
            
            obj = self.e.objetos[idx]
            
            self.select_cb(obj)
    
       
class PropertyPanel(ttk.Frame):
    """ Classe que edita e visualiza as propriedades de um objetos em cena escolhido """
    def __init__(self, root, apply_cb, remove_cb, open_queue_cb):
        super().__init__(root, width=200, style="Panel.TFrame")
        self.pack_propagate(False)

        self.apply_cb = apply_cb
        self.remove_cb = remove_cb
        self.open_queue_cb = open_queue_cb

        self.obj = None
        self.pontos = []
 
        # PROPRIEDADES
        self.label = ttk.Label(self, text="Propriedades", font=("Arial", 10, "bold"))
        self.label.pack(anchor=tk.W, padx=5, pady=(0, 10))

        self.vars = {
            "nome":  tk.StringVar(value="Sem objeto selecionado"),
            "pos.x": tk.DoubleVar(), "pos.y": tk.DoubleVar(), "pos.z": tk.DoubleVar(),
            "rot.x": tk.DoubleVar(), "rot.y": tk.DoubleVar(), "rot.z": tk.DoubleVar(),
            "esc.x": tk.DoubleVar(), "esc.y": tk.DoubleVar(), "esc.z": tk.DoubleVar()
        }

        self._create_vector_input("Nome", n='nome')
        self._create_vector_input("Posição", vx='pos.x', vy='pos.y', vz='pos.z')
        self._create_vector_input("Rotação", vx='rot.x', vy='rot.y', vz='rot.z')
        self._create_vector_input("Escala",  vx='esc.x', vy='esc.y', vz='esc.z')
    
        # TRANSFORMACOES:
        """
        self.transf_frame = ttk.LabelFrame(self, text="Transformações:")
        self.transf_frame.pack(fill=tk.BOTH, padx=5, pady=2)
        
        self.canvas = tk.Canvas(self.transf_frame, highlightthickness=0, width=180, height=200, bg=BG_PANEL)

        self.pontos_innerFrame = ttk.Frame(self.canvas)
        self.pontos_innerFrame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.create_window((0, 0), window=self.pontos_innerFrame, anchor="nw")
        self.canvas.configure(scrollregion=self.canvas.bbox('all'))

        self.canvas.bind_all("<MouseWheel>", self._on_mouse_wheel)
        self.canvas.bind_all("<Button-4>", self._on_mouse_wheel)
        self.canvas.bind_all("<Button-5>", self._on_mouse_wheel)
        
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        """

        # APLICA TRANSFORMAÇÕES
        self.btn_transf = ttk.Button(self, text="Iniciar transformação", command=self._open_queue, state=tk.DISABLED)
        self.btn_transf.pack(fill=tk.X, padx=5, pady=(7, 0))
      
        self.btn_del = ttk.Button(self, text="Deletar objeto", command=self._remove_obj, state=tk.DISABLED)
        self.btn_del.pack(fill=tk.X, padx=5, pady=(7, 0))


    def _on_mouse_wheel(self, event):
        over_widget = str(event.widget)
        container = str(self.pontos_frame)

        if over_widget.startswith(container):
            if event.num == 5 or event.delta < 0:
                self.canvas.yview_scroll(1, "units")
            elif event.num == 4 or event.delta > 0:
                    self.canvas.yview_scroll(-1, "units")
    """
    def _list_points(self):
        for widget in self.pontos_innerFrame.winfo_children():
            widget.destroy()

        self.pontos.clear()
        
        if not self.obj:
            return
    
        idx = 0
        for forma in self.obj.malhaPura.formas:
            for ponto in forma.allPontos:
                idx += 1

                row_frame = ttk.Frame(self.pontos_innerFrame)
                row_frame.pack(fill=tk.X, padx=2, pady=2)

                x = tk.DoubleVar(value=round(ponto.x, 2))
                y = tk.DoubleVar(value=round(ponto.y, 2))
                z = tk.DoubleVar(value=round(ponto.z, 2))

                self.pontos.append((x, y, z))

                ttk.Label(row_frame, text="X: ").pack(side=tk.LEFT)
                ttk.Entry(row_frame, textvariable=x, width=4).pack(side=tk.LEFT, padx=(0, 4))

                ttk.Label(row_frame, text="Y: ").pack(side=tk.LEFT)
                ttk.Entry(row_frame, textvariable=y, width=4).pack(side=tk.LEFT, padx=(0, 4))

                ttk.Label(row_frame, text="Z: ").pack(side=tk.LEFT)
                ttk.Entry(row_frame, textvariable=z, width=4).pack(side=tk.LEFT, padx=(0, 4))
    """

    def _create_vector_input(self, label_text, n=None, vx=None, vy=None, vz=None):
        frame = ttk.LabelFrame(self, text=label_text)
        frame.pack(fill=tk.X, padx=5, pady=2)

        if n:
            ttk.Label(frame).grid(row=0, column=0, padx=(2,0))
            ttk.Entry(frame, textvariable=self.vars[n], width=20).grid(row=0, column=1, padx=2, pady=2)

        if vx:
            ttk.Label(frame, text="X:").grid(row=0, column=2, padx=(2,0))
            ttk.Entry(frame, textvariable=self.vars[vx], width=4).grid(row=0, column=3, padx=2, pady=2)

        if vy:
            ttk.Label(frame, text="Y:").grid(row=0, column=4, padx=(2,0))
            ttk.Entry(frame, textvariable=self.vars[vy], width=4).grid(row=0, column=5, padx=2, pady=2)

        if vz:
            ttk.Label(frame, text="Z:").grid(row=0, column=6, padx=(2,0))
            ttk.Entry(frame, textvariable=self.vars[vz], width=4).grid(row=0, column=7, padx=2, pady=2)

    def _apply_changes(self):
       
        # ignora a variavel 'nome'
        for var in list(self.vars.keys())[1:]:
            v = self.vars[var].get()

            if type(v) != int and type(v) != float:
                return 

        lbl = self.vars['nome'].get()
        pos = (self.vars['pos.x'].get(), self.vars['pos.y'].get(), self.vars['pos.z'].get())
        rot = (self.vars['rot.x'].get(), self.vars['rot.y'].get(), self.vars['rot.z'].get())
        esc = (self.vars['esc.x'].get(), self.vars['esc.y'].get(), self.vars['esc.z'].get())
        
        self.apply_cb(self.obj, lbl, pos, rot, esc)

    def _open_queue(self):
        if self.obj:
            self.open_queue_cb(self.obj)

    def _remove_obj(self):
        self.btn_transf.configure(state=tk.DISABLED)
        self.btn_del.configure(state=tk.DISABLED)

        self.remove_cb(self.obj)

    def set_obj(self, obj):
        self.obj = obj

        self.vars['nome'].set(obj.label)

        self.vars['pos.x'].set(round(obj.posicao.x, 2))
        self.vars['pos.y'].set(round(obj.posicao.y, 2))
        self.vars['pos.z'].set(round(obj.posicao.z, 2))

        self.vars['rot.x'].set(round(obj.rotacao.x, 2))
        self.vars['rot.y'].set(round(obj.rotacao.y, 2))
        self.vars['rot.z'].set(round(obj.rotacao.z, 2))

        self.vars['esc.x'].set(round(obj.escala.x, 2))
        self.vars['esc.y'].set(round(obj.escala.y, 2))
        self.vars['esc.z'].set(round(obj.escala.z, 2))

        self.btn_transf.configure(state=tk.NORMAL)
        self.btn_del.configure(state=tk.NORMAL)

        #self._list_points()
        """
        formas = self.obj.malha.formas
        for i in formas:
            if isinstance(i, Ponto3D):
                pass
            else:
                for p in i.allPontos:
                    print(p)
        """

class EngineUI(ttk.Frame):
    """ Interface principal do programa """
    def __init__(self, root, Canvas, e,
                refresh_cb,
                moveCamera_cb, 
                rotateCamera_cb, 
                zoomCamera_cb,
                selectObj_cb, 
                applyChanges_cb,
                createObj_cb,
                removeObj_cb,
                openQueue_cb,
                clipStrategy_cb=None,
                projectionMode_cb=None,
                createSurface_cb=None,
                ):
        
        super().__init__(root)
        self.pack(fill=tk.BOTH, expand=True)
        self.pack_propagate(False)

        self.root = root
        self.e = e

        # cima
        #top = ttk.Frame(self, height=25)
        #top.pack(side=tk.TOP, fill=tk.X, pady=(0, 4))
        #top.pack_propagate(False)

        # esquerda
        left = ttk.Frame(self, width=W_LEFT)
        left.pack(side=tk.LEFT, fill=tk.Y)
        left.pack_propagate(False)

        # direita
        right = ttk.Frame(self, width=W_RIGHT)
        right.pack(side=tk.RIGHT, fill=tk.Y)
        right.pack_propagate(False)

        self.properties = PropertyPanel(right, applyChanges_cb, removeObj_cb, openQueue_cb)
        self.properties.pack(fill=tk.Y, side=tk.RIGHT)
        self._sep(right)


        # baixo
        bottom = ttk.Frame(self, height=200)
        bottom.pack(side=tk.BOTTOM, fill=tk.X)
        bottom.pack_propagate(False)

        # centro
        center = ttk.Frame(self)
        center.pack(side=tk.TOP, fill=tk.X)

        self.canvas = Canvas(center, bg=BG_CANVAS, highlightthickness=0, height=800, width=800)

        # modulos
        self._build_menu(e, refresh_cb)

    
        self.btn_create = ttk.Button(left, text="+ Criar objeto", command=createObj_cb)
        self.btn_create.pack(side=tk.BOTTOM, fill=tk.X, padx=8, pady=(0, 2))

        self.btn_create_surf = ttk.Button(
            left, text="+ Criar superfície",
            command=(createSurface_cb if createSurface_cb else lambda: None))
        self.btn_create_surf.pack(side=tk.BOTTOM, fill=tk.X, padx=8, pady=(0, 6))

        self.displayFile = DisplayFilePanel(left, e, selectObj_cb)
        self.displayFile.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.navigation = NavigationPanel(
            bottom, moveCamera_cb, rotateCamera_cb, zoomCamera_cb,
            clip_strategy_cb=clipStrategy_cb,
            projection_mode_cb=projectionMode_cb
        )
        self.navigation.pack(side=tk.BOTTOM, fill=tk.X)

    def _build_menu(self, e, refresh_cb):
        menubar = tk.Menu(self.root, bg=BG_PANEL, fg=FG_BASE, tearoff=False,
                          activebackground=FG_ACCENT, activeforeground=FG_SEL,
                          font=FONT_MONO)
        self.root.config(menu=menubar)

        file_menu = tk.Menu(menubar, bg=BG_PANEL, fg=FG_BASE,
                            activebackground=FG_ACCENT, activeforeground=FG_SEL, 
                            tearoff=False, font=FONT_MONO)
        menubar.add_cascade(label="Arquivo", menu=file_menu)
        file_menu.add_command(label="Abrir .obj...", command=lambda: _on_load_obj(e, refresh_cb, clear=True))
        file_menu.add_command(label="Adicionar .obj...", command=lambda: _on_load_obj(e, refresh_cb, clear=False))
        file_menu.add_separator()
        file_menu.add_command(label="Salvar .obj...", command=lambda: _on_save_obj(e))
        file_menu.add_separator()
        file_menu.add_command(label="Limpar Cena", command=lambda: _on_limpar_cena(e, refresh_cb))

        view_menu = tk.Menu(menubar,
                            activeforeground="#ffffff", 
                            tearoff=False) 
        menubar.add_cascade(label="Visualizar", menu=view_menu)
        view_menu.add_command(label="Resetar Câmera", command=lambda: print("A implementar: Resetar Câmera"))
        view_menu.add_separator()
        view_menu.add_command(label="Mostrar Malha (Wireframe)", command=lambda: print("A implementar: Wireframe"))

        def _on_load_obj(e, refresh_cb, clear):
            path = filedialog.askopenfilename(
                title="Abrir arquivo .obj",
                filetypes=[("Wavefront OBJ", "*.obj"), ("All files", "*.*")],
            )

            if path:
                if clear:
                    e.removeAll()
                
                DescritorOBJ.ler_arquivo_obj(path, e)

                self.displayFile.refresh()
                refresh_cb()

        def _on_save_obj(e):
            path = filedialog.asksaveasfilename(
                title="Salvar arquivo .obj",
                defaultextension=".obj",
                filetypes=[("Wavefront OBJ", "*.obj"), ("All files", "*.*")],
            )
            if not path:
                return

            try:
                DescritorOBJ.escrever_arquivo_obj(path, e)
            except:
                messagebox.showerror("Error ao salvar", str(exec))
                return

            qtd_objetos = len(e.objetos)
            plural = 's' if qtd_objetos else ''

            messagebox.showinfo("Salvo",
                                f"{qtd_objetos} objeto{plural} salvo{plural} em:\n {path}")

        def _on_limpar_cena(e, refresh_cb):
            e.removeAll()
            self.displayFile.refresh()
            refresh_cb()

    def _sep(self, root):
#        ttk.Separator(root, orient="horizontal").pack(fill=tk.X, padx=6, pady=4)
        pass
