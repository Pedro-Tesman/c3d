from Basics import *
from typing import *
from abc import *

class Forma2D(ABC):
    def __init__(self, contorno:str=None, enchimento:str=None, grossura_linha:int=1): 
        self.__contorno = contorno if type(contorno) == str else None
        self.__enchimento = enchimento if type(enchimento) == str else None
        self.__grossura_linha = grossura_linha if type(grossura_linha) == int else 1

    @property
    @abstractmethod
    def allPontos() -> List[Ponto2D]: ...

    @property
    def contorno(self) -> str: 
        return self.__contorno 
    @contorno.setter
    def contorno(self, val) -> str: 
        self.__contorno = val if type(val) == str else None

    @property
    def enchimento(self) -> str: 
        return self.__enchimento
    @enchimento.setter
    def enchimento(self, val) -> str: 
        self.__enchimento = val if type(val) == str else None

    @property
    def grossura_linha(self) -> int:
        return self.__grossura_linha

    @grossura_linha.setter
    def grossura_linha(self, val:int) -> None:
        self.__grossura_linha = val if type(val) == int else 1
    

    def update(self, other):
        self.__dict__.update(other.__dict__)

class Ponto2D(Forma2D):
    def __init__(self, x:float, y:float, contorno:str=None) -> None:
        super().__init__(contorno)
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
    
    def __str__(self):
        return str(self.x) + "/" + str(self.y)

    @classmethod
    def zero(cls) -> Ponto2D:
        "Ponto zerado (0,0)"
        return Ponto2D(0,0)

    @classmethod
    def one(cls) -> Ponto2D:
        "Ponto com uns (1,1)"
        return Ponto2D(1,1)

    @property
    def allPontos(self): return [self]

class Linha2D(Forma2D):
    def __init__(self, *pontos:Ponto2D, contorno=None, grossura_linha=1) -> None:
        super().__init__(contorno, grossura_linha=grossura_linha)
        for ponto in pontos:
            if type(ponto) != Ponto2D:
                raise TypeError("Argumento pontos espera apenas Ponto2Ds")

        self.__pontos = list(pontos)

    @property
    def allPontos(self) -> Ponto2D:
        return self.__pontos

class Curva2D(Linha2D):
    def __init__(self, *pontos:Ponto2D, contorno=None, gpoints:int, subdivs:int, grossura_linha=1) -> None:
        super().__init__(*pontos, contorno=contorno, grossura_linha=grossura_linha)
        if type(subdivs) != int:
            raise TypeError()
        if type(gpoints) != int:
            raise TypeError()
        
        self.__gpoints = gpoints
        self.__subdivs = subdivs

    @property
    def cpoints(self) -> Ponto2D: 
        return self.__cpoints
    @cpoints.setter
    def cpoints(self, val) -> Ponto2D: 
        if type(val) != Ponto2D: raise TypeError()
        self.__cpoints = val

    @property
    def gpoints(self) -> int: 
        return self.__gpoints
    @gpoints.setter
    def gpoints(self, val) -> int: 
        if type(val) != int: raise TypeError()
        self.__gpoints = val

    @property
    def subdivs(self) -> int: 
        return self.__subdivs
    @subdivs.setter
    def subdivs(self, val) -> int: 
        if type(val) != int: raise TypeError()
        self.__subdivs = val

class Bezier2D(Curva2D):
    def __init__(self, *pontos:Ponto2D, contorno=None, gpoints:int, subdivs:int, grossura_linha=1):
        super().__init__(*pontos, contorno=contorno, gpoints=gpoints, subdivs=subdivs, grossura_linha=grossura_linha)

    """
    @property
    def allPontos(self) -> Ponto2D:
        pontos = super().allPontos
        if len(pontos) < 4:
            raise ValueError("mínimo de 4 pontos para uma curva de Bézier")
        
        linhas_resultado = []
        
        # Para cada conjunto de 4 pontos consecutivos (P0,P1,P2,P3)
        for i in range(len(pontos) - 3):
            p0 = pontos[i]
            p1 = pontos[i + 1]
            p2 = pontos[i + 2]
            p3 = pontos[i + 3]
            
            # Gera pontos da curva de Bézier cúbica
            pontos_curva = []
            
            for j in range(super().gpoints + 1):
                t = j / super().gpoints
                
                # Fórmula de Bézier cúbica: (1-t)3P0 + 3(1-t)2tP1 + 3(1-t)t2P2 + t3P3
                x = (1-t)**3 * p0.x + 3*(1-t)**2*t * p1.x + 3*(1-t)*t**2 * p2.x + t**3 * p3.x
                y = (1-t)**3 * p0.y + 3*(1-t)**2*t * p1.y + 3*(1-t)*t**2 * p2.y + t**3 * p3.y
                
                pontos_curva.append(Ponto2D(x, y))
                    
        return pontos_curva
    """

    @property
    def allPontos(self) -> List[Ponto2D]:
        pontos = super().allPontos
        if len(pontos) < 4:
            raise ValueError("mínimo de 4 pontos para uma curva de Bézier")
        
        pontos_totais = [] # Lista mestra que acumula todos os pontos da curva
        
        # O loop agora avança de 3 em 3 para conectar os segmentos pelas pontas
        for i in range(0, len(pontos) - 3, 3):
            p0 = pontos[i]
            p1 = pontos[i + 1]
            p2 = pontos[i + 2]
            p3 = pontos[i + 3]
            
            # Gera pontos da curva de Bézier cúbica para o segmento atual
            for j in range(super().gpoints + 1):
                t = j / super().gpoints
                
                # Fórmula de Bézier cúbica
                x = (1-t)**3 * p0.x + 3*(1-t)**2*t * p1.x + 3*(1-t)*t**2 * p2.x + t**3 * p3.x
                y = (1-t)**3 * p0.y + 3*(1-t)**2*t * p1.y + 3*(1-t)*t**2 * p2.y + t**3 * p3.y
                
                pontos_totais.append(Ponto2D(x, y))
                    
        return pontos_totais

class BSpline2D(Curva2D):
    def __init__(self, *pontos:Ponto2D, contorno=None, gpoints:int, subdivs:int, grossura_linha=1):
        super().__init__(*pontos, contorno=contorno, gpoints=gpoints, subdivs=subdivs, grossura_linha=grossura_linha)
        
    # Matriz de geometria da B-Spline uniforme cúbica
    # Para B-Spline: Q(t) = [t3 t2 t 1] * M_bspline * [Pi Pi+1 Pi+2 Pi+3]^T
    # Onde M_bspline = 1/6 * [ -1  3 -3  1 ]
    #                           [  3 -6  3  0 ]
    #                           [ -3  0  3  0 ]
    #                           [  1  4  1  0 ]
    MATRIZ = [
        [-1,  3, -3,  1],
        [ 3, -6,  3,  0],
        [-3,  0,  3,  0],
        [ 1,  4,  1,  0]
    ]
    FATOR = 1/6  # Fator de escala 1/6
    
    def calcular_coeficientes(self, segmento: int) -> Tuple[Ponto2D, Ponto2D, Ponto2D, Ponto2D]:
        """
        Calcula os coeficientes A, B, C, D para o segmento 'segmento'.
        
        Para B-Spline: Q(t) = A*t3 + B*t2 + C*t + D
        Onde t ∈ [0,1]
        
        Args:
            segmento: Índice do segmento (0 a n-4)
        
        Returns:
            Tupla (A, B, C, D) onde cada um é Ponto2D
        """
        # Pontos de controle deste segmento: Pi, Pi+1, Pi+2, Pi+3
        i = segmento
        P = super().allPontos[i:i+4]
        
        # Inicializa coeficientes como pontos (0,0)
        A = Ponto2D(0, 0)
        B = Ponto2D(0, 0)
        C = Ponto2D(0, 0)
        D = Ponto2D(0, 0)
        
        # Calcula coeficientes: [A B C D]^T = (1/6) * M * [P0 P1 P2 P3]^T
        for j in range(4):  # Para cada linha da matriz M
            # Cada coeficiente é combinação linear dos pontos de controle
            A.x += self.MATRIZ[0][j] * P[j].x
            A.y += self.MATRIZ[0][j] * P[j].y
            
            B.x += self.MATRIZ[1][j] * P[j].x
            B.y += self.MATRIZ[1][j] * P[j].y
            
            C.x += self.MATRIZ[2][j] * P[j].x
            C.y += self.MATRIZ[2][j] * P[j].y
            
            D.x += self.MATRIZ[3][j] * P[j].x
            D.y += self.MATRIZ[3][j] * P[j].y
        
        # Aplica fator 1/6
        A = A * self.FATOR
        B = B * self.FATOR
        C = C * self.FATOR
        D = D * self.FATOR
        
        return A, B, C, D
    
    def forward_differences(self, A: Ponto2D, B: Ponto2D, C: Ponto2D, D: Ponto2D, 
                           delta: float = 0.01) -> List[Ponto2D]:
        """
        Gera pontos da curva usando o método das diferenças adiante.
        
        O método das diferenças adiante é baseado na ideia de que:
        f(t+L) = f(t) + df(t)
        df(t) = f(t+L) - f(t)
        
        Para um polinômio cúbico f(t) = A*t3 + B*t2 + C*t + D:
        
        df(t)   = 3ALt2 + (3AL2 + 2BL)t + (AL3 + BL2 + CL)
        d2f(t)  = 6AL2t + (6AL3 + 2BL2)
        d3f(t)  = 6AL3 (constante!)
        
        Args:
            A, B, C, D: Coeficientes do polinômio
            delta: Passo (geralmente 0.01 para boa precisão)
        
        Returns:
            Lista de pontos da curva
        """
        # Inicializa valores no ponto t=0
        f = D  # f(0) = D
        
        # Calcula as diferenças iniciais
        # df(0) = AL3 + BL2 + CL
        delta_f = A * (delta**3) + B * (delta**2) + C * delta
        
        # d2f(0) = 6AL3 + 2BL2
        delta2_f = A * (6 * delta**3) + B * (2 * delta**2)
        
        # d3f(0) = 6AL3 (constante!)
        delta3_f = A * (6 * delta**3)
        
        # Lista de pontos começa com f(0)
        pontos = [f]
        
        # Gera pontos para t = L, 2L, 3L, ..., 1
        t = delta
        while t <= 1.0 + delta/2:  # +delta/2 para evitar erros de ponto flutuante
            # Atualiza f usando forward differences
            f = f + delta_f
            delta_f = delta_f + delta2_f
            delta2_f = delta2_f + delta3_f
            # delta3_f permanece constante
            
            pontos.append(f)
            t += delta
        
        return pontos
    
    @property
    def allPontos(self) -> List[Ponto2D]:
        pontos_totais = []
        delta = 1 / self.gpoints

        # Para cada segmento (0 a n-4)
        for segmento in range(len(super().allPontos) - 3):
            # Calcula coeficientes do segmento
            A, B, C, D = self.calcular_coeficientes(segmento)
            
            # Gera pontos do segmento usando forward differences
            pontos_segmento = self.forward_differences(A, B, C, D, delta)
            
            # Adiciona à lista total (remove último ponto para não duplicar)
            if segmento > 0:
                pontos_totais.extend(pontos_segmento[1:])
            else:
                pontos_totais.extend(pontos_segmento)
        
        return pontos_totais
    
class Polígono2D(Forma2D):
    def __init__(self, *pontos, contorno=None, enchimento=None, grossura_linha=1):
        super().__init__(contorno, enchimento, grossura_linha=grossura_linha)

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
    def allPontos(self) -> List[Ponto2D]:
        return self.__vértices

########################################################################################

class Forma3D(ABC):
    def __init__(self, contorno:str=None, enchimento:str=None, grossura_linha:int = 1): 
        self.__contorno = contorno if type(contorno) == str else None
        self.__enchimento = enchimento if type(enchimento) == str else None
        self.__grossura_linha = grossura_linha if type(grossura_linha) == int else 1
    @property
    @abstractmethod
    def allPontos() -> Ponto3D: ...

    @property
    def allPontosR(self) -> Ponto3D: 
        return self.allPontos

    @property
    def contorno(self) -> str: 
        return self.__contorno
    @contorno.setter
    def contorno(self, val) -> str: 
        if type(val) != str: raise TypeError()
        self.__contorno = val

    @property
    def enchimento(self) -> str: 
        return self.__enchimento 
    @enchimento.setter
    def enchimento(self, val) -> str: 
        self.__enchimento = val if type(val) == str else None

    @property
    def grossura_linha(self) -> int:
        return self.__grossura_linha

    @grossura_linha.setter
    def grossura_linha(self, val) -> str:
        if type(val) != int: raise TypeError()
        self.__grossura_linha = val


    def update(self, other):
        self.__dict__.update(other.__dict__)

class Ponto3D(Forma3D):
    def __init__(self, x:float, y:float, z:float, contorno:str=None) -> None:
        super().__init__(contorno)
        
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

    def __truediv__(self, value):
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

    @property
    def allPontos(self): return [self]

class Linha3D(Forma3D):    
    def __init__(self, *pontos:Ponto3D, contorno=None, grossura_linha=1) -> None:
        super().__init__(contorno=contorno, grossura_linha=grossura_linha)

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


class Curva3D(Linha3D):
    def __init__(self, *pontos:Ponto3D, contorno=None, gpoints:int, grossura_linha=1) -> None:
        super().__init__(*pontos, contorno=contorno, grossura_linha=grossura_linha)
        if type(gpoints) != int:
            raise TypeError()
        
        self.__gpoints = gpoints

    @property
    def cpoints(self) -> Ponto3D: 
        return self.pontos
    @cpoints.setter
    def cpoints(self, val) -> Ponto3D: 
        if type(val) != Ponto3D: raise TypeError()
        self.pontos = val

    @property
    def allPontosR(self) -> Ponto3D: 
        return self.pontos

    @property
    def gpoints(self) -> int: 
        return self.__gpoints
    @gpoints.setter
    def gpoints(self, val) -> int: 
        if type(val) != int: raise TypeError()
        self.__gpoints = val

class Bezier3D(Curva3D):
    def __init__(self, *pontos:Ponto3D, contorno=None, gpoints:int, grossura_linha=1):
        super().__init__(*pontos, contorno=contorno, gpoints=gpoints, grossura_linha=grossura_linha)

    """
    @property
    def allPontos(self) -> Ponto3D:
        pontos = super().allPontos
        if len(pontos) < 4:
            raise ValueError("mínimo de 4 pontos para uma curva de Bézier")
        
        linhas_resultado = []
        
        # Para cada conjunto de 4 pontos consecutivos (P0,P1,P2,P3)
        for i in range(0, len(pontos) - 3, 3):
            p0 = pontos[i]
            p1 = pontos[i + 1]
            p2 = pontos[i + 2]
            p3 = pontos[i + 3]
            
            # Gera pontos da curva de Bézier cúbica
            pontos_curva = []
            
            for j in range(super().gpoints + 1):
                t = j / super().gpoints

                # Fórmula de Bézier cúbica: (1-t)3P0 + 3(1-t)2tP1 + 3(1-t)t2P2 + t3P3
                x = (1-t)**3 * p0.x + 3*(1-t)**2*t * p1.x + 3*(1-t)*t**2 * p2.x + t**3 * p3.x
                y = (1-t)**3 * p0.y + 3*(1-t)**2*t * p1.y + 3*(1-t)*t**2 * p2.y + t**3 * p3.y
                z = (1-t)**3 * p0.z + 3*(1-t)**2*t * p1.z + 3*(1-t)*t**2 * p2.z + t**3 * p3.z

                pontos_curva.append(Ponto3D(x, y, z))

        return pontos_curva
    """

    @property
    def allPontos(self) -> List[Ponto3D]:
        pontos = super().allPontos
        if len(pontos) < 4:
            raise ValueError("mínimo de 4 pontos para uma curva de Bézier")
        
        pontos_totais = [] # Lista que vai guardar TODOS os segmentos
        
        # Passo de 3 em 3 para juntar as curvas cúbicas nas pontas (P3 é a âncora)
        for i in range(0, len(pontos) - 3, 3):
            p0 = pontos[i]
            p1 = pontos[i + 1]

            direcao_luz = self._vetor_para_luz(ponto)
            difuso = (0.0, 0.0, 0.0)
            if direcao_luz is not None:
                ndotl = max(0.0, data[LIGHT_ANGLES][i])
                difuso = (
                    self.material.kd[0] * data[LIGHT_INTENSITIES][i][0] * ndotl,
                    self.material.kd[1] * data[LIGHT_INTENSITIES][i][1] * ndotl,
                    self.material.kd[2] * data[LIGHT_INTENSITIES][i][2] * ndotl
                )
            p2 = pontos[i + 2]
            p3 = pontos[i + 3]
            
            # Gera pontos deste segmento
            for j in range(super().gpoints + 1):
                t = j / super().gpoints

                # Fórmula de Bézier cúbica
                x = (1-t)**3 * p0.x + 3*(1-t)**2*t * p1.x + 3*(1-t)*t**2 * p2.x + t**3 * p3.x
                y = (1-t)**3 * p0.y + 3*(1-t)**2*t * p1.y + 3*(1-t)*t**2 * p2.y + t**3 * p3.y
                z = (1-t)**3 * p0.z + 3*(1-t)**2*t * p1.z + 3*(1-t)*t**2 * p2.z + t**3 * p3.z

                # Adiciona na lista mestra
                pontos_totais.append(Ponto3D(x, y, z))

        return pontos_totais

class BSpline3D(Curva3D):
    def __init__(self, *pontos:Ponto3D, contorno=None, gpoints:int, grossura_linha=1):
        super().__init__(*pontos, contorno=contorno, gpoints=gpoints, grossura_linha=grossura_linha)
        
    # Matriz de geometria da B-Spline uniforme cúbica
    # Para B-Spline: Q(t) = [t3 t2 t 1] * M_bspline * [Pi Pi+1 Pi+2 Pi+3]^T
    # Onde M_bspline = 1/6 * [ -1  3 -3  1 ]
    #                           [  3 -6  3  0 ]
    #                           [ -3  0  3  0 ]
    #                           [  1  4  1  0 ]
    MATRIZ = [
        [-1,  3, -3,  1],
        [ 3, -6,  3,  0],
        [-3,  0,  3,  0],
        [ 1,  4,  1,  0]
    ]
    FATOR = 1/6  # Fator de escala 1/6
    
    def calcular_coeficientes(self, segmento: int) -> Tuple[Ponto3D, Ponto3D, Ponto3D, Ponto3D]:
        """
        Calcula os coeficientes A, B, C, D para o segmento 'segmento'.
        
        Para B-Spline: Q(t) = A*t3 + B*t2 + C*t + D
        Onde t ∈ [0,1]
        
        Args:
            segmento: Índice do segmento (0 a n-4)
        
        Returns:
            Tupla (A, B, C, D) onde cada um é Ponto3D (coeficientes vetoriais)
        """
        # Pontos de controle deste segmento: Pi, Pi+1, Pi+2, Pi+3
        i = segmento
        P = super().allPontos[i:i+4]
        
        # Inicializa coeficientes como pontos (0,0,0)
        A = Ponto3D(0, 0, 0)
        B = Ponto3D(0, 0, 0)
        C = Ponto3D(0, 0, 0)
        D = Ponto3D(0, 0, 0)
        
        # Calcula coeficientes: [A B C D]^T = (1/6) * M * [P0 P1 P2 P3]^T
        for j in range(4):  # Para cada coluna da matriz M (j = índice do ponto)
            # Coeficiente A (linha 0 da matriz)
            A.x += self.MATRIZ[0][j] * P[j].x
            A.y += self.MATRIZ[0][j] * P[j].y
            A.z += self.MATRIZ[0][j] * P[j].z
            
            # Coeficiente B (linha 1 da matriz)
            B.x += self.MATRIZ[1][j] * P[j].x
            B.y += self.MATRIZ[1][j] * P[j].y
            B.z += self.MATRIZ[1][j] * P[j].z
            
            # Coeficiente C (linha 2 da matriz)
            C.x += self.MATRIZ[2][j] * P[j].x
            C.y += self.MATRIZ[2][j] * P[j].y
            C.z += self.MATRIZ[2][j] * P[j].z
            
            # Coeficiente D (linha 3 da matriz)
            D.x += self.MATRIZ[3][j] * P[j].x
            D.y += self.MATRIZ[3][j] * P[j].y
            D.z += self.MATRIZ[3][j] * P[j].z
        
        # Aplica fator 1/6
        A = A * self.FATOR
        B = B * self.FATOR
        C = C * self.FATOR
        D = D * self.FATOR
        
        return A, B, C, D
    
    def forward_differences(self, A: Ponto3D, B: Ponto3D, C: Ponto3D, D: Ponto3D, 
                           delta: float = 0.01) -> List[Ponto3D]:
        f = D  # f(0) = D
        
        # Calcula as diferenças iniciais (tudo em 3D)
        # df(0) = AL3 + BL2 + CL
        delta_f = A * (delta**3) + B * (delta**2) + C * delta
        
        # d2f(0) = 6AL3 + 2BL2
        delta2_f = A * (6 * delta**3) + B * (2 * delta**2)
        
        # d3f(0) = 6AL3 (constante!)
        delta3_f = A * (6 * delta**3)
        
        # Lista de pontos começa com f(0)
        pontos = [f]
        
        # Gera pontos para t = L, 2L, 3L, ..., 1
        t = delta
        while t <= 1.0 + delta/2:  # +delta/2 para evitar erros de ponto flutuante
            # Atualiza f usando forward differences
            f = f + delta_f
            delta_f = delta_f + delta2_f
            delta2_f = delta2_f + delta3_f
            # delta3_f permanece constante
            
            pontos.append(f)
            t += delta
        
        return pontos
    
    @property
    def allPontos(self) -> List[Ponto3D]:
        pontos_totais = []
        delta = 1/self.gpoints

        # Para cada segmento (0 a n-4)
        for segmento in range(len(super().allPontos) - 3):
            # Calcula coeficientes do segmento
            A, B, C, D = self.calcular_coeficientes(segmento)
            
            # Gera pontos do segmento usando forward differences
            pontos_segmento = self.forward_differences(A, B, C, D, delta)
            
            # Adiciona à lista total (remove último ponto para não duplicar)
            if segmento > 0:
                pontos_totais.extend(pontos_segmento[1:])
            else:
                pontos_totais.extend(pontos_segmento)

        return pontos_totais

class Polígono3D(Forma3D):
    def __init__(self, *pontos, contorno=None, enchimento=None, grossura_linha=1):
        super().__init__(contorno, enchimento, grossura_linha=grossura_linha)

        for ponto in pontos: 
            if type(ponto) != Ponto3D: raise TypeError("pontos contém valores não-Ponto3Ds")
        self.__vértices = list(pontos)

    def calcular_normal(self) -> Ponto3D:
        """ Calcula a normal de um polígono a partir de seus vértices. """
        n = len(self.vértices)
        if n < 3: return None # Não há normal (é degenerado)

        for i in range(n - 2):
            for j in range(i + 1, n - 1):
                for k in range(j + 1, n):
                    normal = self._calcular_normal_triangulo(self.vértices[i], self.vértices[j], self.vértices[k])
                    if normal is not None:
                        return normal

        return None # Não há normal (é degenerado)

    @staticmethod
    def _calcular_normal_triangulo(a:Ponto3D, b:Ponto3D, c:Ponto3D):
        """Calcula a normal de um triângulo usando produto vetorial."""
        # Vetores
        u = (b.x - a.x, b.y - a.y, b.z - a.z)
        v = (c.x - a.x, c.y - a.y, c.z - a.z)

        # Produto vetorial
        nx = u[1] * v[2] - u[2] * v[1]
        ny = u[2] * v[0] - u[0] * v[2]
        nz = u[0] * v[1] - u[1] * v[0]

        # Verifica degeneração
        comprimento = (nx**2 + ny**2 + nz**2)**0.5
        if comprimento < 1e-10:
            return None

        return Ponto3D(nx / comprimento, ny / comprimento, nz / comprimento)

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

def rel2(ponto, rotacao): 
    """ Rotaciona um ponto em torno do centro (0,0), rotacao em radianos """
    return Ponto2D(ponto.x * math.cos(rotacao) + ponto.y * math.sin(rotacao), ponto.y * math.cos(rotacao) - ponto.x * math.sin(rotacao))

def rel3(ponto, rotacao):
    """ Rotaciona um ponto em torno do centro (0,0,0), rotacao em radianos """

    x, y, z = ponto.x, ponto.y, ponto.z
    rx, ry, rz = rotacao.x, rotacao.y, rotacao.z

    x, y = x * math.cos(rz) - y * math.sin(rz), \
           x * math.sin(rz) + y * math.cos(rz)

    x, z = x * math.cos(ry) + z * math.sin(ry), \
           -x * math.sin(ry) + z * math.cos(ry)

    y, z = y * math.cos(rx) - z * math.sin(rx), \
           y * math.sin(rx) + z * math.cos(rx)

    return Ponto3D(x, y, z)

def rot_eixo_arbitrario(ponto: 'Ponto3D', eixo_ponto: 'Ponto3D', eixo_dir: 'Ponto3D', angulo: float) -> 'Ponto3D':
    """Rotaciona 'ponto' em torno de um eixo arbitrário por composição de transformações.

    Algoritmo (composição de rotações básicas):
        1. T^-1   - Translada de forma que o ponto do eixo vá para a origem
        2. Rz(-theta) - Rotaciona em torno de Z para trazer o eixo ao plano XZ
                    onde theta = atan2(uy, ux)
        3. Ry(-beta) - Rotaciona em torno de Y para alinhar o eixo com Z
                    onde beta = atan2(d_xy, uz), d_xy = sqrt(ux2+uy2)
        4. Rz(angulo)  - Aplica a rotação desejada em torno de Z
        5. Ry(beta)  - Desfaz o passo 3
        6. Rz(theta)  - Desfaz o passo 2
        7. T      - Translada de volta
    """
    a, b, c = eixo_dir.x, eixo_dir.y, eixo_dir.z
    mag = (a*a + b*b + c*c) ** 0.5
    if mag < 1e-10:
        return ponto          # eixo degenerado - sem rotação
    a, b, c = a / mag, b / mag, c / mag

    # 1. Translada para a origem do eixo
    p = ponto - eixo_ponto

    # 2. Rz(-α): coloca a projeção do eixo no plano XZ (eixo fica em XZ)
    alpha = math.atan2(b, a)
    p = rel3(p, Ponto3D(0, 0, -alpha))

    # 3. Ry(-β): alinha o eixo (agora em XZ) com o eixo Z
    d_xy = (a*a + b*b) ** 0.5
    beta = math.atan2(d_xy, c)
    p = rel3(p, Ponto3D(0, -beta, 0))

    # 4. Rz(θ): rotação desejada em torno de Z
    p = rel3(p, Ponto3D(0, 0, angulo))

    # 5. Ry(β): desfaz o passo 3
    p = rel3(p, Ponto3D(0, beta, 0))

    # 6. Rz(α): desfaz o passo 2
    p = rel3(p, Ponto3D(0, 0, alpha))

    # 7. Translada de volta
    p = p + eixo_ponto

    return p
