from Basics import *
from typing import *
from abc import *

class RenderOrder():
    def __init__(self, *pontos:int, distance:float=None, inColor:str='white', outColor:str='black'):
        for ponto in pontos:
            if type(ponto) != int:
                raise TypeError("Pontos contém elementos não int")
            if ponto < 0:
                raise TypeError("Pontos contém elementos menores que zero")

        if type(distance) != float and type(distance) != int and type(distance) != type(None): raise TypeError()
        if type(inColor) != str: raise TypeError()
        if type(outColor) != str: raise TypeError()

        self.__pontos = list(pontos)
        self.__distances = 0
        self.__inColor = inColor
        self.__outColor = outColor

    @property
    def pontos(self): return self.__pontos
    @pontos.setter
    def pontos(self, value:list):
        if type(value) != list: raise TypeError("Valor não é uma lista")
        for ponto in value:
            if type(ponto) != int:
                raise TypeError("Value contém elementos não int")
            if ponto < 0:
                raise TypeError("Value contém elementos menores que zero")
        self.__pontos = value

    @property
    def distance(self): return self.__distance
    @distance.setter
    def distance(self, value):
        if type(value) != float and type(value) != int: raise TypeError()
        self.__distance = value

    @property
    def inColor(self): return self.__inColor
    @inColor.setter
    def inColor(self, value:list):
        if type(value) != str: raise TypeError()
        self.__inColor = value

    @property
    def outColor(self): return self.__outColor
    @outColor.setter
    def outColor(self, value:list):
        if type(value) != str: raise TypeError()
        self.__outColor = value

###################################################################################

class Ponto2D():
    def __init__(self, x:float, y:float) -> None:
        if not (type(x) == float or type(x) == int):
            raise TypeError("x is not float nor int")
        if not (type(y) == float or type(y) == int):
            raise TypeError("y is not float nor int")

        self.__x = x
        self.__y = y

    def __str__(self) -> str:
        return f"x={self.x} y={self.y}"

    def __add__(self, value):
        if type(value) == Ponto2D:
            return Ponto2D(value.x + self.x, value.y + self.y)
        else: raise TypeError()

    def __sub__(self, value):
        if type(value) == Ponto2D:
            return Ponto2D(value.x - self.x, value.y - self.y)
        else: raise TypeError()

    def __truediv__(self, value):
        if type(value) == int or type(value) == float:
            return Ponto2D(self.x/value, self.y/value)
        elif type(value) == Ponto2D:
            return Ponto2D(self.x/value.x, self.y/value.y)
        else: raise TypeError()

    def __mul__(self, value):
        if type(value) == int or type(value) == float:
            return Ponto2D(self.x*value, self.y*value)
        elif type(value) == Ponto2D:
            return Ponto2D(self.x*value.x, self.y*value.y)
        else: raise TypeError()


    def __neg__(self): return Ponto2D(-self.x, -self.y)
    def __pos__(self): return Ponto2D(+self.x, +self.y)

    @property
    def x(self):
        return self.__x
    @x.setter
    def x(self, value):
        if not (type(value) == float or type(value) == int):
            raise TypeError("value is not float nor int")
        self.__x = value
    @property
    def y(self):
        return self.__y
    @y.setter
    def y(self, value):
        if not (type(value) == float or type(value) == int):
            raise TypeError("value is not float nor int")
        self.__y = value

class Forma2D(ABC):
    def __init__(self): ...

    @property
    @abstractmethod
    def allPontos() -> List[Ponto2D]: ...

class Linha2D(Forma2D):
    def __init__(self, *pontos:Ponto2D) -> None:
        for ponto in pontos:
            if type(ponto) != Ponto2D:
                raise TypeError("Argumento pontos espera apenas Ponto2Ds")

        self.__pontos = pontos

    @property
    def pontos(self) -> Ponto2D:
        return self.__pontos

    @property
    def allPontos(self) -> Ponto2D:
        return self.__pontos

class Polígono2D(Forma2D):
    def __init__(self, *pontos, renderOrders:list[RenderOrder]=None):
        for ponto in pontos: 
            if type(ponto) != Ponto2D: raise TypeError("pontos contém valores não-Ponto2Ds")
        
        if type(renderOrders) == list and renderOrders != None:
            for Order in renderOrders:
                if type(Order) != RenderOrder:
                    raise TypeError("RenderOrders contém elementos não RenderOrder")
        elif renderOrders != None:
            raise TypeError("RenderOrders não é iterável")

        self.__renderOrders = renderOrders
        self.__vértices = list(pontos)

    @staticmethod
    def estáEmÁrea(forma, ponto:Ponto2D):
        """ATENÇÃO: Apenas funciona com formas geométricas côncavas"""
        allX = []
        allY = []

        for vértice in forma.vértices:
            allX.append(vértice.x)
            allY.append(vértice.y)

        Xm = menor(*allX)
        Ym = menor(*allY)

        XM = maior(*allX)
        YM = maior(*allY)

        if ponto.x > Xm and ponto.x < XM and ponto.y > Ym and ponto.y < YM:
            return True
        else:
            return False

    @property
    def vértices(self) -> List[Ponto2D]:
        return self.__vértices

    @property
    def renderOrders(self):
        return self.__renderOrders
    @renderOrders.setter
    def renderOrders(self, value):
        if type(value) == list and value != None:
            for Order in value:
                if type(Order) != RenderOrder:
                    raise TypeError("RenderOrders contém elementos não RenderOrder")
        elif value != None:
            raise TypeError("RenderOrders não é iterável")

        self.__renderOrders = value
    @property
    def allPontos(self) -> List[Ponto2D]:
        return self.vértices

########################################################################################

class Ponto3D():
    def __init__(self, x:float, y:float, z:float) -> None:
        if not (type(x) == float or type(x) == int): raise TypeError("x is not float nor int")
        if not (type(y) == float or type(y) == int): raise TypeError("y is not float nor int")
        if not (type(z) == float or type(z) == int): raise TypeError("z is not float nor int")

        self.__x = x
        self.__y = y
        self.__z = z

    def __str__(self) -> str:
        return f"x={self.x} y={self.y} z={self.z}"

    def __add__(self, value):
        if type(value) == Ponto3D:
            return Ponto3D(value.x + self.x, value.y + self.y, value.z + self.z)
        else: raise ArithmeticError()

    def __sub__(self, value):
        if type(value) == Ponto3D:
            return Ponto3D(self.x-value.x, self.y-value.y, self.z-value.z)
        else: raise TypeError()


    def __mul__(self, value):
        if type(value) == int or type(value) == float:
            return Ponto3D(self.x*value, self.y*value, self.z*value)
        elif type(value) == Ponto3D:
            return Ponto3D(self.x*value.x, self.y*value.y, self.z*value.z)
        else: raise TypeError()

    def __div__(self, value):
        if type(value) == int or type(value) == float:
            return Ponto3D(self.x/value, self.y/value, self.z/value)
        else: raise TypeError()

    def distância(self, ponto:Self):
        return math.dist((self.x,self.y,self.z,),(ponto.x,ponto.y,ponto.z,))

    @property
    def x(self):
        return self.__x
    @x.setter
    def x(self, value):
        if not (type(value) == float or type(value) == int): raise TypeError("value is not float nor int")
        self.__x = value
    @property
    def y(self):
        return self.__y
    @y.setter
    def y(self, value):
        if not (type(value) == float or type(value) == int): raise TypeError("value is not float nor int")
        self.__y = value
    @property
    def z(self):
        return self.__z
    @z.setter
    def z(self, value):
        if not (type(value) == float or type(value) == int): raise TypeError("value is not float nor int")
        self.__z = value

class Forma3D(ABC):
    def __init__(self): ...

    @property
    @abstractmethod
    def allPontos() -> Ponto3D: ...

class Linha3D(Forma3D):    
    def __init__(self, *pontos:Ponto2D) -> None:
        for ponto in pontos:
            if type(ponto) != Ponto2D:
                raise TypeError("Argumento pontos espera apenas Ponto3Ds")
        self.__pontos = pontos

    @property
    def pontos(self) -> Ponto3D:
        return self.__pontos

    @property
    def allPontos(self) -> Ponto3D:
        return self.__pontos

class Polígono3D(Forma3D):
    def __init__(self, *pontos, renderOrders:list[RenderOrder]=None):
        for ponto in pontos: 
            if type(ponto) != Ponto3D: raise TypeError("pontos contém valores não-Ponto3Ds")
        if type(renderOrders) == list and renderOrders != None:
            for Order in renderOrders:
                if type(Order) != RenderOrder:
                    raise TypeError("RenderOrders contém elementos não RenderOrder")
        elif renderOrders != None:
            raise TypeError("RenderOrders não é Iterável")

        self.__renderOrders = renderOrders
        self.__vértices = list(pontos)

    @staticmethod
    def estáEmÁrea(forma, ponto:Ponto3D):
        """ATENÇÃO: Apenas funciona com formas geométricas côncavas"""
        allX = []
        allY = []
        allZ = []

        for vértice in forma.vértices:
            allX.append(vértice.x)
            allY.append(vértice.y)
            allZ.append(vértice.z)

        Xm = menor(*allX)
        Ym = menor(*allY)
        Zm = menor(*allZ)

        XM = maior(*allX)
        YM = maior(*allY)
        ZM = maior(*allZ)

        if ponto.x > Xm and ponto.x < XM and ponto.y > Ym and ponto.y < YM and ponto.z > Zm and ponto.z < ZM:
            return True
        else:
            return False

    @property
    def vértices(self) -> List[Ponto3D]:
        return self.__vértices

    @property
    def renderOrders(self) -> list[RenderOrder]:
        return self.__renderOrders

    @property
    def allPontos(self):
        return self.vértices

def rel2(pA, A, pB): 
    return Ponto2D((pB.x - pA.x) * (math.cos(A)) + (pB.y - pA.y) * (math.sin(A)), (pB.y - pA.y) * (math.cos(A)) - (pB.x - pA.x) * (math.sin(A)))

# x = Ponto2D(1, 1)
# y = Ponto2D(1, 1)

# print(rel2(x, math.pi*1/4, y))

def rel3(pA, A,B,C, pB): 
    return Ponto3D(
        (pB.x - pA.x) * (math.sin(A+(math.pi/2)-B)) - (pB.y - pA.y) * (math.sin(B-A)), # \c
        (pB.y - pA.y) * (math.sin(B+(math.pi/2)-C)) - (pB.z - pA.z) * (math.sin(C-B)), # \a
        (pB.z - pA.z) * (math.sin(C+(math.pi/2)-A)) - (pB.x - pA.x) * (math.sin(A-C)), # \b
        )

# A -> X - Z # B -> X - Y # C -> Y - Z #

# a = Ponto3D(1, 1, 1)
# b = Ponto3D(2, 2, 2)

# print(rel3(a, 0,math.pi*2/4,0, b))

