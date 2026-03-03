import tkinter as tk
from Geometrics import *
from Basics import *
from typing import *

class Canvas(tk.Canvas):
    def __init__(self, app) -> None:
        super().__init__(app,width=500,height=500)
        self.pack()

    @overload
    def drawn(self, linha:Linha2D, color): ...
    @overload
    def drawn(self, poli:list[Polígono2D]): ...
    def drawn(self, formas:list[Union[Linha2D,Polígono2D]]):
        if type(formas) != list: raise TypeError("Formas não é uma lista")

        orders = []
        for forma in formas:
            for order in forma.renderOrders:
                orders.append((formas.index(forma), order))
        orders.sort(key=lambda a:a[1].distance, reverse=True)

        for order in orders:
            positions = []
            for pointIndex in order[1].pontos:
                if order[1].inColor == 'blue': print((1-formas[order[0]].allPontos[pointIndex].x)*500, (1-formas[order[0]].allPontos[pointIndex].y)*500)
                positions.append((1-formas[order[0]].allPontos[pointIndex].x)*500)
                positions.append((1-formas[order[0]].allPontos[pointIndex].y)*500)
            self.create_polygon(*positions, fill=order[1].inColor, outline=order[1].outColor)
            if order[1].inColor == 'blue': print("\n")

        # for forma in formas: 
        #     if type(forma) == Linha2D: 
        #         positions = []
        #         for pos in forma.allPontos:
        #             positions.append(pos.x*500)
        #             positions.append(pos.y*500)
        #         self.create_line(*positions, fill='red')
        #     elif type(forma) == Polígono2D:
        #         positions = []
        #         for pointIndex in forma.pontos:
        #             positions.append((1-forma.allPontos[pointIndex].x)*500)
        #             positions.append((1-forma.allPontos[pointIndex].y)*500)
        #         self.create_polygon(*positions, fill=forma.inColor, outline=forma.outColor)
        #     else: raise TypeError("Argumento forma espera Linha2D ou Polígono2D")

class Espaço():
    def __init__(self):
        self.__objetos = []

    def addForma(self, forma:Forma3D):
        self.__objetos.append(forma)

    @property
    def objetos(self) -> List[Forma3D]:
        return self.__objetos

class Receptor():
    def __init__(self, pos:Ponto3D, dir:Ponto3D, esp:Espaço, cdv:float, ddv:float, tmt:float=0.5):
        if type(pos) != Ponto3D: raise TypeError()
        if type(dir) != Ponto3D: raise TypeError()
        if type(esp) != Espaço: raise TypeError()
        if type(cdv) != float and type(cdv) != int: raise TypeError()
        if type(ddv) != float and type(ddv) != int: raise TypeError()
        if type(tmt) != float and type(tmt) != int: raise TypeError()

        self.__pos = pos
        self.__dir = dir
        self.__esp = esp
        self.__cdv = cdv
        self.__ddv = ddv
        self.__tmt = tmt

    def worldToScreenRender(self):
        global tmt
        objectsPerçues = []
        for object in self.esp.objetos:
            for vértice in object.allPontos:
                if Polígono3D.estáEmÁrea(self.view, vértice):
                    objectsPerçues.append(object)
                    break
        objects2D = []
        for object in objectsPerçues:
            poli = Polígono2D()
            objects2D.append(poli)
            for vértice in object.allPontos:
                posRelV = rel3(self.pos, self.dir.x,self.dir.y,self.dir.z, vértice)
                print(posRelV)
                posiçãoRel = Ponto2D((posRelV.x/self.viewAreaAtDimesion(posRelV.z)[0]+0.5), (posRelV.y/self.viewAreaAtDimesion(posRelV.z)[1]+0.5))
                poli.vértices.append(posiçãoRel)

            for order in object.renderOrders:
                média = Ponto3D(0,0,0)
                for index in order.pontos:
                    média += object.allPontos[index]
                média = Ponto3D(média.x/len(order.pontos),média.y/len(order.pontos),média.z/len(order.pontos))
                order.distance = média.distância(self.pos)

            poli.renderOrders = object.renderOrders
        print("____________________\n")
        return objects2D

    @property
    def pos(self):
        return self.__pos
    @pos.setter
    def pos(self, value):
        self.__pos = value

    @property
    def dir(self):
        return self.__dir
    @dir.setter
    def dir(self, value):
        self.__dir = value

    @property
    def esp(self):
        return self.__esp
    @esp.setter
    def esp(self, value):
        self.__esp = value

    @property
    def cdv(self):
        return self.__cdv
    @cdv.setter
    def cdv(self, value):
        self.__cdv = value

    @property
    def ddv(self):
        return self.__ddv
    @ddv.setter
    def ddv(self, value):
        self.__ddv = value

    @property
    def tmt(self):
        return self.__tmt
    @tmt.setter
    def tmt(self, value):
        self.__tmt = value

    @property
    def view(self):
        rectXm = self.pos.x-self.tmt
        rectXM = self.pos.x+self.tmt
        rectYm = self.pos.y-self.tmt
        rectYM = self.pos.y+self.tmt
        rectZm = self.pos.z
        rectZM = self.pos.z

        rectXm_= self.pos.x-self.tmt*self.cdv*self.ddv
        rectXM_= self.pos.x+self.tmt*self.cdv*self.ddv
        rectYm_= self.pos.y-self.tmt*self.cdv*self.ddv
        rectYM_= self.pos.y+self.tmt*self.cdv*self.ddv
        rectZm_= self.pos.z+self.ddv
        rectZM_= self.pos.z+self.ddv

        return Polígono3D(
            Ponto3D((rectXm), (rectYm), (rectZm )),
            Ponto3D((rectXm), (rectYM), (rectZm )),
            Ponto3D((rectXM), (rectYM), (rectZM )),
            Ponto3D((rectXM), (rectYm), (rectZM )),

            Ponto3D((rectXm_), (rectYm_), (rectZm_)),
            Ponto3D((rectXm_), (rectYM_), (rectZm_)),
            Ponto3D((rectXM_), (rectYM_), (rectZM_)),
            Ponto3D((rectXM_), (rectYm_), (rectZM_)),
            )

    def viewAreaAtDimesion(self, distance):
        """Retorna width e height, in order"""
        if distance < 0:
            distance = math.copysign(distance,1)
            distance = 0.0000000001 / distance

        return self.tmt*self.cdv*distance - (-self.tmt*self.cdv*distance), self.tmt*self.cdv*distance - (-self.tmt*self.cdv*distance)