from Objeto import *

class Espaço():
    """ Classe que mantém todos os objetos da cena """
    def __init__(self):
        self.__objetos = []

    def addObjeto(self, obj:Objeto):
        if type(obj) != Objeto: raise TypeError("'obj' não é do tipo Objeto")

        self.__objetos.append(obj)

    def removeObjeto(self, obj:Objeto):
        if type(obj) != Objeto: raise TypeError("'obj' não é do tipo Objeto")
        
        self.__objetos.remove(obj)
    
    def removeAll(self):
        self.__objetos = []

    @property
    def objetos(self) -> List[Objeto]:
        return self.__objetos
