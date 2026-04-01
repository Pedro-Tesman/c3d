
import tkinter as tk
from Geometrics import *
from Basics import *
from typing import *

class Canvas(tk.Canvas):
    """ Classe que representa a janela do programa """
    def __init__(self, app, bg=None, highlightthickness=None, width=700,height=700) -> None:
        super().__init__(app,width=width,height=height, bg=bg, highlightthickness=highlightthickness)
        self.__width = width
        self.__height = height

        self.pack()

    def draw(self, formas:list[Forma2D]):
        if type(formas) != list: raise TypeError("Formas não é uma lista")

        for forma in formas:
            positions = []
            for ponto in forma.allPontos:
                positions.append((1-ponto.x)*self.width)
                positions.append((1-ponto.y)*self.height)

            if isinstance(forma, Ponto2D):
                self.create_oval(positions[0]-1, positions[1]-1, positions[0]+1, positions[1]+1, outline=forma.contorno)
            if isinstance(forma, Linha2D):
                self.create_line(*positions, fill=forma.contorno, width=forma.grossura_linha)
            elif isinstance(forma, Polígono2D):
                self.create_polygon(*positions, outline=forma.contorno, fill=forma.enchimento, width=forma.grossura_linha)

    @property
    def width(self): return self.__width
    @property
    def height(self): return self.__height

