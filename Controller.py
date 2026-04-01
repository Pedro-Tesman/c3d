from Interface import CreationWindow, Transformacao
from Geometrics import *
from Objeto import *
from Malha import *
from Style import *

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
            self._on_canvas_click,
            self._on_remove_obj
        )

        self.c = self.ui.canvas
        self.c3d = Canvas3D(self.c, self.e, self.r)

        self.setup_bindings()

        self.refresh()

    def setup_bindings(self):
        for key in "wasdqe":
            self.root.bind_all(f"{key}", func=self.moveCamera)

        for key in "ijkluo":
            self.root.bind_all(f"{key}", func=self.rotateCamera)

        for key in "zx":
            self.root.bind_all(f"{key}", func=self.zoomCamera)

    def nextFrame(self):
        self.c.delete(*self.c.find_all())
        if not self.r.worldToScreenRender():
            print("Nenhum objeto no campo de visão")
            return
        self.c.draw(self.r.worldToScreenRender())

    def moveCamera(self, arg):
        char = arg if isinstance(arg, str) else arg.char
        if char == 'w':
            self.r.pos += Ponto3D(0,0,0.1)
            self.r.moveFrente()
        if char == 'a':
            self.r.pos += Ponto3D(0.1,0,0)
        if char == 's':
            self.r.pos += Ponto3D(0,0,-0.1)
        if char == 'd':
            self.r.pos += Ponto3D(-0.1,0,0)
        if char == 'q':
            self.r.pos += Ponto3D(0,-0.1,0)
        if char == 'e':
            self.r.pos += Ponto3D(0,0.1,0)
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
        self.ui.properties.set_obj(obj)

    def _on_apply_changes(self, obj, label, pos, rot, esc):
        obj.label = label
        obj.posicao = Ponto3D(*pos)
        obj.rotacao = Ponto3D(*rot)
        obj.escala = Ponto3D(*esc)

        self.refresh()

    def _on_canvas_click(self, event):
        creationWindow = CreationWindow(self.root, self.e, self._on_new_obj)
        #transformacao = Transformacao(self.root, self.e, self._on_new_obj)
        
        apply_theme(creationWindow)
        #apply_theme(transformacao)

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

    def _on_remove_obj(self, obj):
        self.e.removeObjeto(obj)
        self.refresh()

    def refresh(self):
        self.nextFrame()
        self.ui.displayFile.refresh()
