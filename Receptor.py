
from Espaço import *
from ClipStrategy import *

class Receptor():
    """ Representa a "câmera" do programa, que captura os objetos visíveis
        e os projeta para formas bidimensionais a serem desenhadas pelo Canvas.
    """
    def __init__(self, pos:Ponto3D, rot:Ponto3D, esp:Espaço, cdv:float, ddv:float, tmt:float, clipStrategyReta:ClipStrategyReta, clipStrategyPoligono:ClipStrategyPoligono):
        """
            pos = Posição inicial do receptor
            rot = Rotação do programa
            esp = Instância da classe Espaço com os objetos da cena
            cdv = Campo de visão
            ddv = Distância de visão
            tmt = Tamanho da tela (ou Viewport)
            clipStrategy = Stratégia de clipagem
        """

        if type(pos) != Ponto3D: raise TypeError()
        if type(rot) != Ponto3D: raise TypeError()
        if type(esp) != Espaço: raise TypeError()
        if type(cdv) != float and type(cdv) != int: raise TypeError()
        if type(ddv) != float and type(ddv) != int: raise TypeError()
        if type(tmt) != float and type(tmt) != int: raise TypeError()
#        if not (type(clipStrategyReta) is ClipStrategyReta): raise TypeError()
#        if not (type(clipStrategyPoligono) is ClipStrategyPoligono): raise TypeError()

        self.__pos = pos
        self.__rot = rot
        self.__esp = esp
        self.__cdv = cdv
        self.__ddv = ddv
        self.__tmt = tmt
        self.__clipStrategyReta = clipStrategyReta
        self.__clipStrategyPoligono = clipStrategyPoligono


    # MOVIMENTAÇÕES
    def moveFrente(self) -> None:
        rotX = self.rot.x
        rotY = self.rot.y
        rotZ = self.rot.z

        e = 0.1
        move = (-math.sin(rotY), 0, math.cos(rotY))

        self.pos.x += 0.1*move[0]
        self.pos.y += 0.1*move[1]
        self.pos.z += 0.1*move[2]

    def worldToScreenRender(self) -> list[Forma2D]:
        objetosVistos = self.esp.objetos
        formas2D = []

        for obj in objetosVistos:
            for forma in obj.malha.formas:

                if isinstance(forma, Ponto3D):
                    self._processar_ponto(forma, obj, formas2D)
                elif isinstance(forma, Linha3D):
                    self._processar_linha(forma, obj, formas2D)
                elif isinstance(forma, Polígono3D):
                    self._processar_poligono(forma, obj, formas2D)

        formas2D.sort(key=lambda x: x[1], reverse=True)
        return [f for f, _ in formas2D]

    def _para_ppc(self, ponto: Ponto3D) -> tuple[Ponto2D, float]:
        """Converte ponto do mundo para PPC (coordenadas -1 a 1) e retorna (Ponto2D, distância)"""
        # Espaço da câmera
        p_cam = rel3(ponto - self.pos, self.rot)
        z = p_cam.z
        if z <= 0:
            return None  # atrás da câmera

        # Fator de projeção (tamanho da área de projeção na distância z)
        largura, altura = self.viewAreaAtDimesion(z)
        half_w = largura / 2
        half_h = altura / 2

        # Coordenadas PPC
        x_ppc = p_cam.x / half_w
        y_ppc = p_cam.y / half_h
        return Ponto2D(x_ppc, y_ppc), p_cam.distância(Ponto3D.zero())

    def _ppc_para_viewport(self, ponto_ppc: Ponto2D) -> Ponto2D:
        """Converte PPC (-1 a 1) para viewport (0 a 1)"""
        return Ponto2D(
            (ponto_ppc.x + 1) / 2,
            (ponto_ppc.y + 1) / 2
        )

    def _processar_ponto(self, forma: Ponto3D, obj, formas2D):
        res = self._para_ppc(forma)
        if res is None:
            return
        ponto_ppc, dist = res

        # Clipping em PPC
        if self._clip_ponto_ppc(ponto_ppc):
            ponto_view = self._ppc_para_viewport(ponto_ppc)
            formas2D.append((ponto_view, dist))

    def _processar_linha(self, forma: Linha3D, obj, formas2D):
        pontos_ppc = []
        dists = []
        for v in forma.allPontos:
            res = self._para_ppc(v)
            if res is None:
                return  # linha com ponto atrás? melhor tratar segmento a segmento
            p_ppc, d = res
            pontos_ppc.append(p_ppc)
            dists.append(d)

        # Calcula distância média para ordenação
        dist_media = sum(dists) / len(dists)

        # Segmentos da linha (considerando que linha pode ter vários pontos)
        for i in range(len(pontos_ppc)-1):
            clip_result = self.clipStrategyReta.clip(
                pontos_ppc[i], pontos_ppc[i+1]
            )
            if clip_result:
                p1_ppc, p2_ppc = clip_result
                p1_view = self._ppc_para_viewport(p1_ppc)
                p2_view = self._ppc_para_viewport(p2_ppc)

                linha2d = Linha2D(p1_view, p2_view, contorno=forma.contorno, grossura_linha=forma.grossura_linha)

                formas2D.append((linha2d, dist_media))

    def _processar_poligono(self, forma: Polígono3D, obj, formas2D):
        pontos_ppc = []
        dists = []
        for v in forma.allPontos:
            res = self._para_ppc(v)
            if res is None:
                return
            p_ppc, d = res
            pontos_ppc.append(p_ppc)
            dists.append(d)

        dist_media = sum(dists) / len(dists)

        clip_result = self.clipStrategyPoligono.clip(pontos_ppc)
        if clip_result:
            pontos_view = [self._ppc_para_viewport(p) for p in clip_result]
            poli2d = Polígono2D(*pontos_view, contorno=forma.contorno, enchimento=forma.enchimento, grossura_linha=forma.grossura_linha)
            formas2D.append((poli2d, dist_media))

    def _clip_ponto_ppc(self, ponto_ppc: Ponto2D) -> bool:
        """Clipping de ponto em PPC (janela -1 a 1)"""
        return -1 <= ponto_ppc.x <= 1 and -1 <= ponto_ppc.y <= 1

    @property
    def pos(self):
        return self.__pos
    @pos.setter
    def pos(self, value):
        self.__pos = value

    @property
    def rot(self):
        return self.__rot
    @rot.setter
    def rot(self, value):
        self.__rot = value

    @property
    def esp(self):
        return self.__esp
    @esp.setter
    def esp(self, value):
        self.__esp = value

    @property
    def cdv(self):
        return self.__cdv
    @cdv.setter
    def cdv(self, value):
        self.__cdv = value

    @property
    def ddv(self):
        return self.__ddv
    @ddv.setter
    def ddv(self, value):
        self.__ddv = value

    @property
    def tmt(self):
        return self.__tmt
    @tmt.setter
    def tmt(self, value):
        self.__tmt = value

    @property
    def clipStrategyReta(self):
        return self.__clipStrategyReta
    @clipStrategyReta.setter
    def clipStrategyReta(self, value):
        self.__clipStrategyReta = value

    @property
    def clipStrategyPoligono(self):
        return self.__clipStrategyPoligono
    @clipStrategyPoligono.setter
    def clipStrategyPoligono(self, value):
        self.__clipStrategyPoligono = value

    @property
    def view(self):
        """ Polígono representando o campo de visão do receptor """
        rectXm = self.pos.x-self.tmt
        rectXM = self.pos.x+self.tmt
        rectYm = self.pos.y-self.tmt
        rectYM = self.pos.y+self.tmt
        rectZm = self.pos.z
        rectZM = self.pos.z

        rectXm_= self.pos.x-self.tmt*self.cdv*self.ddv
        rectXM_= self.pos.x+self.tmt*self.cdv*self.ddv
        rectYm_= self.pos.y-self.tmt*self.cdv*self.ddv
        rectYM_= self.pos.y+self.tmt*self.cdv*self.ddv
        rectZm_= self.pos.z+self.ddv
        rectZM_= self.pos.z+self.ddv

        return Polígono3D(
            Ponto3D((rectXm), (rectYm), (rectZm )),
            Ponto3D((rectXm), (rectYM), (rectZm )),
            Ponto3D((rectXM), (rectYM), (rectZM )),
            Ponto3D((rectXM), (rectYm), (rectZM )),

            Ponto3D((rectXm_), (rectYm_), (rectZm_)),
            Ponto3D((rectXm_), (rectYM_), (rectZm_)),
            Ponto3D((rectXM_), (rectYM_), (rectZM_)),
            Ponto3D((rectXM_), (rectYm_), (rectZM_)),
            )

    def viewAreaAtDimesion(self, distance):
        """ Representa a proporção do objeto em relação a distância dele da câmera. """
        if distance < 0:
            distance = math.copysign(distance,1)
            distance = 0.000000000001 / distance

        return self.tmt*self.cdv*distance, self.tmt*self.cdv*distance

    def dist_media(self, pos, pontos) -> float:
        """ Determina a distância média da forma para ordenar seu desenho no Canvas """
        média = Ponto3D(0,0,0)
        for ponto in pontos:
            média += ponto
        média = Ponto3D(média.x/len(pontos),média.y/len(pontos),média.z/len(pontos))

        return média.distância(pos)

