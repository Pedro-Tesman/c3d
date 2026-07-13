import copy
import math
from Malha import *
from Geometrics import rot_eixo_arbitrario

class Objeto():
    """ Um objeto da cena. É composto basicamente de uma malha, isto é, um conjunto
        de formas3D, e um conjunto de transformadas a serem aplicadas nessa malha a fim
        de modificar sua aparência na cena. 
    """
    def __init__(self, malha:Malha, posicao:Ponto3D, rotacao:Ponto3D, escala:Ponto3D, label:str="Label"):
        if not isinstance(malha, Malha): raise TypeError("malha deve ser Malha ou subclasse")
        if not isinstance(posicao, Ponto3D): raise TypeError()
        if not isinstance(rotacao, Ponto3D): raise TypeError()
        if not isinstance(escala, Ponto3D): raise TypeError()
        if type(label) != str: raise TypeError()

        self.__malha = malha
        self.__posicao = posicao
        self.__rotacao = rotacao
        self.__escala = escala
        self.__label = label

    @property
    def malha(self):
        """ Retorna a malha já transformada """
        from Malha import Superficie3D

        # Caso especial: superfície com múltiplos retalhos
        if isinstance(self.__malha, Superficie3D):
            sup = copy.deepcopy(self.__malha)
            # Aplica transformação em cada ponto de controle dos retalhos
            for retalho in sup.retalhos:
                for linha in retalho:
                    for vertice in linha:
                        vertice_escalado = vertice * self.escala
                        vertice_rotacionado = rel3(vertice_escalado, self.rotacao)
                        nvertice = self.posicao + vertice_rotacionado
                        vertice.x, vertice.y, vertice.z = nvertice.x, nvertice.y, nvertice.z
            return sup

        nmalha = Malha([], self.malhaPura.shader)

        for forma in self.__malha.formas:
            forma_ = copy.deepcopy(forma)

            for vertice in forma_.allPontosR:
                vertice_escalado = vertice * self.escala

                vertice_rotacionado = rel3(vertice_escalado, self.rotacao)

 
                nvertice = self.posicao + vertice_rotacionado

                vertice.x, vertice.y, vertice.z = (nvertice.x, nvertice.y, nvertice.z)

            nmalha.formas.append(forma_)

        return nmalha

    @malha.setter
    def malha(self, value):
        self.__malha = value

    @property
    def malhaPura(self):
        """ Retorna a malha sem transformações """
        return self.__malha

    @property
    def posicao(self):
        return self.__posicao
    @posicao.setter
    def posicao(self, value):
        self.__posicao = value

    @property
    def rotacao(self):
        return self.__rotacao
    @rotacao.setter
    def rotacao(self, value):
        self.__rotacao = value

    @property
    def escala(self):
        return self.__escala
    @escala.setter
    def escala(self, value):
        self.__escala = value

    @property
    def label(self):
        return self.__label
    @label.setter
    def label(self, value):
        self.__label = value


    def apply_changes(self, queue: list):
        for entry in queue:
            tipo = entry[0]
            vals = entry[1]

            if tipo == "Posição":
                v0, v1, v2 = vals
                self.posicao.x += v0
                self.posicao.y += v1
                self.posicao.z += v2

            elif tipo == "Rotação":
                v0, v1, v2 = vals
                self.rotacao.x += v0
                self.rotacao.y += v1
                self.rotacao.z += v2

            elif tipo == "Escala":
                v0, v1, v2 = vals
                self.escala.x *= v0
                self.escala.y *= v1
                self.escala.z *= v2

            elif tipo == "Rotação Eixo":
                # vals = (px, py, pz, dx, dy, dz, angulo_graus)
                px, py, pz, dx, dy, dz, angulo_graus = vals
                angulo_rad = math.radians(angulo_graus)

                eixo_ponto = Ponto3D(px, py, pz)
                eixo_dir   = Ponto3D(dx, dy, dz)

                if isinstance(self.malhaPura, Superficie3D):
                    # Aplica em pontos de controle dos retalhos
                    for retalho in self.malhaPura.retalhos:
                        for linha in retalho:
                            for vertice in linha:
                                novo = rot_eixo_arbitrario(vertice, eixo_ponto, eixo_dir, angulo_rad)
                                vertice.x, vertice.y, vertice.z = novo.x, novo.y, novo.z
                else:
                    # Aplica a rotação em cada vértice da malha pura
                    for forma in self.malhaPura.formas:
                        for vertice in forma.allPontosR:
                            novo = rot_eixo_arbitrario(vertice, eixo_ponto, eixo_dir, angulo_rad)
                            vertice.x, vertice.y, vertice.z = novo.x, novo.y, novo.z


"""
    def apply_changes(self, queue: list):
        import math
        from Geometrics import rel3, Ponto3D
 
        escala  = self.escala
        rotacao = self.rotacao
 
        identity_scale = (escala.x  == 1.0 and escala.y  == 1.0 and escala.z  == 1.0)
        identity_rot   = (rotacao.x == 0.0 and rotacao.y == 0.0 and rotacao.z == 0.0)
 
        if not (identity_scale and identity_rot):
            for forma in self.malhaPura.formas:
                for ponto in forma.allPontos:
                    p_scaled  = Ponto3D(ponto.x * escala.x,
                                        ponto.y * escala.y,
                                        ponto.z * escala.z)
                    p_rotated = rel3(p_scaled, rotacao)
                    ponto.x, ponto.y, ponto.z = p_rotated.x, p_rotated.y, p_rotated.z
 
            self.escala  = Ponto3D(1.0, 1.0, 1.0)
            self.rotacao = Ponto3D(0.0, 0.0, 0.0)
 
        soma_x = soma_y = soma_z = 0
        total_pontos = 0
 
        for forma in self.malhaPura.formas:
            for ponto in forma.allPontos:
                soma_x += ponto.x
                soma_y += ponto.y
                soma_z += ponto.z
                total_pontos += 1
 
        if total_pontos == 0:
            return
 
        cx = soma_x / total_pontos
        cy = soma_y / total_pontos
        cz = soma_z / total_pontos
 
        for tipo, (v0, v1, v2) in queue:
 
            if tipo == "Posição":
                cx += v0
                cy += v1
                cz += v2
 
            for forma in self.malhaPura.formas:
                for ponto in forma.allPontos:
 
                    if tipo == "Posição":
                        ponto.x += v0
                        ponto.y += v1
                        ponto.z += v2

                        self.posicao.x += v0
                        self.posicao.y += v1
                        self.posicao.z += v2
 
                    elif tipo == "Escala":
                        ponto.x = cx + (ponto.x - cx) * v0
                        ponto.y = cy + (ponto.y - cy) * v1
                        ponto.z = cz + (ponto.z - cz) * v2

                        self.rotacao.x += v0
                        self.rotacao.y += v1
                        self.rotacao.z += v2
 
                    elif tipo == "Rotação":
                        ponto_temp = Ponto3D(ponto.x - cx,
                                             ponto.y - cy,
                                             ponto.z - cz)
 
                        rx = math.radians(v0)
                        ry = math.radians(v1)
                        rz = math.radians(v2)
                        p_rot = rel3(ponto_temp, Ponto3D(rx, ry, rz))
 
                        ponto.x = p_rot.x + cx
                        ponto.y = p_rot.y + cy
                        ponto.z = p_rot.z + cz

                        self.escala.x *= v0
                        self.escala.y *= v1
                        self.escala.z *= v2
"""
