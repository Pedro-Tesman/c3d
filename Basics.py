import math

def imenor(*args:float):
    "Índice do menor elemento"
    menor = math.inf
    _i = 0
    i = 0
    for n in args:
        if n < menor:
            menor = n
            i = _i
        _i += 1
            
    return i

def imaior(*args:float):
    "Índice do maior elemento"
    maior = -math.inf
    _i = 0
    i = 0
    for n in args:
        if n > maior:
            maior = n
            i = _i
        i += 1

    return i

def escalar(x, a, b, n, m):
    """Realiza interpolação linear e retorna o y da primeira cordenada (bidimensional)"""
    return ((m*x) - (m*a) - (n*x) + (n*b)) / (b - a)

def IsDentro(ax, ay, bx, by, zx, zy, InDir=True):
    """ Deve retornar se determinado ponto está dentro de um trapézio delimitado
        Pelos parâmetros de entrada, mas está totalmente quebrado e só retorna se 
        o tal ponto está na frente do tal objeto
    """
    if ax == bx or ay == by: ax *= -1; ay *= -1; bx *= -1; by *= -1

    if InDir:
        if by != ay:
            st1 = True if ((ax - bx) - escalar(zy, ay, by, ax, bx)) >= zx else False
        else:
            st1 = True if ((ay - by) - escalar(zx, bx, ax, ay, by)) >= zy else False
    else:
        if by != ay:
            st1 = True if ((bx - ax) - escalar(zy, by, ay, ax, bx)) <= zx else False
        else:
            st1 = True if ((ay - by) - escalar(zx, bx, ax, ay, by)) <= zy else False

    return st1

def bernstein(n: int, i: int, t: float) -> float:
    """
    Polinômio de Bernstein B_i,n(t) = C(n,i) * t^i * (1-t)^(n-i)
    """
    return math.comb(n, i) * (t ** i) * ((1 - t) ** (n - i))

def derivada_u(self, u: float, v: float) -> Ponto3D:
    """
    Derivada parcial ∂S/∂u
    
    d/du [B_i,3(u)] = 3 * (B_{i-1,2}(u) - B_{i,2}(u))
    """
    resultado = Ponto3D(0, 0, 0)
    
    for i in range(4):
        for j in range(4):
            # Derivada de Bernstein em u
            if i == 0:
                du_bernstein = -3 * self.bernstein(2, 0, u)
            elif i == 3:
                du_bernstein = 3 * self.bernstein(2, 2, u)
            else:
                du_bernstein = 3 * (self.bernstein(2, i-1, u) - self.bernstein(2, i, u))
            
            peso = du_bernstein * self.bernstein(3, j, v)
            
            resultado.x += peso * self.P[i][j].x
            resultado.y += peso * self.P[i][j].y
            resultado.z += peso * self.P[i][j].z
    
    return resultado

def derivada_v(self, u: float, v: float) -> Ponto3D:
    """Derivada parcial ∂S/∂v (análoga a derivada_u)"""
    resultado = Ponto3D(0, 0, 0)
    
    for i in range(4):
        for j in range(4):
            # Derivada de Bernstein em v
            if j == 0:
                dv_bernstein = -3 * self.bernstein(2, 0, v)
            elif j == 3:
                dv_bernstein = 3 * self.bernstein(2, 2, v)
            else:
                dv_bernstein = 3 * (self.bernstein(2, j-1, v) - self.bernstein(2, j, v))
            
            peso = self.bernstein(3, i, u) * dv_bernstein
            
            resultado.x += peso * self.P[i][j].x
            resultado.y += peso * self.P[i][j].y
            resultado.z += peso * self.P[i][j].z
    
    return resultado

def normal(self, u: float, v: float) -> Ponto3D:
    """
    Vetor normal à superfície = ∂S/∂u × ∂S/∂v
    """
    du = self.derivada_u(u, v)
    dv = self.derivada_v(u, v)
    
    # Produto vetorial
    normal = Ponto3D(
        du.y * dv.z - du.z * dv.y,
        du.z * dv.x - du.x * dv.z,
        du.x * dv.y - du.y * dv.x
    )
    
    # Normaliza
    mag = (normal.x**2 + normal.y**2 + normal.z**2)**0.5
    if mag > 0:
        normal.x /= mag
        normal.y /= mag
        normal.z /= mag
    
    return normal
