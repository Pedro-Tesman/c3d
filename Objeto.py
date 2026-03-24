import copy
from Malha import *

class Objeto():
    """ Um objeto da cena. É composto basicamente de uma malha, isto é, um conjunto
        de formas3D, e um conjunto de transformadas a serem aplicadas nessa malha a fim
        de modificar sua aparência na cena. 
    """
    def __init__(self, malha:Malha, posicao:Ponto3D, rotacao:Ponto3D, escala:Ponto3D, label:str="Label"):
        #if isinstance(malha, Malha) or type(Malha) != None: raise TypeError()
        if type(posicao) != Ponto3D != None: raise TypeError()
        if type(rotacao) != Ponto3D != None: raise TypeError()
        if type(escala) != Ponto3D != None: raise TypeError()
        if type(label) != str != None: raise TypeError()

        self.__malha = malha
        self.__posicao = posicao
        self.__rotacao = rotacao
        self.__escala = escala
        self.__label = label

    @property
    def malha(self):
        """ Retorna a malha já transformada """
        nmalha = Malha([])

        for forma in self.__malha.formas:
            forma_ = copy.deepcopy(forma)

            for vertice in forma_.allPontosR:
                vertice_rotacionado = rel3(vertice, self.rotacao)

                vertice_escalado = vertice_rotacionado * self.escala
 
                nvertice = self.posicao + vertice_escalado

                vertice.x, vertice.y, vertice.z = (nvertice.x, nvertice.y, nvertice.z)

            nmalha.formas.append(forma_)

        return nmalha

    @malha.setter
    def malha(self, value):
        self.__malha = value

    @property
    def malhaPura(self):
        """ Retorna a malha sem transformações """
        return self.__malha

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

    @property
    def label(self):
        return self.__label
    @label.setter
    def label(self, value):
        self.__label = value
