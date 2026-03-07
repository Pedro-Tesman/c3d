from Geometrics import *

class Malha():
    """ Fundamentalmente, uma lista de formas compondo o formato de um objeto """
    def __init__(self, formas:list[Forma3D]): 
        if type(formas) != list: raise TypeError()
        for forma in formas: 
            if type(formas) is Forma3D: 
                raise TypeError

        self.__formas = formas

    @property
    def formas(self):
        return self.__formas
