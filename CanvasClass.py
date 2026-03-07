import tkinter as tk
from Geometrics import *
from Basics import *
from typing import *
import copy

class Malha():
    def __init__(self, formas:list[Forma3D]): 
        if type(formas) != list: raise TypeError()
        for forma in formas: 
            if type(formas) is Forma3D: 
                raise TypeError

        self.__formas = formas

    @property
    def formas(self):
        return self.__formas

class Objeto():
    def __init__(self, malha:Malha, posicao:Ponto3D, rotacao:Ponto3D, escala:Ponto3D):
        if type(malha) != Malha: raise TypeError()
        if type(posicao) != Ponto3D: raise TypeError()
        if type(rotacao) != Ponto3D: raise TypeError()
        if type(escala) != Ponto3D: raise TypeError()

        self.__malha = malha
        self.__posicao = posicao
        self.__rotacao = rotacao
        self.__escala = escala

    @property
    def malha(self):
        nmalha = Malha([])

        for forma in self.__malha.formas:
            forma_ = copy.deepcopy(forma)

            for vertice in forma_.allPontos:
                vertice_rotacionado = self.rotacionar_ponto(vertice, self.rotacao)

                vertice_escalado = vertice_rotacionado * self.escala
 
                nvertice = self.posicao + vertice_escalado

                vertice.x, vertice.y, vertice.z = (nvertice.x, nvertice.y, nvertice.z)

            nmalha.formas.append(forma_)

        return nmalha

    def rotacionar_ponto(self, ponto, rotacao):
        """
        Recebe rotação em radianos
        """
        x, y, z = ponto.x, ponto.y, ponto.z
        rx, ry, rz = rotacao.x, rotacao.y, rotacao.z

        x, y = x * math.cos(rz) - y * math.sin(rz), \
               x * math.sin(rz) + y * math.cos(rz)

        x, z = x * math.cos(ry) + z * math.sin(ry), \
               -x * math.sin(ry) + z * math.cos(ry)

        y, z = y * math.cos(rx) - z * math.sin(rx), \
               y * math.sin(rx) + z * math.cos(rx)

        return Ponto3D(x, y, z)

    @malha.setter
    def malha(self, value):
        self.__malha = value

    @property
    def posicao(self):
        return self.__posicao
    @posicao.setter
    def posicao(self, value):
        self.__posicao = value

    @property
    def rotacao(self):
        return self.__rotacao
    @rotacao.setter
    def rotacao(self, value):
        self.__rotacao = value

    @property
    def escala(self):
        return self.__escala
    @escala.setter
    def escala(self, value):
        self.__escala = value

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

        for forma in formas:
            positions = []
            for ponto in forma.allPontos:
                positions.append((1-ponto.x)*500)
                positions.append((1-ponto.y)*500)
            
            if type(forma) == Linha2D: 
                self.create_line(*positions)
            elif type(forma) == Polígono2D:
                self.create_polygon(*positions)

class Espaço():
    def __init__(self):
        self.__objetos = []

    def addObjeto(self, obj:Objeto):
        if type(obj) != Objeto: raise TypeError("'obj' não é do tipo Objeto")

        self.__objetos.append(obj)

    @property
    def objetos(self) -> List[Objeto]:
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
        objetosVistos = []
        for object in self.esp.objetos:
            for forma in object.malha.formas:
                for vértice in forma.allPontos:
                    if Polígono3D.estáEmÁrea(self.view, vértice):
                        objetosVistos.append(object)
                        break

        formas2D = [] # lista de tupla (forma2D, distância), ordenada no final 
        for object in objetosVistos:
            for forma in object.malha.formas:
                if type(forma) == Polígono3D: poli = Polígono2D()
                elif type(forma) == Linha3D: poli = Linha2D()
                else: 
                    print(f"AVISO: tipo {type(forma)} desconhecido, ignorando")
                    continue

                for vértice in forma.allPontos:
                    posRelV = rel3(self.pos, self.dir.x,self.dir.y,self.dir.z, vértice)
                    posiçãoRel = Ponto2D((posRelV.x/self.viewAreaAtDimesion(posRelV.z)[0]+0.5), (posRelV.y/self.viewAreaAtDimesion(posRelV.z)[1]+0.5))
                    poli.allPontos.append(posiçãoRel)

                média = Ponto3D(0,0,0)
                for ponto in forma.allPontos:
                    média += ponto
                média = Ponto3D(média.x/len(forma.allPontos),média.y/len(forma.allPontos),média.z/len(forma.allPontos))

                formas2D.append((poli, média.distância(self.pos)))

        formas2D.sort(key=lambda tupla : tupla[1])

        return [obj[0] for obj in formas2D]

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
            distance = 0.000000000001 / distance

        return self.tmt*self.cdv*distance - (-self.tmt*self.cdv*distance), self.tmt*self.cdv*distance - (-self.tmt*self.cdv*distance)
