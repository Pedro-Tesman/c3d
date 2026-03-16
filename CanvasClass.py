import tkinter as tk
from Geometrics import *
from Basics import *
from typing import *

class Canvas(tk.Canvas):
    """ Classe que representa a janela do programa """
    def __init__(self, app, width=700,height=700) -> None:
        super().__init__(app,width=width,height=height)
        self.__width = width
        self.__height = height

        self.pack()

    def drawn(self, formas:list[Forma2D]):
        if type(formas) != list: raise TypeError("Formas não é uma lista")

        for forma in formas:
            positions = []
            for ponto in forma.allPontos:
                positions.append((1-ponto.x)*self.width)
                positions.append((1-ponto.y)*self.height)

            if isinstance(forma, Ponto2D):
                    self.create_oval(positions[0]-1, positions[1]-1, positions[0]+1, positions[1]+1, outline=forma.contorno)
            if isinstance(forma, Linha2D):
                self.create_line(*positions, outline=forma.contorno)
            elif isinstance(forma, Polígono2D):
            if type(forma) == Linha2D:
                self.create_line(*positions, fill=forma.contorno)
            elif type(forma) == Polígono2D:
                self.create_polygon(*positions, outline=forma.contorno, fill=forma.enchimento)

        self.create_line((1,1), (self.width, 1), (self.width, self.height), (1, self.height), (1,1))

    @property
    def width(self): return self.__width
    @property
    def height(self): return self.__height
