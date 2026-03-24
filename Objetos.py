import math
from Malha import *
from Objeto import *
from Geometrics import *

quadrado_impossivel = Malha([Polígono3D(
            Ponto3D(-2,-2, 0),
            Ponto3D(-2,2, 0),
            Ponto3D(2,2, 0),
            Ponto3D(2,-2, 0),
            contorno="#FF0000",
            enchimento="#00FFFF"
            )])

quase_pentagono = Malha([Polígono3D(
            Ponto3D(-1,-1, 0),
            Ponto3D(-2,2, 0),
            Ponto3D(0,4, 0),
            Ponto3D(2,2, 0),
            Ponto3D(1,-1, 0),
            )])

triangulo_isoceles = Malha([Polígono3D(
            Ponto3D(-1, 0, 0),
            Ponto3D(1, 0, 0),
            Ponto3D(1, 1, 0),
            )])

linha_transcedental = Malha([Linha3D(
            Ponto3D(0, 0, 0),
            Ponto3D(1, 0, 0),
            Ponto3D(1, 1, 0),
            Ponto3D(1, 1, 1),
            )])

cubao = Malha([Polígono3D(
            Ponto3D(-2, -2, 0),
            Ponto3D(-2, 2, 0),
            Ponto3D(2, -2, 0),
            Ponto3D(2, 2, 1),
            )])

ponto_final = Malha([Ponto3D(0,0,0)])
curva_idônea = Malha([SBSpline3D(
    Ponto3D(0,0,0),
    Ponto3D(1,3,4),
    Ponto3D(1,0,4),
    Ponto3D(-4,2,-2),
    Ponto3D(0,2,4),
    contorno="#FF0245", gpoints=20)])
superficie_agua = SBezier3D([[
        Ponto3D(0,0,0), Ponto3D(1,0,0), Ponto3D(2,0,0), Ponto3D(3,0,0)],[
        Ponto3D(0,1,0), Ponto3D(1,1,1), Ponto3D(2,1,1), Ponto3D(3,1,0)],[
        Ponto3D(0,2,0), Ponto3D(1,2,1), Ponto3D(2,2,1), Ponto3D(3,2,0)],[
        Ponto3D(0,3,0), Ponto3D(1,3,0), Ponto3D(2,3,0), Ponto3D(3,3,0)]], 
        gpoints=10
)

obj = Objeto(quadrado_impossivel, Ponto3D(2,2,2), Ponto3D.zero(), Ponto3D.one(), label="Quadrado impossivel")
obj1 = Objeto(quase_pentagono, Ponto3D.zero(), Ponto3D(0,math.pi/4,math.pi/4), Ponto3D(1,1,1), label="Quase pentagono")
obj2 = Objeto(triangulo_isoceles, Ponto3D.one()*7, Ponto3D(0,math.pi/4,0), Ponto3D(2,1,1), label="Triangulo isoceles")
obj3 = Objeto(linha_transcedental, Ponto3D(-5,0,0), Ponto3D.zero(), Ponto3D.one(), label="Linha transcedental")
obj4 = Objeto(ponto_final, Ponto3D(0,5,0), Ponto3D.zero(), Ponto3D.one(), label="Ponto final")
obj5 = Objeto(superficie_agua, Ponto3D(-4,5,0), Ponto3D.zero(), Ponto3D.one(), label="Curva idônea")

objetos = [obj, obj1, obj2, obj3, obj4, obj5]
