import tkinter as tk
from tkinter import ttk, colorchooser
from Geometrics import *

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
        self.btn_con = tk.Button(cores_frame, bg=self.var_con.get(), width=3, command=self._escolher_contorno)
        self.btn_con.pack(side=tk.LEFT, padx=5)

        self.lbl_enchimento = ttk.Label(cores_frame, text="Preenchimento:")
        self.lbl_enchimento.pack(side=tk.LEFT, padx=5)
        self.var_enc = tk.StringVar(value="black")
        self.btn_enc = tk.Button(cores_frame, bg=self.var_enc.get(), width=3, command=self._escolher_preenchimento)
        self.btn_enc.pack(side=tk.LEFT, padx=5)

        # FORMATO DO OBJETO
        tipo_frame = ttk.Frame(main_frame)
        tipo_frame.pack(fill=tk.X)

        self.lbl_tipo = ttk.Label(tipo_frame, text="Tipo:")
        self.lbl_tipo.pack(side=tk.LEFT, padx=5)

        self.var_tipo = tk.StringVar(value="Polígono")

        self.rbtn_linha = ttk.Radiobutton(tipo_frame, text="Linha", variable=self.var_tipo, value="Linha")
        self.rbtn_linha.pack(side=tk.LEFT, padx=5)

        self.rbtn_polig = ttk.Radiobutton(tipo_frame, text="Polígono", variable=self.var_tipo, value="Polígono")
        self.rbtn_polig.pack(side=tk.LEFT, padx=5)
    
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

        self.canvas = tk.Canvas(self.pontos_frame, highlightthickness=0, width=100, height=100)
        self.scroll = ttk.Scrollbar(self.pontos_frame, orient="vertical", command=self.canvas.yview)

        self.pontos_innerFrame = ttk.Frame(self.canvas)

        self.pontos_innerFrame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.create_window((0, 0), window=self.pontos_innerFrame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scroll.set)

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

class NavigationPanel(ttk.Frame):
    """ Painel de navegação """
    def __init__(self, root, move_cb, rot_cb):
        super().__init__(root, width=220, relief=tk.SUNKEN, borderwidth=1)

        self.label = ttk.Label(self, text="Navegação", font=("Arial", 10, "bold"))
        self.label.pack(anchor=tk.W, padx=5, pady=5)

        ctrl_frame = ttk.Frame(self)
        ctrl_frame.pack(expand=True)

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
        



class HierarchyPanel(ttk.Frame):
    """ Classe que lista todos os objetos em cena """
    def __init__(self, root, e, select_cb):
        super().__init__(root, width=200, relief=tk.SUNKEN, borderwidth=1)
        self.pack_propagate(False)

        self.e = e
        self.select_cb = select_cb

        self.label = ttk.Label(self, text="Hierarquia", font=("Arial", 10, "bold"))
        self.label.pack(anchor=tk.W, padx=5, pady=5)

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

        self.btn_apply = ttk.Button(self, text="Aplicar transformação", command=self._apply_changes, state=tk.DISABLED)
        self.btn_apply.pack(fill=tk.X, padx=5, pady=(7, 0))
      
        self.btn_del = ttk.Button(self, text="Deletar objeto", command=self._remove_obj, state=tk.DISABLED)
        self.btn_del.pack(fill=tk.X, padx=5, pady=(7, 0))

    def _create_vector_input(self, label_text, n=None, vx=None, vy=None, vz=None):
        frame = ttk.LabelFrame(self, text=label_text)
        frame.pack(fill=tk.X, padx=5, pady=2)

        if n:
            ttk.Label(frame).grid(row=0, column=0, padx=(2,0))
            ttk.Entry(frame, textvariable=self.vars[n], width=25).grid(row=0, column=1, padx=2, pady=2)

        if vx:
            ttk.Label(frame, text="X:").grid(row=0, column=2, padx=(2,0))
            ttk.Entry(frame, textvariable=self.vars[vx], width=5).grid(row=0, column=3, padx=2, pady=2)

        if vy:
            ttk.Label(frame, text="Y:").grid(row=0, column=4, padx=(2,0))
            ttk.Entry(frame, textvariable=self.vars[vy], width=5).grid(row=0, column=5, padx=2, pady=2)

        if vz:
            ttk.Label(frame, text="Z:").grid(row=0, column=6, padx=(2,0))
            ttk.Entry(frame, textvariable=self.vars[vz], width=5).grid(row=0, column=7, padx=2, pady=2)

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
                moveCamera_cb, 
                rotateCamera_cb, 
                selectObj_cb, 
                applyChanges_cb,
                canvasClick_cb,
                removeObj_cb
                ):
        
        super().__init__(root)
        self.pack_propagate(False)

        self.e = e

        self.pack(fill=tk.BOTH, expand=True)

        # esquerda
        self.hierarchy = HierarchyPanel(self, e, selectObj_cb)
        self.hierarchy.pack(side=tk.LEFT, fill=tk.Y)

        # direita
        self.properties = PropertyPanel(self, applyChanges_cb, removeObj_cb)
        self.properties.pack(side=tk.RIGHT, fill=tk.Y)

        # baixo
        self.navigation = NavigationPanel(self, moveCamera_cb, rotateCamera_cb)
        self.navigation.pack(side=tk.BOTTOM, fill=tk.X)

        # centro
        self.canvasFrame = ttk.Frame(self)
        self.canvasFrame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        self.canvas = Canvas(self.canvasFrame)
        self.canvas.bind("<Button-3>", canvasClick_cb)
