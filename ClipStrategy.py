from Geometrics import *

class ClipStrategyReta(ABC):
    """ Classe abstrata representando uma estratégia de clipping para retas """
    def __init__(self, pmin:Ponto2D, pmax:Ponto2D) -> Ponto2D:
        if type(pmin) != Ponto2D or type(pmax) != Ponto2D:
            raise TypeError()

        self.__pmin = pmin
        self.__pmax = pmax
    
    @property
    def pmin(self) -> Ponto2D: return self.__pmin
    @property
    def pmax(self) -> Ponto2D: return self.__pmax

    @abstractclassmethod
    def clip(self, p1, p2) -> (Ponto2D, Ponto2D): ...

class CohenSutherland(ClipStrategyReta):    
    def __init__(self, pmin:Ponto2D, pmax:Ponto2D):
        self.INSIDE = 0  # 0000
        self.LEFT = 1    # 0001
        self.RIGHT = 2   # 0010
        self.BOTTOM = 4  # 0100
        self.TOP = 8     # 1000

        super().__init__(pmin, pmax)

    
    def calcular_codigo(self, ponto):
        codigo = self.INSIDE
        
        if ponto.x < self.pmin.x:
            codigo |= self.LEFT
        elif ponto.x > self.pmax.x:
            codigo |= self.RIGHT
            
        if ponto.y < self.pmin.y:
            codigo |= self.BOTTOM
        elif ponto.y > self.pmax.y:
            codigo |= self.TOP
            
        return codigo
    
    def clip(self, p1, p2):
        codigo1 = self.calcular_codigo(p1)
        codigo2 = self.calcular_codigo(p2)
        
        while True:
            # CASO 1: Totalmente dentro
            if (codigo1 | codigo2) == 0:
                return (p1, p2)  # Desenha reta inteira
            
            # CASO 2: Totalmente fora
            if (codigo1 & codigo2) != 0:
                return None  # Não desenha nada
            
            # CASO 3: Parcialmente dentro
            codigo_fora = codigo1 if codigo1 != 0 else codigo2
            ponto_int = Ponto2D(0, 0)
            
            # Calcula interseção com as bordas
            if codigo_fora & self.TOP:
                x = p1.x + (p2.x - p1.x) * (self.pmax.y - p1.y) / (p2.y - p1.y)
                ponto_int = Ponto2D(x, self.pmax.y)
            elif codigo_fora & self.BOTTOM:
                x = p1.x + (p2.x - p1.x) * (self.pmin.y - p1.y) / (p2.y - p1.y)
                ponto_int = Ponto2D(x, self.pmin.y)
            elif codigo_fora & self.RIGHT:
                y = p1.y + (p2.y - p1.y) * (self.pmax.x - p1.x) / (p2.x - p1.x)
                ponto_int = Ponto2D(self.pmax.x, y)
            elif codigo_fora & self.LEFT:
                y = p1.y + (p2.y - p1.y) * (self.pmin.x - p1.x) / (p2.x - p1.x)
                ponto_int = Ponto2D(self.pmin.x, y)
            
            # Substitui o ponto fora pelo ponto de interseção
            if codigo_fora == codigo1:
                p1 = ponto_int
                codigo1 = self.calcular_codigo(p1)
            else:
                p2 = ponto_int
                codigo2 = self.calcular_codigo(p2)
            
            return (p1, p2)

class LiangBarsky(ClipStrategyReta):
    def __init__(self, pmin:Ponto2D, pmax:Ponto2D):
        super().__init__(pmin, pmax)

    def clip(self, p1, p2):
        x1, y1 = p1.x, p1.y
        x2, y2 = p2.x, p2.y

        dx = x2 - x1
        dy = y2 - y1

        p = [-dx, dx, -dy, dy]
        q = [x1 - self.pmin.x, self.pmax.x - x1, 
             y1 - self.pmin.y, self.pmax.y - y1]

        u1, u2 = 0.0, 1.0

        for i in range(4):
            if p[i] == 0:
                if q[i] < 0:
                    return None
            else:
                t = q[i] / p[i]
                if p[i] < 0:
                    u1 = max(u1, t)
                else:
                    u2 = min(u2, t)

        if u1 > u2:
            return None

        x1_clip = x1 + u1 * dx
        y1_clip = y1 + u1 * dy
        x2_clip = x1 + u2 * dx
        y2_clip = y1 + u2 * dy

        return (Ponto2D(x1_clip, y1_clip), 
                Ponto2D(x2_clip, y2_clip))