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
