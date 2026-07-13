import math
from Malha import *
from Objeto import *
from Geometrics import *

quadrado_impossivel = Malha([Polígono3D(
            Ponto3D(-2,-2, 0),
            Ponto3D(-2,2, 0),
            Ponto3D(2,2, 0),
            Ponto3D(2,-2, 0),
            )],ShaderList([Phong((0.2,0.2,0.2),(0.3,0.3,0.3),(0.1,0.1,0.1))]))

quase_pentagono = Malha([Polígono3D(
            Ponto3D(-1,-1, 0),
            Ponto3D(-2,2, 0),
            Ponto3D(0,4, 0),
            Ponto3D(2,2, 0),
            Ponto3D(1,-1, 0),
            enchimento="#FFFF00"
            )],ShaderList([Phong((0.2,0.2,0.2),(0.3,0.3,0.3),(0.1,0.1,0.1))]))

# triangulo_isoceles = Malha([Polígono3D(
#             Ponto3D(-1, 0, 0),
#             Ponto3D(1, 0, 0),
#             Ponto3D(1, 1, 0),
#             contorno="#000000"
#             )],ShaderList([Phong((0.2,0.2,0.2),(0.3,0.3,0.3),(0.1,0.1,0.1))]))

# linha_transcedental = Malha([Linha3D(
#             Ponto3D(0, 0, 0),
#             Ponto3D(1, 0, 0),
#             Ponto3D(1, 1, 0),
#             Ponto3D(1, 1, 1),
#             grossura_linha=5,
#             contorno="#000000"
#             )],ShaderList([Phong(0.2,0.3,0.1)]))

# cubao = Malha([Polígono3D(
#             Ponto3D(-2, -2, 0),
#             Ponto3D(-2, 2, 0),
#             Ponto3D(2, -2, 0),
#             Ponto3D(2, 2, 1),
#             )],ShaderList([Phong(0.2,0.3,0.1)]))

# ponto_final = Malha([Ponto3D(0,0,0)])

# curva_idônea = Malha([BSpline3D(
#     Ponto3D(0,0,0),
#     Ponto3D(1,3,4),
#     Ponto3D(1,0,4),
#     Ponto3D(-4,2,-2),
#     Ponto3D(0,2,4),
#     contorno="#FF0245", gpoints=20)])

# curva_idônea2 = Malha([Bezier3D(
#     Ponto3D(0,0,0),
#     Ponto3D(1,3,4),
#     Ponto3D(1,0,4),
#     Ponto3D(-4,2,-2),
#     Ponto3D(0,2,4),
#     contorno="#FF0245", gpoints=20,
#     grossura_linha=5)])

# grande_bezier = Malha([Bezier3D(
#     Ponto3D(-0.8,  0.0, 0.0),  # P0: Início do Segmento 1
#     Ponto3D(-0.5,  0.6, 0.0),  # P1: Controle do Segmento 1
#     Ponto3D(-0.2,  0.6, 0.0),  # P2: Controle do Segmento 1
    
#     Ponto3D( 0.0,  0.0, 0.0),  # P3: ÂNCORA (Fim do Seg 1 / Início do Seg 2)
    
#     Ponto3D( 0.2, -0.6, 0.0),  # P4: Controle do Segmento 2
#     Ponto3D( 0.5, -0.6, 0.0),  # P5: Controle do Segmento 2
#     Ponto3D( 0.8,  0.0, 0.0),  # P6: Fim do Segmento 2
#     contorno="#00ff00", gpoints=20,
#     grossura_linha=2
#     )])

# grande_spline = Malha([BSpline3D(
#     Ponto3D(-0.8,  0.0, 0.0),  # P0: Início do Segmento 1
#     Ponto3D(-0.5,  0.6, 0.0),  # P1: Controle do Segmento 1
#     Ponto3D(-0.2,  0.6, 0.0),  # P2: Controle do Segmento 1
    
#     Ponto3D( 0.0,  0.0, 0.0),  # P3: ÂNCORA (Fim do Seg 1 / Início do Seg 2)
    
#     Ponto3D( 0.2, -0.6, 0.0),  # P4: Controle do Segmento 2
#     Ponto3D( 0.5, -0.6, 0.0),  # P5: Controle do Segmento 2
#     Ponto3D( 0.8,  0.0, 0.0),  # P6: Fim do Segmento 2
#     contorno="#00ff00", gpoints=20,
#     grossura_linha=2
#     )])


obj = Objeto(quadrado_impossivel, Ponto3D.zero(), Ponto3D.zero(), Ponto3D.one(), label="Quadrado impossivel")
obj2 = Objeto(quase_pentagono, Ponto3D.zero(), Ponto3D(90,0,0), Ponto3D.one(), label="Quase pentágono")

objetos = [obj, obj2]
