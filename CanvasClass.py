import tkinter as tk
from Geometrics import *
from Basics import *
from typing import *

class Canvas(tk.Canvas):
    def __init__(self, app) -> None:
        super().__init__(app,width=500,height=500)
        self.pack()

    def drawn(self, formas:list[Forma2D]):
        if type(formas) != list: raise TypeError("Formas não é uma lista")

        for forma in formas:
            positions = []
            for ponto in forma.allPontos:
                positions.append((1-ponto.x)*500)
                positions.append((1-ponto.y)*500)
            
            if type(forma) == Linha2D: 
                self.create_line(*positions)
            elif type(forma) == Polígono2D:
                self.create_polygon(*positions)
