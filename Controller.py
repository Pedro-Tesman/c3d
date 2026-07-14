from Interface import CreationWindow, SuperficieWindow, Transformacao
from Geometrics import *
from Objeto import *
from Malha import *
from Style import *
from ClipStrategy import CohenSutherland, LiangBarsky

class EngineController:
    """ Interface entre o front-end e back-end da Engine """
    def __init__(self, root, e, r, Ui, Canvas, Canvas3D):
        self.root = root
        self.e = e
        self.r = r
        
        self.ui = Ui(
            self.root,
            Canvas,
            e,
            self.refresh,
            self.moveCamera,
            self.rotateCamera,
            self.zoomCamera,
            self._on_select_obj,
            self._on_apply_changes,
            self._on_create_obj_btn,
            self._on_remove_obj,
            self._on_open_queue,
            self._on_clip_strategy_change,
            self._on_projection_mode_change,
            self._on_create_superficie_btn,
        )

        self.c = self.ui.canvas
        self.c3d = Canvas3D(self.c, self.e, self.r)

        # Estado do mouse pannin
        self._panning = False
        self._pan_last_x = 0
        self._pan_last_y = 0
        self._orbiting = False
        self._orbit_last_x = 0
        self._orbit_last_y = 0

        self.setup_bindings()

        self.refresh()

    def setup_bindings(self):
        for key in "wasdqe":
            self.root.bind_all(f"{key}", func=self.moveCamera)

        for key in "ijkluo":
            self.root.bind_all(f"{key}", func=self.rotateCamera)

        for key in "zx":
            self.root.bind_all(f"{key}", func=self.zoomCamera)

        # Click esquerdo no canvas: seleção de objeto
        self.c.bind("<Button-1>", self._on_canvas_left_click)

        # Shift + Click esquerdo: iniciar panning do mouse
        self.c.bind("<Shift-Button-1>", self._on_pan_start)
        self.c.bind("<Shift-B1-Motion>", self._on_pan_motion)
        self.c.bind("<ButtonRelease-1>", self._on_pan_end)

        # Scroll do mouse: zoom centrado no cursor
        self.c.bind("<Button-4>", self._on_scroll_zoom)    # Linux scroll up
        self.c.bind("<Button-5>", self._on_scroll_zoom)    # Linux scroll down
        self.c.bind("<MouseWheel>", self._on_scroll_zoom)  # Windows/macOS

        # Shift + Scroll do mouse: alterar cdv
        self.c.bind("<Shift-Button-4>", self._on_shift_scroll_cdv)
        self.c.bind("<Shift-Button-5>", self._on_shift_scroll_cdv)
        self.c.bind("<Shift-MouseWheel>", self._on_shift_scroll_cdv)

        # Shift + Click direito: orbit (rotação da câmera pelo mouse)
        self.c.bind("<Shift-Button-3>", self._on_orbit_start)
        self.c.bind("<Shift-B3-Motion>", self._on_orbit_motion)
        self.c.bind("<ButtonRelease-3>", self._on_orbit_end)

    def nextFrame(self):
        self.c.delete(*self.c.find_all())
        formas, normas, owners, relpos, pos = self.r.worldToScreenRender()
        self.c.drawn(formas, normas, owners, relpos, pos)
        if not formas:
            print("Nenhum objeto no campo de visão")

    def moveCamera(self, arg):
        char = arg if isinstance(arg, str) else arg.char
        self.r.mover(char)
        self.nextFrame()

    def rotateCamera(self, arg):
        char = arg if isinstance(arg, str) else arg.char
        if char == 'i':
            self.r.rot += Ponto3D(0.1,0,0)
        if char == 'j':
            self.r.rot += Ponto3D(0,-0.1,0)
        if char == 'k':
            self.r.rot += Ponto3D(-0.1,0,0)
        if char == 'l':
            self.r.rot += Ponto3D(0,0.1,0)
        if char == 'u':
            self.r.rot += Ponto3D(0,0,-0.1)
        if char == 'o':
            self.r.rot += Ponto3D(0,0,0.1)
        self.nextFrame()   

    def zoomCamera(self, arg):
        char = arg if isinstance(arg, str) else arg.char
        if char == 'z':
            self.r.cdv = min(50, self.r.cdv * 1.1)
        if char == 'x':
            self.r.cdv = max(0.02, self.r.cdv / 1.1)
        self.nextFrame()

    # callbacks
    def _on_select_obj(self, obj):
        self.c.selected_obj = obj
        self.ui.properties.set_obj(obj)
        self.nextFrame()

    def _on_canvas_left_click(self, event):
        """Seleciona objeto clicado no canvas (click esquerdo)."""
        # Ignora se shift está pressionado (panning)
        if event.state & 0x1:  # Shift mask
            return

        obj = self.c.hit_test(event.x, event.y)
        if obj is not None:
            self.c.selected_obj = obj
            self.ui.properties.set_obj(obj)
            # Seleciona no display file também
            for i, o in enumerate(self.e.objetos):
                if o is obj:
                    self.ui.displayFile.tree.selection_set(str(i))
                    break
            self.nextFrame()
        else:
            # Clicou no vazio: desseleciona
            self.c.selected_obj = None
            self.nextFrame()

    def _on_apply_changes(self, obj, label, pos, rot, esc):
        obj.label = label
        obj.posicao = Ponto3D(*pos)
        obj.rotacao = Ponto3D(*rot)
        obj.escala = Ponto3D(*esc)

        self.refresh()

    def _on_create_obj_btn(self):
        """Botão 'Criar objeto': abre janela de criação."""
        creationWindow = CreationWindow(self.root, self.e, self._on_new_obj)
        apply_theme(creationWindow)

    def _on_create_superficie_btn(self):
        """Botão 'Criar superfície': abre janela de criação de superfície."""
        win = SuperficieWindow(self.root, self.e, self._on_new_superficie)
        apply_theme(win)

    def _on_new_obj(self, label, pos, rot, esc, pontos, cor_con, cor_enc, tipo):
        qtd_pontos = len(pontos)
        if qtd_pontos == 1:
            pontos[0].contorno = cor_con
            malha = Malha([pontos[0]])
        elif qtd_pontos == 2:
            malha = Malha([Linha3D(*pontos, contorno=cor_con)])
        else:
            if tipo == "Linha":
                malha = Malha([Linha3D(*pontos, contorno=cor_con)])
            elif tipo == "Polígono":
                malha = Malha([Polígono3D(*pontos, contorno=cor_con, enchimento=cor_enc)])
            elif tipo == "Bezier":
                if qtd_pontos == 3:
                    pontos.insert(1, pontos[1])
                malha = Malha([Bezier3D(*pontos, contorno=cor_con, gpoints=20)])
            elif tipo == "BSpline":
                if qtd_pontos == 3:
                    pontos.insert(1, pontos[1])
                malha = Malha([BSpline3D(*pontos, contorno=cor_con, gpoints=20)])

        obj = Objeto(malha, Ponto3D(*pos), Ponto3D(*rot), Ponto3D(*esc), label=label)

        self.e.addObjeto(obj)
        self.refresh()

    def _on_new_superficie(self, nome, tipo, gpoints, retalhos, cor_con, cor_enc):
        """Cria um objeto de superfície com os retalhos fornecidos."""
        if tipo == "Bezier":
            sup = SBezier3D(*retalhos, gpoints=gpoints,
                            contorno=cor_con, enchimento=cor_enc)
        else:  # BSpline
            sup = SBSpline3D(*retalhos, gpoints=gpoints,
                             contorno=cor_con, enchimento=cor_enc)

        obj = Objeto(sup, Ponto3D.zero(), Ponto3D.zero(), Ponto3D.one(), label=nome)
        self.e.addObjeto(obj)
        self.refresh()

    def _on_remove_obj(self, obj):
        if self.c.selected_obj is obj:
            self.c.selected_obj = None
        self.e.removeObjeto(obj)
        self.refresh()

    def _on_open_queue(self, obj):
        transf_window = Transformacao(self.root, obj, self._on_apply_queue)
        apply_theme(transf_window)

    def _on_apply_queue(self, obj, fila):
        obj.apply_changes(fila)
        
        self.ui.properties.set_obj(obj)

        self.refresh()

    def _on_clip_strategy_change(self, strategy: str):
        pmin = -Ponto2D.one()
        pmax =  Ponto2D.one()
        if strategy == "Cohen-Sutherland":
            self.r.clipStrategyReta = CohenSutherland(pmin, pmax)
        elif strategy == "Liang-Barsky":
            self.r.clipStrategyReta = LiangBarsky(pmin, pmax)
        self.refresh()

    def _on_projection_mode_change(self, mode: str):
        """Alterna entre projeção perspectiva e paralela ortogonal."""
        self.r.projection_mode = mode
        self.refresh()

    # == Mouse Panning (Shift + Click Esquerdo) =====
    def _on_pan_start(self, event):
        self._panning = True
        self._pan_last_x = event.x
        self._pan_last_y = event.y

    def _on_pan_motion(self, event):
        if not self._panning:
            return

        dx = event.x - self._pan_last_x
        dy = event.y - self._pan_last_y
        self._pan_last_x = event.x
        self._pan_last_y = event.y

        # Sensibilidade do panning
        sens = 0.015

        # Move lateralmente (eixo right da câmera)
        right = self.r.direction_right()
        self.r.pos = self.r.pos + right * (-dx * sens)

        # Move verticalmente (eixo up da câmera)
        up = self.r.direction_up()
        self.r.pos = self.r.pos + up * (dy * sens)

        self.nextFrame()

    def _on_pan_end(self, event):
        self._panning = False

    # == Scroll Zoom (centrado no cursor) =====
    def _on_scroll_zoom(self, event):
        """Dolly-zoom: move a câmera em direção ao ponto sob o cursor."""
        from CanvasClass import VIEWPORT_MARGIN as m

        # Direção do scroll
        if event.num == 4 or (hasattr(event, 'delta') and event.delta > 0):
            step = 0.5   # scroll up = zoom in
        else:
            step = -0.5  # scroll down = zoom out

        # Cursor -> viewport (0…1) -> PPC (-1…1)
        w, h = self.c.width, self.c.height
        vp_x = 1.0 - (event.x - m) / (w - 2 * m)
        vp_y = 1.0 - (event.y - m) / (h - 2 * m)
        ppc_x = vp_x * 2 - 1
        ppc_y = vp_y * 2 - 1

        # Direção no espaço da câmera (profundidade unitária)
        half_fov = self.r.tmt * self.r.cdv * 0.5
        cam_dir = Ponto3D(ppc_x * half_fov, ppc_y * half_fov, 1)

        # Normaliza
        mag = (cam_dir.x**2 + cam_dir.y**2 + cam_dir.z**2) ** 0.5
        cam_dir = cam_dir * (1.0 / mag)

        # Converte para espaço do mundo (rotação inversa da câmera)
        world_dir = rel3(cam_dir, Ponto3D(-self.r.rot.x, -self.r.rot.y, -self.r.rot.z))

        # Move a câmera ao longo do raio
        self.r.pos = self.r.pos + world_dir * step
        self.nextFrame()

    # == Shift + Scroll Zoom (alterar CDV) =====
    def _on_shift_scroll_cdv(self, event):
        """Altera o campo de visão (cdv) com Shift+Scroll."""
        if event.num == 4 or (hasattr(event, 'delta') and event.delta > 0):
            # Scroll up -> Zoom in -> Diminuir cdv (teleobjetiva)
            self.r.cdv = max(0.02, self.r.cdv / 1.1)
        else:
            # Scroll down -> Zoom out -> Aumentar cdv (grande angular)
            self.r.cdv = min(50, self.r.cdv * 1.1)
        self.nextFrame()

    # == Mouse Orbit (Shift + Click Direito) =====
    def _on_orbit_start(self, event):
        self._orbiting = True
        self._orbit_last_x = event.x
        self._orbit_last_y = event.y

    def _on_orbit_motion(self, event):
        if not self._orbiting:
            return

        dx = event.x - self._orbit_last_x
        dy = event.y - self._orbit_last_y
        self._orbit_last_x = event.x
        self._orbit_last_y = event.y

        # Sensibilidade da rotação
        sens = 0.002

        # Horizontal -> rotação em Y, Vertical -> rotação em X
        self.r.rot = self.r.rot + Ponto3D(-dy * sens, dx * sens, 0)
        self.nextFrame()

    def _on_orbit_end(self, event):
        self._orbiting = False

    def refresh(self):
        self.nextFrame()
        self.ui.displayFile.refresh()
