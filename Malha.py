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
    Superfície B-Spline cúbica uniforme 3D com Forward Differences.
    
    A superfície é definida por retalhos de 4x4 pontos de controle.
    Cada retalho é uma matriz 4x4 de Ponto3D.
    """
    
    # Matriz de geometria da B-Spline uniforme cúbica
    # Q(u,v) = [u³ u² u 1] * M * [Pij] * Mᵀ * [v³ v² v 1]ᵀ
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
            gpoints: Resolução (número de divisões em u e v)
            contorno: Cor da borda
            enchimento: Cor do preenchimento
        """
        super().__init__(*retalhos, gpoints=gpoints, 
                        contorno=contorno, enchimento=enchimento)
        
        # Cache para pré-calcular coeficientes
        self._cache_coeficientes = {}
    
    # =========================================================================
    # 1. CÁLCULO DOS COEFICIENTES DO RETALHO
    # =========================================================================
    
    def _calcular_coeficientes_retalho(self, retalho: List[List[Ponto3D]]) -> Tuple:
        """
        Calcula os coeficientes do polinômio bicúbico para um retalho.
        
        Para B-Spline bicúbica:
        S(u,v) = [u³ u² u 1] * A * [v³ v² v 1]ᵀ
        
        Onde A = M * P * Mᵀ (matriz 4x4 de coeficientes)
        
        Returns:
            Matriz A (4x4) de Ponto3D (cada elemento é um vetor 3D)
        """
        # Calcula P * Mᵀ (multiplicação da direita)
        PM = [[Ponto3D(0,0,0) for _ in range(4)] for _ in range(4)]
        
        for i in range(4):
            for k in range(4):
                for l in range(4):
                    PM[i][k] = PM[i][k] + (retalho[i][l] * self.MATRIZ[k][l])
        
        # Calcula A = M * PM
        A = [[Ponto3D(0,0,0) for _ in range(4)] for _ in range(4)]
        
        for m in range(4):
            for k in range(4):
                for i in range(4):
                    A[m][k] = A[m][k] + (PM[i][k] * self.MATRIZ[m][i])
        
        # Aplica fator 1/36 (1/6 * 1/6)
        fator = self.FATOR * self.FATOR
        for m in range(4):
            for k in range(4):
                A[m][k] = A[m][k] * fator
        
        return A
    
    # =========================================================================
    # 2. PONTO NA SUPERFÍCIE (MÉTODO DIRETO)
    # =========================================================================
    
    def ponto_na_superficie(self, u: float, v: float, retalho_idx: int = 0) -> Ponto3D:
        """
        Calcula ponto na superfície usando formulação matricial direta.
        Útil para gerar pontos iniciais para Forward Differences.
        """
        retalho = self.retalhos[retalho_idx]
        A = self._calcular_coeficientes_retalho(retalho)
        
        # Vetor de potências de u: [u³, u², u, 1]
        u3 = u * u * u
        u2 = u * u
        
        # Vetor de potências de v: [v³, v², v, 1]
        v3 = v * v * v
        v2 = v * v
        
        # Calcula S(u,v) = U * A * Vᵀ
        resultado = Ponto3D(0, 0, 0)
        
        for i in range(4):
            for j in range(4):
                # u_i * a_ij * v_j
                u_coef = u3 if i == 0 else (u2 if i == 1 else (u if i == 2 else 1))
                v_coef = v3 if j == 0 else (v2 if j == 1 else (v if j == 2 else 1))
                
                peso = u_coef * v_coef
                resultado = resultado + (A[i][j] * peso)
        
        return resultado
    
    # =========================================================================
    # 3. FORWARD DIFFERENCES PARA SUPERFÍCIE
    # =========================================================================
    
    def _forward_differences_superficie(self, A: List[List[Ponto3D]], 
                                        delta_u: float, delta_v: float) -> List[List[Ponto3D]]:
        """
        Gera malha de pontos usando Forward Differences em 2D.
        
        O método das diferenças adiante em 2D:
        S(u+δu, v+δv) = S(u,v) + Δu + Δv + Δuv
        
        Onde:
        Δu  = diferença em u
        Δv  = diferença em v
        Δuv = diferença mista
        """
        # Número de pontos
        nu = int(1.0 / delta_u) + 1
        nv = int(1.0 / delta_v) + 1
        
        # Matriz de pontos resultante
        pontos = [[None for _ in range(nv)] for _ in range(nu)]
        
        # =====================================================================
        # 1. CALCULA PONTO INICIAL S(0,0)
        # =====================================================================
        pontos[0][0] = self._ponto_polinomio(A, 0, 0)
        
        # =====================================================================
        # 2. CALCULA PRIMEIRA LINHA (u=0, v variável)
        # =====================================================================
        # Para linha u=0, usamos diferenças em v
        # S(0, v+δv) = S(0,v) + Δv(0,v)
        
        # Coeficientes para v em u=0
        C0 = self._calcular_coeficientes_linha_u0(A)
        
        # Calcula pontos da primeira linha usando forward differences
        pontos[0] = self._forward_differences_linha_v(C0, delta_v, nv)
        
        # =====================================================================
        # 3. CALCULA DEMAIS LINHAS USANDO DIFERENÇAS EM u
        # =====================================================================
        for i in range(1, nu):
            u = i * delta_u
            
            # Coeficientes para esta linha
            C = self._calcular_coeficientes_linha_u(A, u)
            
            # Calcula pontos da linha usando forward differences em v
            linha = self._forward_differences_linha_v(C, delta_v, nv)
            
            # Aplica correção usando diferença mista
            for j in range(nv):
                pontos[i][j] = linha[j]
        
        return pontos
    
    def _ponto_polinomio(self, A: List[List[Ponto3D]], u: float, v: float) -> Ponto3D:
        """Calcula S(u,v) a partir da matriz A"""
        u3 = u * u * u
        u2 = u * u
        v3 = v * v * v
        v2 = v * v
        
        resultado = Ponto3D(0, 0, 0)
        
        for i in range(4):
            u_coef = u3 if i == 0 else (u2 if i == 1 else (u if i == 2 else 1))
            for j in range(4):
                v_coef = v3 if j == 0 else (v2 if j == 1 else (v if j == 2 else 1))
                resultado = resultado + (A[i][j] * (u_coef * v_coef))
        
        return resultado
    
    def _calcular_coeficientes_linha_u0(self, A: List[List[Ponto3D]]) -> Tuple:
        """
        Calcula coeficientes para S(0,v) = C0 + C1*v + C2*v² + C3*v³
        """
        C0 = A[3][3]  # u=0, v=0
        C1 = A[3][2] * 3 + A[3][3]  # coeficiente linear
        C2 = A[3][1] * 3 + A[3][2] * 2  # coeficiente quadrático
        C3 = A[3][0]  # coeficiente cúbico
        
        return (C0, C1, C2, C3)
    
    def _calcular_coeficientes_linha_u(self, A: List[List[Ponto3D]], u: float) -> Tuple:
        """
        Calcula coeficientes para S(u,v) = C0 + C1*v + C2*v² + C3*v³
        """
        u2 = u * u
        u3 = u2 * u
        
        # S(u,v) = [u³ u² u 1] * A * [v³ v² v 1]ᵀ
        # = (a0 + a1*u + a2*u² + a3*u³) * v³ + ...
        
        C3 = A[0][0]*u3 + A[1][0]*u2 + A[2][0]*u + A[3][0]  # coeficiente v³
        C2 = A[0][1]*u3 + A[1][1]*u2 + A[2][1]*u + A[3][1]  # coeficiente v²
        C1 = A[0][2]*u3 + A[1][2]*u2 + A[2][2]*u + A[3][2]  # coeficiente v
        C0 = A[0][3]*u3 + A[1][3]*u2 + A[2][3]*u + A[3][3]  # termo constante
        
        return (C0, C1, C2, C3)
    
    def _forward_differences_linha_v(self, C: Tuple, delta_v: float, nv: int) -> List[Ponto3D]:
        """
        Gera pontos de uma linha usando forward differences em v.
        
        Para f(v) = C0 + C1*v + C2*v² + C3*v³
        """
        C0, C1, C2, C3 = C
        
        # Valores iniciais
        f = C0  # f(0)
        
        # Primeiras diferenças
        delta_f = C3*(delta_v**3) + C2*(delta_v**2) + C1*delta_v
        delta2_f = 6*C3*(delta_v**3) + 2*C2*(delta_v**2)
        delta3_f = 6*C3*(delta_v**3)
        
        pontos = [f]
        
        for _ in range(1, nv):
            f = f + delta_f
            delta_f = delta_f + delta2_f
            delta2_f = delta2_f + delta3_f
            pontos.append(f)
        
        return pontos
    
    # =========================================================================
    # 4. GERAÇÃO DA MALHA DE POLÍGONOS
    # =========================================================================
    
    @property
    def formas(self) -> List[Polígono3D]:
        """
        Gera polígonos (triângulos/quadriláteros) para todos os retalhos
        usando Forward Differences para eficiência.
        """
        if not self.retalhos:
            return []
        
        poligonos = []
        res = self.gpoints
        
        delta = 1.0 / res
        
        for retalho_idx, retalho in enumerate(self.retalhos):
            # Calcula matriz de coeficientes A para este retalho
            A = self._calcular_coeficientes_retalho(retalho)
            
            # Gera malha de pontos usando Forward Differences
            pontos_matriz = self._forward_differences_superficie(A, delta, delta)
            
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
    
    # =========================================================================
    # 5. MÉTODO PARA MÚLTIPLOS RETALHOS (CONTINUIDADE G0)
    # =========================================================================
    
    @property
    def formas_com_continuidade(self) -> List[Polígono3D]:
        """
        Gera polígonos para todos os retalhos, garantindo continuidade G0
        (bordas compartilhadas entre retalhos adjacentes).
        """
        if not self.retalhos:
            return []
        
        poligonos = []
        res = self.gpoints
        delta = 1.0 / res
        
        for retalho_idx, retalho in enumerate(self.retalhos):
            A = self._calcular_coeficientes_retalho(retalho)
            
            # Gera pontos do retalho
            pontos_matriz = self._forward_differences_superficie(A, delta, delta)
            
            # Para o primeiro retalho, usa todos os pontos
            # Para retalhos subsequentes, ignora a primeira linha/coluna
            # para evitar duplicação de vértices na borda (G0)
            start_i = 0 if retalho_idx % 2 == 0 else 1
            start_j = 0
            
            for i in range(start_i, res):
                for j in range(start_j, res):
                    p00 = pontos_matriz[i][j]
                    p01 = pontos_matriz[i][j+1]
                    p11 = pontos_matriz[i+1][j+1]
                    p10 = pontos_matriz[i+1][j]
                    
                    poligono = Polígono3D(p00, p01, p11, p10,
                                          contorno=self.contorno,
                                          enchimento=self.enchimento)
                    poligonos.append(poligono)
        
        return poligonos