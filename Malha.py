from Geometrics import *
from Material import *
class Malha():
    """ Fundamentalmente, uma lista de formas compondo o formato de um objeto """
    def __init__(self, formas:list[Forma3D], shaders:ShaderList=None): 
        if type(formas) != list: raise TypeError()
        for forma in formas: 
            if type(formas) is Forma3D: 
                raise TypeError

        self.__formas = formas
        self.__shaders = [] # shaders individuais TODO
        self.__shader = shaders  # shader a ser aplicado na malha inteira

    @property
    def formas(self):
        return self.__formas

    @property
    def shader(self):
        return self.__shader

    @shader.setter
    def shader(self, other):
        self.__shader = other

class Superficie3D(Malha):
    def __init__(self, *matrizes, gpoints, contorno=None, enchimento=None):        
        self.__retalhos = []
        for matriz in matrizes:
            self.__retalhos.append(matriz)

        self.__gpoints = gpoints
        self.__contorno = contorno
        self.__enchimento = enchimento

    @property
    def contorno(self) -> str:
        return self.__contorno
    @contorno.setter
    def contorno(self, val) -> None:
        self.__contorno = val

    @property
    def enchimento(self) -> str:
        return self.__enchimento
    @enchimento.setter
    def enchimento(self, val) -> None:
        self.__enchimento = val

    @property
    def gpoints(self) -> int: 
        return self.__gpoints
    @gpoints.setter
    def gpoints(self, val: int) -> None: 
        if type(val) != int: raise TypeError()
        self.__gpoints = val

    @property
    def retalhos(self) -> list: 
        return self.__retalhos
    @retalhos.setter
    def retalhos(self, val: list) -> None: 
        if type(val) != list: raise TypeError()
        self.__retalhos = val

    @property
    def formas(self) -> list:
        """Deve ser implementado pela subclasse."""
        return []

    def allPontosDeControle(self) -> List[Ponto3D]:
        """Retorna todos os pontos de controle de todos os retalhos (flat list)."""
        pts = []
        for retalho in self.__retalhos:
            for linha in retalho:
                for p in linha:
                    pts.append(p)
        return pts


class SBezier3D(Superficie3D):
    """Superfície cúbica de Bézier 3D com suporte a múltiplos retalhos."""

    def __init__(self, *retalhos, contorno=None, enchimento=None, gpoints: int = 15):
        """
        Args:
            *retalhos: Cada retalho é uma lista de 4 listas de 4 Ponto3D (matriz 4x4).
            contorno:  Cor da borda (ex: '#FF0000').
            enchimento: Cor do preenchimento ou None para wireframe.
            gpoints:   Resolução da malha (número de subdivisões em u e v).
        """
        super().__init__(*retalhos, gpoints=gpoints,
                         contorno=contorno, enchimento=enchimento)

    def ponto_na_superficie(self, u: float, v: float, retalho_idx: int = 0) -> Ponto3D:
        """Calcula ponto na superfície de Bézier usando polinômios de Bernstein."""
        retalho = self.retalhos[retalho_idx]
        resultado = Ponto3D(0, 0, 0)

        for i in range(4):
            for j in range(4):
                peso = bernstein(3, i, u) * bernstein(3, j, v)
                resultado.x += peso * retalho[i][j].x
                resultado.y += peso * retalho[i][j].y
                resultado.z += peso * retalho[i][j].z

        return resultado

    @property
    def formas(self) -> List[Polígono3D]:
        """Gera polígonos para todos os retalhos."""
        if not self.retalhos:
            return []

        poligonos = []
        res = self.gpoints

        for retalho_idx in range(len(self.retalhos)):
            # Gera malha de pontos para este retalho
            pontos_matriz = []
            for i in range(res + 1):
                u = i / res
                linha = []
                for j in range(res + 1):
                    v = j / res
                    ponto = self.ponto_na_superficie(u, v, retalho_idx)
                    linha.append(ponto)
                pontos_matriz.append(linha)

            # Converte para polígonos (quad por célula)
            for i in range(res):
                for j in range(res):
                    p00 = pontos_matriz[i][j]
                    p01 = pontos_matriz[i][j + 1]
                    p11 = pontos_matriz[i + 1][j + 1]
                    p10 = pontos_matriz[i + 1][j]

                    if self.enchimento:
                        poligono = Polígono3D(p00, p01, p11, p10,
                                              contorno=self.contorno,
                                              enchimento=self.enchimento)
                        poligonos.append(poligono)
                    else:
                        tri1 = Polígono3D(p00, p01, p11, contorno=self.contorno, enchimento=None)
                        tri2 = Polígono3D(p00, p11, p10, contorno=self.contorno, enchimento=None)
                        poligonos.append(tri1)
                        poligonos.append(tri2)

        return poligonos

class SBSpline3D(Superficie3D):
    """
    Superfície B-Spline cúbica uniforme 3D com Forward Differences 2D.
    
    A superfície é definida por retalhos de 4x4 pontos de controle.
    Cada retalho é uma matriz 4x4 de Ponto3D.
    
    O algoritmo de Forward Differences bidimensional (FD2D) gera a malha
    de pontos da superfície usando apenas somas após a inicialização,
    conforme Foley & van Dam (corrigido pelo professor).
    """
    
    # Matriz de geometria da B-Spline uniforme cúbica
    # S(s,t) = [s³ s² s 1] * (1/6)M * G * M^T(1/6) * [t³ t² t 1]^T
    MATRIZ = [
        [-1,  3, -3,  1],
        [ 3, -6,  3,  0],
        [-3,  0,  3,  0],
        [ 1,  4,  1,  0]
    ]
    FATOR = 1/6  # Fator de escala
    
    def __init__(self, *retalhos, gpoints: int = 20, contorno=None, enchimento=None):
        """
        Inicializa superfície B-Spline com um ou mais retalhos.
        
        Args:
            *retalhos: Cada retalho é uma lista de 4 listas de 4 Ponto3D
            gpoints: Resolução (número de divisões em s e t)
            contorno: Cor da borda
            enchimento: Cor do preenchimento
        """
        super().__init__(*retalhos, gpoints=gpoints, 
                        contorno=contorno, enchimento=enchimento)
    
    # =========================================================================
    # 1. CÁLCULO DOS COEFICIENTES DO RETALHO  C = M * G * M^T * fator²
    # =========================================================================
    
    def _calcular_coeficientes_retalho(self, retalho: List[List[Ponto3D]]) -> List[List[Ponto3D]]:
        """
        Calcula os coeficientes do polinômio bicúbico para um retalho.
        
        S(s,t) = [s³ s² s 1] * C * [t³ t² t 1]^T
        
        Onde C = (1/6)M * G * (1/6)M^T  (fator 1/6 aplicado em cada lado)
        
        Returns:
            Matriz C (4x4) de Ponto3D (cada elemento é um vetor 3D)
        """
        # Calcula G * M^T (multiplicação da direita)
        # GM[i][k] = sum_l( G[i][l] * M^T[l][k] ) = sum_l( G[i][l] * M[k][l] )
        GM = [[Ponto3D(0,0,0) for _ in range(4)] for _ in range(4)]
        
        for i in range(4):
            for k in range(4):
                for l in range(4):
                    GM[i][k] = GM[i][k] + (retalho[i][l] * self.MATRIZ[k][l])
        
        # Calcula C = M * GM
        # C[m][k] = sum_i( M[m][i] * GM[i][k] )
        C = [[Ponto3D(0,0,0) for _ in range(4)] for _ in range(4)]
        
        for m in range(4):
            for k in range(4):
                for i in range(4):
                    C[m][k] = C[m][k] + (GM[i][k] * self.MATRIZ[m][i])
        
        # Aplica fator 1/36 (1/6 * 1/6)
        fator = self.FATOR * self.FATOR
        for m in range(4):
            for k in range(4):
                C[m][k] = C[m][k] * fator
        
        return C
    
    # =========================================================================
    # 2. PONTO NA SUPERFÍCIE (MÉTODO DIRETO - para verificação)
    # =========================================================================
    
    def ponto_na_superficie(self, s: float, t: float, retalho_idx: int = 0) -> Ponto3D:
        """
        Calcula ponto na superfície usando formulação matricial direta.
        S(s,t) = [s³ s² s 1] * C * [t³ t² t 1]^T
        """
        retalho = self.retalhos[retalho_idx]
        C = self._calcular_coeficientes_retalho(retalho)
        
        s2 = s * s;  s3 = s2 * s
        t2 = t * t;  t3 = t2 * t
        
        svec = [s3, s2, s, 1]
        tvec = [t3, t2, t, 1]
        
        resultado = Ponto3D(0, 0, 0)
        for i in range(4):
            for j in range(4):
                resultado = resultado + (C[i][j] * (svec[i] * tvec[j]))
        
        return resultado
    
    # =========================================================================
    # 3. FORWARD DIFFERENCES 2D (ALGORITMO CORRETO — Foley & van Dam corrigido)
    # =========================================================================
    #
    # A superfície é S(s,t) = [s³ s² s 1] * C * [t³ t² t 1]^T
    #
    # Para um s fixo, S(s,t) é um cúbico em t com 4 coeficientes:
    #   a(s) = C[0][0]*s³ + C[1][0]*s² + C[2][0]*s + C[3][0]   (coef. de t³)
    #   b(s) = C[0][1]*s³ + C[1][1]*s² + C[2][1]*s + C[3][1]   (coef. de t²)
    #   c(s) = C[0][2]*s³ + C[1][2]*s² + C[2][2]*s + C[3][2]   (coef. de t)
    #   d(s) = C[0][3]*s³ + C[1][3]*s² + C[2][3]*s + C[3][3]   (constante)
    #
    # Cada um desses coeficientes é um cúbico em s, portanto podemos usar
    # FD na direção s para avançá-los. Para cada novo s, usamos FD na
    # direção t para gerar todos os pontos daquela linha.
    #
    # Resultado: após a inicialização, TODA a malha é gerada apenas com somas.
    # =========================================================================
    
    @staticmethod
    def _init_fd_cubico(a, b, c, d, delta):
        """
        Inicializa as diferenças adiante para o cúbico f(t) = a*t³ + b*t² + c*t + d.
        
        Retorna (f, df, d²f, d³f) em t=0.
        
        f(0)   = d
        df(0)  = a*L³ + b*L² + c*L
        d²f(0) = 6*a*L³ + 2*b*L²
        d³f    = 6*a*L³              (constante)
        """
        d2 = delta * delta
        d3 = d2 * delta
        
        f      = d
        df     = a * d3 + b * d2 + c * delta
        d2f    = a * (6.0 * d3) + b * (2.0 * d2)
        d3f    = a * (6.0 * d3)
        
        return f, df, d2f, d3f
    
    def _forward_differences_superficie(self, C: List[List[Ponto3D]],
                                        delta_s: float, delta_t: float) -> List[List[Ponto3D]]:
        """
        Gera malha de pontos usando Forward Differences 2D verdadeiro.
        
        Algoritmo (conforme Foley & van Dam, corrigido pelo professor):
        
        1. Para cada coluna j de C (j=0..3), o coeficiente j da curva em t
           é um cúbico em s:
             coef_j(s) = C[0][j]*s³ + C[1][j]*s² + C[2][j]*s + C[3][j]
           Inicializamos FD em s para cada um desses 4 cúbicos.
        
        2. Para cada passo em s:
           a) Os 4 coeficientes atuais (a,b,c,d) definem a curva em t
           b) Usamos FD em t para gerar n_t+1 pontos (uma linha da malha)
           c) Avançamos os 4 coeficientes usando seus FDs em s (apenas somas)
        
        Args:
            C: Matriz 4x4 de coeficientes (Ponto3D)
            delta_s: Passo em s (= 1/resolução)
            delta_t: Passo em t (= 1/resolução)
        
        Returns:
            Matriz (n_s+1) x (n_t+1) de Ponto3D
        """
        n_s = int(round(1.0 / delta_s))
        n_t = int(round(1.0 / delta_t))
        
        # ==================================================================
        # Passo 1: Inicializar FD em s para cada um dos 4 coeficientes da
        #          curva em t.
        #
        # coef_j(s) = C[0][j]*s³ + C[1][j]*s² + C[2][j]*s + C[3][j]
        #
        # Para cada j, guardamos (val, d, d², d³) onde val = coef_j(0) = C[3][j]
        # ==================================================================
        
        # fd_coefs[j] = [val_j, d_val_j, d2_val_j, d3_val_j]  (4 Ponto3D cada)
        fd_coefs = []
        for j in range(4):
            a_j = C[0][j]   # coef de s³
            b_j = C[1][j]   # coef de s²
            c_j = C[2][j]   # coef de s
            d_j = C[3][j]   # constante
            
            f, df, d2f, d3f = self._init_fd_cubico(a_j, b_j, c_j, d_j, delta_s)
            fd_coefs.append([f, df, d2f, d3f])
        
        # ==================================================================
        # Passo 2: Para cada valor de s, gerar linha de pontos via FD em t
        # ==================================================================
        pontos = []
        
        for i_s in range(n_s + 1):
            # Coeficientes atuais da curva em t para este s:
            # S(s_atual, t) = a*t³ + b*t² + c*t + d
            a_t = fd_coefs[0][0]   # coef de t³
            b_t = fd_coefs[1][0]   # coef de t²
            c_t = fd_coefs[2][0]   # coef de t
            d_t = fd_coefs[3][0]   # constante
            
            # Gera n_t+1 pontos usando FD em t
            f, df, d2f, d3f = self._init_fd_cubico(a_t, b_t, c_t, d_t, delta_t)
            
            linha = [f]
            for _ in range(n_t):
                f    = f + df
                df   = df + d2f
                d2f  = d2f + d3f
                linha.append(f)
            
            pontos.append(linha)
            
            # Avança os 4 coeficientes em s usando FD (apenas somas!)
            if i_s < n_s:
                for j in range(4):
                    fd_coefs[j][0] = fd_coefs[j][0] + fd_coefs[j][1]   # val += d
                    fd_coefs[j][1] = fd_coefs[j][1] + fd_coefs[j][2]   # d += d2
                    fd_coefs[j][2] = fd_coefs[j][2] + fd_coefs[j][3]   # d2 += d3
                    # d3 permanece constante
        
        return pontos
    
    # =========================================================================
    # 4. GERAÇÃO DA MALHA DE POLÍGONOS
    # =========================================================================
    
    @property
    def formas(self) -> List[Polígono3D]:
        """
        Gera polígonos (triângulos/quadriláteros) para todos os retalhos
        usando Forward Differences 2D para eficiência.
        """
        if not self.retalhos:
            return []
        
        poligonos = []
        res = self.gpoints
        
        delta = 1.0 / res
        
        for retalho_idx, retalho in enumerate(self.retalhos):
            # Calcula matriz de coeficientes C para este retalho
            C = self._calcular_coeficientes_retalho(retalho)
            
            # Gera malha de pontos usando Forward Differences 2D
            pontos_matriz = self._forward_differences_superficie(C, delta, delta)
            
            # Converte para polígonos
            for i in range(res):
                for j in range(res):
                    p00 = pontos_matriz[i][j]
                    p01 = pontos_matriz[i][j+1]
                    p11 = pontos_matriz[i+1][j+1]
                    p10 = pontos_matriz[i+1][j]
                    
                    if self.enchimento:
                        # Quadrilátero preenchido
                        poligono = Polígono3D(p00, p01, p11, p10,
                                              contorno=self.contorno,
                                              enchimento=self.enchimento)
                        poligonos.append(poligono)
                    else:
                        # Wireframe: dois triângulos
                        tri1 = Polígono3D(p00, p01, p11,
                                          contorno=self.contorno,
                                          enchimento=None)
                        tri2 = Polígono3D(p00, p11, p10,
                                          contorno=self.contorno,
                                          enchimento=None)
                        poligonos.append(tri1)
                        poligonos.append(tri2)
        
        return poligonos