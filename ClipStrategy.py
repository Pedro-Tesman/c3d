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
                t = (self.pmax.y - p1.y) / (p2.y - p1.y)
                x = p1.x + t * (p2.x - p1.x)
                z = p1.z + t * (p2.z - p1.z)
                ponto_int = Ponto3D(x, self.pmax.y, z)
            elif codigo_fora & self.BOTTOM:
                t = (self.pmin.y - p1.y) / (p2.y - p1.y)
                x = p1.x + t * (p2.x - p1.x)
                z = p1.z + t * (p2.z - p1.z)
                ponto_int = Ponto3D(x, self.pmin.y, z)
            elif codigo_fora & self.RIGHT:
                t = (self.pmax.x - p1.x) / (p2.x - p1.x)
                y = p1.y + t * (p2.y - p1.y)
                z = p1.z + t * (p2.z - p1.z)
                ponto_int = Ponto3D(self.pmax.x, y, z)
            elif codigo_fora & self.LEFT:
                t = (self.pmin.x - p1.x) / (p2.x - p1.x)
                y = p1.y + t * (p2.y - p1.y)
                z = p1.z + t * (p2.z - p1.z)
                ponto_int = Ponto3D(self.pmin.x, y, z)

            # Substitui o ponto fora pelo ponto de interseção
            if codigo_fora == codigo1:
                p1 = ponto_int
                codigo1 = self.calcular_codigo(p1)
            else:
                p2 = ponto_int
                codigo2 = self.calcular_codigo(p2)
            
class LiangBarsky(ClipStrategyReta):
    def __init__(self, pmin:Ponto2D, pmax:Ponto2D):
        super().__init__(pmin, pmax)

    def clip(self, p1: Ponto3D, p2: Ponto3D):
        """
        Clipping de linha usando Liang-Barsky.
        Retorna Ponto3D com Z interpolado para os novos vértices.
        """
        x1, y1, z1 = p1.x, p1.y, p1.z
        x2, y2, z2 = p2.x, p2.y, p2.z

        dx = x2 - x1
        dy = y2 - y1
        dz = z2 - z1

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
        z1_clip = z1 + u1 * dz

        x2_clip = x1 + u2 * dx
        y2_clip = y1 + u2 * dy
        z2_clip = z1 + u2 * dz

        return (Ponto3D(x1_clip, y1_clip, z1_clip),
                Ponto3D(x2_clip, y2_clip, z2_clip))

class ClipStrategyPoligono(ABC):
    """ Classe abstrata representando uma estratégia de clipping para polígonos """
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
    def clip(self, *vertices) -> Polígono3D: ...

class SutherlandHodgman(ClipStrategyPoligono):
    def __init__(self, pmin:Ponto2D, pmax:Ponto2D):
        super().__init__(pmin, pmax)

        # Define as 4 bordas da janela de clipagem
        self.bordas = [
            ('esquerda', pmin.x),
            ('direita', pmax.x),
            ('baixo', pmin.y),
            ('cima', pmax.y)
        ]
    
    def clip(self, vertices):
        """
        Aplica clipagem em um polígono (lista de pontos 3D)
        Retorna novo polígono ou None se completamente fora
        """
        if not vertices or len(vertices) < 3:
            return None

        poligono_atual = vertices.copy()

        for nome_borda, valor_borda in self.bordas:
            poligono_atual = self._clip_contra_borda(
                poligono_atual, nome_borda, valor_borda
            )
            if not poligono_atual:
                return None

        return poligono_atual

    def _clip_contra_borda(self, vertices, nome_borda, valor_borda):
        """Recorta polígono contra uma única borda (com Z interpolado)"""
        novos_vertices = []

        n = len(vertices)
        if n == 0:
            return []

        for i in range(n):
            atual = vertices[i]
            anterior = vertices[i - 1]

            dentro_atual = self._dentro(atual, nome_borda, valor_borda)
            dentro_anterior = self._dentro(anterior, nome_borda, valor_borda)

            if dentro_anterior and dentro_atual:
                novos_vertices.append(atual)

            elif dentro_anterior and not dentro_atual:
                ponto_int = self._interseccao(anterior, atual, nome_borda, valor_borda)
                if ponto_int:
                    novos_vertices.append(ponto_int)

            elif not dentro_anterior and dentro_atual:
                ponto_int = self._interseccao(anterior, atual, nome_borda, valor_borda)
                if ponto_int:
                    novos_vertices.append(ponto_int)
                novos_vertices.append(atual)

        return novos_vertices

    def _dentro(self, ponto, nome_borda, valor_borda):
        """Verifica se ponto está dentro em relação à borda"""
        if nome_borda == 'esquerda':
            return ponto.x >= valor_borda
        elif nome_borda == 'direita':
            return ponto.x <= valor_borda
        elif nome_borda == 'baixo':
            return ponto.y >= valor_borda
        elif nome_borda == 'cima':
            return ponto.y <= valor_borda
        return False

    def _interseccao(self, p1: Ponto3D, p2: Ponto3D, nome_borda, valor_borda) -> Ponto3D:
        t = 0.0

        if nome_borda in ['esquerda', 'direita']:
            if p2.x == p1.x:
                return None
            t = (valor_borda - p1.x) / (p2.x - p1.x)
            y = p1.y + t * (p2.y - p1.y)
            z = p1.z + t * (p2.z - p1.z)
            return Ponto3D(valor_borda, y, z)

        else:
            if p2.y == p1.y:
                return None
            t = (valor_borda - p1.y) / (p2.y - p1.y)
            x = p1.x + t * (p2.x - p1.x)
            z = p1.z + t * (p2.z - p1.z)
            return Ponto3D(x, valor_borda, z)