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
        self.geometry("320x520")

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

        # FORMATO DO OBJETO
        tipo_frame = ttk.Frame(main_frame, width=50)
        tipo_frame.pack(fill = tk.X)

        self.lbl_tipo = ttk.Label(tipo_frame, text="Tipo:")
        self.lbl_tipo.pack(side=tk.LEFT, padx=5)

        self.var_tipo = tk.StringVar(value="Polígono")

        self.rbtn_linha = ttk.Radiobutton(tipo_frame, text="Linha", variable=self.var_tipo, value="Linha")
        self.rbtn_linha.pack(side=tk.LEFT, padx=5)

        self.rbtn_polig = ttk.Radiobutton(tipo_frame, text="Polígono", variable=self.var_tipo, value="Polígono")
        self.rbtn_polig.pack(side=tk.LEFT, padx=5)
 
        self.rbtn_bezier = ttk.Radiobutton(tipo_frame, text="Bezier", variable=self.var_tipo, value="Bezier")
        self.rbtn_bezier.pack(side=tk.LEFT, padx=5)

        self.rbtn_bspline = ttk.Radiobutton(tipo_frame, text="BSpline", variable=self.var_tipo, value="BSpline")
        self.rbtn_bspline.pack(side=tk.LEFT, padx=5)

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

        self.canvas.bind_all("<MouseWheel>", self._on_mouse_wheel)
        self.canvas.bind_all("<Button-4>", self._on_mouse_wheel)
        self.canvas.bind_all("<Button-5>", self._on_mouse_wheel)

        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self.pontos = []
        self._add_ponto()
    
        # CANCELA / CONFIRMA
        self.btn_frame = ttk.Frame(self, height=10) 
        self.btn_frame.pack(fill=tk.BOTH, padx=15, pady=2)

        self.btn_cancel = ttk.Button(self.btn_frame, text=f"Cancelar", command=self.destroy, state=tk.NORMAL, width=15)
        self.btn_cancel.pack(side=tk.LEFT, fill=tk.X, padx=5, pady=5)

        self.btn_apply = ttk.Button(self.btn_frame, text=f"Criar objeto", command=self._create_obj, state=tk.NORMAL, width=15)
        self.btn_apply.pack(side=tk.RIGHT, fill=tk.X, padx=5, pady=5)
        
    def _on_mouse_wheel(self, event):
        if event.num == 5 or event.delta < 0:
            self.canvas.yview_scroll(1, "units")
        elif event.num == 4 or event.delta > 0:
            self.canvas.yview_scroll(-1, "units")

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

        cor_con = self.var_con.get()
        cor_enc = self.var_enc.get()

        tipo = self.var_tipo.get()

        self.add_cb(lbl, pos, rot, esc, pontos, cor_con, cor_enc, tipo)

        self.destroy()

class Transformacao(tk.Toplevel):
    """ Classe que representa a janela criada ao começar a transformação de um objeto"""
    def __init__(self, root, e, add_cb):
        super().__init__(root)
        self.title("Transformação")
        self.geometry("320x520")
    
        
        main_frame = ttk.Frame(self, padding='15')
        main_frame.pack(fill=tk.BOTH, expand=False)
    
        # NOME
        """
        "nome":  tk.StringVar(value="Sem objeto selecionado"),
        "pos.x": tk.DoubleVar(), "pos.y": tk.DoubleVar(), "pos.z": tk.DoubleVar(),
        "rot.x": tk.DoubleVar(), "rot.y": tk.DoubleVar(), "rot.z": tk.DoubleVar(),
        "esc.x": tk.DoubleVar(), "esc.y": tk.DoubleVar(), "esc.z": tk.DoubleVar()
        self._create_vector_input("Nome", n='nome')
        self._create_vector_input("Posição", vx='pos.x', vy='pos.y', vz='pos.z')
        self._create_vector_input("Rotação", vx='rot.x', vy='rot.y', vz='rot.z')
        self._create_vector_input("Escala",  vx='esc.x', vy='esc.y', vz='esc.z')
        """
        
        # PROPRIEDADES
        self.vars = {
            "pos.x": tk.DoubleVar(), "pos.y": tk.DoubleVar(), "pos.z": tk.DoubleVar(),
            "rot.x": tk.DoubleVar(), "rot.y": tk.DoubleVar(), "rot.z": tk.DoubleVar(),
            "esc.x": tk.DoubleVar(), "esc.y": tk.DoubleVar(), "esc.z": tk.DoubleVar()
        }

        # APLICA TRANSFORMAÇÕES
        self.btn_apply = ttk.Button(main_frame, text="Aplicar transformação", command=self._apply_changes)
        self.btn_apply.pack(fill=tk.X, padx=5, pady=(7, 0))
      
    def _create_vector_input(self, label_text, vx=None, vy=None, vz=None):
        frame = ttk.LabelFrame(self, text=label_text)
        frame.pack(fill=tk.X, padx=5, pady=2)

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
        pass


class NavigationPanel(ttk.Frame):
    """ Painel de navegação """
    def __init__(self, root, move_cb, rot_cb, zoom_cb):
        super().__init__(root, width=220, relief=tk.SUNKEN, borderwidth=1)

        self.label = ttk.Label(self, text="Navegação", font=("Arial", 10, "bold"))
        self.label.pack(anchor=tk.W, padx=5, pady=5)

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
        mov_frame = ttk.Frame(ctrl_frame, relief=tk.GROOVE, borderwidth=2)
        mov_frame.grid(row=1, column=1, padx=6, pady=6)

        ttk.Button(mov_frame, text="Q ▼", width=4, command=lambda: move_cb('q')).grid(row=0, column=0, padx=1, pady=1)
        ttk.Button(mov_frame, text="W 🡁", width=4, command=lambda: move_cb('w')).grid(row=0, column=1, padx=1, pady=1)
        ttk.Button(mov_frame, text="E ▲", width=4, command=lambda: move_cb('e')).grid(row=0, column=2, padx=1, pady=1)
        ttk.Button(mov_frame, text="A ◀", width=4, command=lambda: move_cb('a')).grid(row=1, column=0, padx=1, pady=1)
        ttk.Button(mov_frame, text="S 🡃", width=4, command=lambda: move_cb('s')).grid(row=1, column=1, padx=1, pady=1)
        ttk.Button(mov_frame, text="D ▶", width=4, command=lambda: move_cb('d')).grid(row=1, column=2, padx=1, pady=1)
        
       
class DisplayFilePanel(tk.Frame):
    """ Classe que lista todos os objetos em cena """
    def __init__(self, root, e, select_cb):
        super().__init__(root, width=200, bg=BG_PANEL)

        self.e = e
        self.select_cb = select_cb
        
        self._build()

    def _build(self):
        ttk.Label(self, text="Display File", font=("Arial", 10, "bold")).pack(anchor=tk.W, padx=5, pady=5)

        header = tk.Frame(self, bg=BG_PANEL)
        header.pack(fill=tk.X, padx=10)

        for text, w in [("Name", 12)]:
            tk.Label(
                    header, 
                    text=text, 
                    bg=BG_PANEL, 
                    fg=FG_DIM, 
                    font=FONT_MONO, 
                    width=w, 
                    anchor=tk.W
            ).pack(side=tk.LEFT, padx=6)

        tk.Frame(self, bg=FG_DIM, height=1).pack(fill=tk.X, padx=6, pady=2)

        self.tree = ttk.Treeview(self, show="tree")
        self.tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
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
    def __init__(self, root, apply_cb, remove_cb):
        super().__init__(root, width=200, relief=tk.SUNKEN, borderwidth=1)
        self.pack_propagate(False)

        self.apply_cb = apply_cb
        self.remove_cb = remove_cb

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
        self.btn_apply = ttk.Button(self, text="Aplicar transformação", command=self._apply_changes, state=tk.DISABLED)
        self.btn_apply.pack(fill=tk.X, padx=5, pady=(7, 0))
      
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

    def _remove_obj(self):
        self.btn_apply.configure(state=tk.DISABLED)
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

        self.btn_apply.configure(state=tk.NORMAL)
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
                canvasClick_cb,
                removeObj_cb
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

        self.properties = PropertyPanel(right, applyChanges_cb, removeObj_cb)
        self.properties.pack(fill=tk.Y, side=tk.RIGHT)
        self._sep(right)


        # centro
        center = ttk.Frame(self)
        center.pack(side=tk.TOP, fill=tk.X)

        self.canvas = Canvas(center, bg=BG_CANVAS, highlightthickness=0, height=800, width=800)
        self.canvas.bind("<Button-3>", canvasClick_cb)

        # baixo
        bottom = ttk.Frame(self, height=200)
        bottom.pack(side=tk.BOTTOM, fill=tk.X)
        bottom.pack_propagate(False)

        # modulos
        self._build_menu(e, refresh_cb)

        self.displayFile = DisplayFilePanel(left, e, selectObj_cb)
        self.displayFile.pack(side=tk.LEFT, fill=tk.Y)

        self.navigation = NavigationPanel(bottom, moveCamera_cb, rotateCamera_cb, zoomCamera_cb)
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
        file_menu.add_command(label="Limpar Cena", command=lambda: print("A implementar: Limpar Cena"))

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

    def _sep(self, root):
        ttk.Separator(root, orient="horizontal").pack(fill=tk.X, padx=6, pady=4)
