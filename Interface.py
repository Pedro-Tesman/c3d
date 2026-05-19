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

class Transformacao(tk.Toplevel):
    """Janela de transformação com fila de operações sequenciais."""

    _TIPO_LABELS = {
        "Posição":  ("dx", "dy", "dz"),
        "Rotação":  ("rx", "ry", "rz"),
        "Escala":   ("sx", "sy", "sz"),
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
        for tipo in ("Posição", "Rotação", "Escala"):
            ttk.Radiobutton(
                tipo_frame, text=tipo,
                variable=self.var_tipo, value=tipo,
                command=self._on_tipo_change
            ).pack(side=tk.LEFT, padx=10, pady=6)

        self.entry_frame = ttk.LabelFrame(main_frame, text="Valores")
        self.entry_frame.pack(fill=tk.X, padx=0, pady=(0, 8))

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
        axis_names = self._TIPO_LABELS[tipo]
        for i, name in enumerate(axis_names):
            self.entry_labels[i].config(text=f"{name}:")
            # reset to sensible defaults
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
                row, text=tipo, width=8,
                foreground=FG_ACCENT, font=FONT_MONO_B,
                style="Card.TLabel"
            ).pack(side=tk.LEFT, padx=(0, 6), pady=4)

            axes = axis_map[tipo]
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
                row, text="×", width=2, command=_remove
            ).pack(side=tk.RIGHT, padx=4, pady=2)

    def _add_transform(self):
        tipo = self.var_tipo.get()
        try:
            vals = tuple(v.get() for v in self.entry_vars)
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
    def __init__(self, root, move_cb, rot_cb, zoom_cb, clip_strategy_cb=None):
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
 
        # zoom
        zoom_frame = ttk.Frame(self)
        zoom_frame.pack(side=tk.RIGHT, padx=30, anchor=tk.CENTER)
 
        ttk.Label(zoom_frame, text="Zoom", font=("Arial", 10, "bold")).pack(pady=(0, 2))
        ttk.Button(zoom_frame, text="- Z", width=14, command=lambda: zoom_cb('z')).pack(pady=2)
        ttk.Button(zoom_frame, text="+ X", width=14, command=lambda: zoom_cb('x')).pack(pady=2)
 
 
 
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
        self.btn_create.pack(side=tk.BOTTOM, fill=tk.X, padx=8, pady=(0, 8))

        self.displayFile = DisplayFilePanel(left, e, selectObj_cb)
        self.displayFile.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)


        self.navigation = NavigationPanel(bottom, moveCamera_cb, rotateCamera_cb, zoomCamera_cb, clipStrategy_cb)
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
