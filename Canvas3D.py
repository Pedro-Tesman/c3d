from CanvasClass import *
from Objetos import *

class Canvas3D():
    def __init__(self, c, e, r):
        self.c = c
        self.e = e
        self.r = r

        for o in objetos:
            self.e.addObjeto(o)

    def draw(self):
        formas, owners = self.r.worldToScreenRender()
        self.c.drawn(formas, owners)
