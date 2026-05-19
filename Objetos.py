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
            contorno="#000000"
            )])

triangulo_isoceles = Malha([Polígono3D(
            Ponto3D(-1, 0, 0),
            Ponto3D(1, 0, 0),
            Ponto3D(1, 1, 0),
            contorno="#000000"
            )])

linha_transcedental = Malha([Linha3D(
            Ponto3D(0, 0, 0),
            Ponto3D(1, 0, 0),
            Ponto3D(1, 1, 0),
            Ponto3D(1, 1, 1),
            grossura_linha=5,
            contorno="#000000"
            )])

cubao = Malha([Polígono3D(
            Ponto3D(-2, -2, 0),
            Ponto3D(-2, 2, 0),
            Ponto3D(2, -2, 0),
            Ponto3D(2, 2, 1),
            )])

ponto_final = Malha([Ponto3D(0,0,0)])

curva_idônea = Malha([BSpline3D(
    Ponto3D(0,0,0),
    Ponto3D(1,3,4),
    Ponto3D(1,0,4),
    Ponto3D(-4,2,-2),
    Ponto3D(0,2,4),
    contorno="#FF0245", gpoints=20)])

curva_idônea2 = Malha([Bezier3D(
    Ponto3D(0,0,0),
    Ponto3D(1,3,4),
    Ponto3D(1,0,4),
    Ponto3D(-4,2,-2),
    Ponto3D(0,2,4),
    contorno="#FF0245", gpoints=20,
    grossura_linha=5)])

grande_bezier = Malha([Bezier3D(
    Ponto3D(-0.8,  0.0, 0.0),  # P0: Início do Segmento 1
    Ponto3D(-0.5,  0.6, 0.0),  # P1: Controle do Segmento 1
    Ponto3D(-0.2,  0.6, 0.0),  # P2: Controle do Segmento 1
    
    Ponto3D( 0.0,  0.0, 0.0),  # P3: ÂNCORA (Fim do Seg 1 / Início do Seg 2)
    
    Ponto3D( 0.2, -0.6, 0.0),  # P4: Controle do Segmento 2
    Ponto3D( 0.5, -0.6, 0.0),  # P5: Controle do Segmento 2
    Ponto3D( 0.8,  0.0, 0.0),  # P6: Fim do Segmento 2
    contorno="#00ff00", gpoints=20,
    grossura_linha=2
    )])

grande_spline = Malha([BSpline3D(
    Ponto3D(-0.8,  0.0, 0.0),  # P0: Início do Segmento 1
    Ponto3D(-0.5,  0.6, 0.0),  # P1: Controle do Segmento 1
    Ponto3D(-0.2,  0.6, 0.0),  # P2: Controle do Segmento 1
    
    Ponto3D( 0.0,  0.0, 0.0),  # P3: ÂNCORA (Fim do Seg 1 / Início do Seg 2)
    
    Ponto3D( 0.2, -0.6, 0.0),  # P4: Controle do Segmento 2
    Ponto3D( 0.5, -0.6, 0.0),  # P5: Controle do Segmento 2
    Ponto3D( 0.8,  0.0, 0.0),  # P6: Fim do Segmento 2
    contorno="#00ff00", gpoints=20,
    grossura_linha=2
    )])


obj = Objeto(quadrado_impossivel, Ponto3D(2,2,2), Ponto3D.zero(), Ponto3D.one(), label="Quadrado impossivel")
obj1 = Objeto(quase_pentagono, Ponto3D.zero(), Ponto3D(0,math.pi/4,math.pi/4), Ponto3D.one(), label="Quase pentagono")
obj2 = Objeto(triangulo_isoceles, Ponto3D.one()*7, Ponto3D(0,math.pi/4,0), Ponto3D(2,1,1), label="Triangulo isoceles")
obj3 = Objeto(linha_transcedental, Ponto3D(-5,0,0), Ponto3D.zero(), Ponto3D.one(), label="Linha transcedental")
obj4 = Objeto(ponto_final, Ponto3D(0,5,0), Ponto3D.zero(), Ponto3D.one(), label="Ponto final")
obj5 = Objeto(curva_idônea, Ponto3D(-4,5,0), Ponto3D.zero(), Ponto3D.one(), label="Curva idônea")
obj6 = Objeto(curva_idônea2, Ponto3D(-4,5,0), Ponto3D.zero(), Ponto3D.one(), label="Curva idônea2")
obj7 = Objeto(grande_bezier, Ponto3D(0, 0, -4), Ponto3D.zero(), Ponto3D.one(), label="Grande Curva Bezier!!")
obj8 = Objeto(grande_spline, Ponto3D(4, 0, -4), Ponto3D.zero(), Ponto3D.one(), label="Grande Curva Spline!!")


objetos = [obj, obj1, obj2, obj3, obj4, obj5, obj6, obj7, obj8]

