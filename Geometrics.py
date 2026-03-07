from Basics import *
from typing import *
from abc import *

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
    
    @classmethod
    @property
    def zero(cls) -> Ponto2D:
        "Ponto zerado (0,0)"
        return Ponto2D(0,0)

    @classmethod
    @property
    def one(cls) -> Ponto2D:
        "Ponto com uns (1,1)"
        return Ponto2D(1,1)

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

        self.__pontos = list(pontos)

    @property
    def pontos(self) -> Ponto2D:
        return self.__pontos

    @property
    def allPontos(self) -> Ponto2D:
        return self.__pontos

class Polígono2D(Forma2D):
    def __init__(self, *pontos):
        for ponto in pontos: 
            if type(ponto) != Ponto2D: raise TypeError("pontos contém valores não-Ponto2Ds")
        
        self.__vértices = list(pontos)

    @staticmethod
    def estáEmÁrea(forma, ponto:Ponto2D):
        """ATENÇÃO: Apenas funciona com formas geométricas côncavas"""
        allX = []
        allY = []

        for vértice in forma.vértices:
            allX.append(vértice.x)
            allY.append(vértice.y)

        Xm = min(*allX)
        Ym = min(*allY)

        XM = max(*allX)
        YM = max(*allY)

        if ponto.x > Xm and ponto.x < XM and ponto.y > Ym and ponto.y < YM:
            return True
        else:
            return False

    @property
    def vértices(self) -> List[Ponto2D]:
        return self.__vértices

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
    
    @classmethod
    def zero(cls) -> Ponto3D:
        "Ponto zerado (0,0,0)"
        return Ponto3D(0,0,0)

    @classmethod
    def one(cls) -> Ponto3D:
        "Ponto com uns (1,1,1)"
        return Ponto3D(1,1,1)

class Forma3D(ABC):
    def __init__(self): ...
    @property
    @abstractmethod
    def allPontos() -> Ponto3D: ...

class Linha3D(Forma3D):    
    def __init__(self, *pontos:Ponto3D) -> None:
        for ponto in pontos:
            if type(ponto) != Ponto3D:
                raise TypeError("Argumento pontos espera apenas Ponto3Ds")
        self.__pontos = pontos

    @property
    def pontos(self) -> Ponto3D:
        return self.__pontos

    @property
    def allPontos(self) -> Ponto3D:
        return self.__pontos

class Polígono3D(Forma3D):
    def __init__(self, *pontos):
        for ponto in pontos: 
            if type(ponto) != Ponto3D: raise TypeError("pontos contém valores não-Ponto3Ds")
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

        Xm = min(*allX)
        Ym = min(*allY)
        Zm = min(*allZ)

        XM = max(*allX)
        YM = max(*allY)
        ZM = max(*allZ)

        if ponto.x > Xm and ponto.x < XM and ponto.y > Ym and ponto.y < YM and ponto.z > Zm and ponto.z < ZM:
            return True
        else:
            return False

    @property
    def vértices(self) -> List[Ponto3D]:
        return self.__vértices

    @property
    def allPontos(self):
        return self.vértices

def rel2(pA, A, pB): 
    return Ponto2D((pB.x - pA.x) * (math.cos(A)) + (pB.y - pA.y) * (math.sin(A)), (pB.y - pA.y) * (math.cos(A)) - (pB.x - pA.x) * (math.sin(A)))

def rel3(ponto, rotacao):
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

def rotacionar_ponto(pA, A,B,C, pB): 
    return Ponto3D(
        (pB.x - pA.x) * (math.sin(A+(math.pi/2)-B)) - (pB.y - pA.y) * (math.sin(B-A)), # \c
        (pB.y - pA.y) * (math.sin(B+(math.pi/2)-C)) - (pB.z - pA.z) * (math.sin(C-B)), # \a
        (pB.z - pA.z) * (math.sin(C+(math.pi/2)-A)) - (pB.x - pA.x) * (math.sin(A-C)), # \b
        )
