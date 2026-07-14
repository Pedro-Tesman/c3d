
from Espaço import *
from ClipStrategy import *

class Receptor():
    """ Representa a "câmera" do programa, que captura os objetos visíveis
        e os projeta para formas bidimensionais a serem desenhadas pelo Canvas.
    """
    def __init__(self, pos:Ponto3D, rot:Ponto3D, esp:Espaço, cdv:float, ddv:float, tmt:float, clipStrategyReta:ClipStrategyReta, clipStrategyPoligono:ClipStrategyPoligono):
        """
            pos             = Posição inicial do receptor (equivale ao VRP)
            rot             = Rotação do programa (ao final, VPN = (0,0,1))
            esp             = Instância da classe Espaço com os objetos da cena
            cdv             = Campo de visão (controla grande-angular/teleobjetiva)
            ddv             = Distância de visão
            tmt             = Tamanho da tela (ou Viewport)
            clipStrategy    = Stratégia de clipagem
        """

        if type(pos) != Ponto3D: raise TypeError("Posição deve ser do tipo Ponto3D")
        if type(rot) != Ponto3D: raise TypeError("Rotação deve ser do tipo Ponto3D")
        if type(esp) != Espaço: raise TypeError("Espaço deve ser do tipo Espaço")
        if type(cdv) != float and type(cdv) != int: raise TypeError("Campo de visão deve ser do tipo float ou int")
        if type(ddv) != float and type(ddv) != int: raise TypeError("Distância de visão deve ser do tipo float ou int")
        if type(tmt) != float and type(tmt) != int: raise TypeError("Tamanho da tela deve ser do tipo float ou int")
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

        # Modo de projeção: 'perspectiva' ou 'ortogonal'
        self.__projection_mode = 'perspectiva'


    # MOVIMENTAÇÕES
    def direction_forward(self) -> Ponto3D:
        """Vetor unitário na direção para onde a câmera olha."""
        return rel3(Ponto3D(0, 0, 1), Ponto3D(-self.rot.x, -self.rot.y, -self.rot.z))

    def direction_right(self) -> Ponto3D:
        """Vetor unitário para a direita da câmera."""
        return rel3(Ponto3D(-1, 0, 0), Ponto3D(-self.rot.x, -self.rot.y, -self.rot.z))

    def direction_up(self) -> Ponto3D:
        """Vetor unitário para cima da câmera."""
        return rel3(Ponto3D(0, 1, 0), Ponto3D(-self.rot.x, -self.rot.y, -self.rot.z))

    def mover(self, direcao: str, passo: float = 0.3) -> None:
        """Move a câmera na direção indicada, relativa à sua orientação."""
        if direcao == 'w':      d = self.direction_forward() * passo
        elif direcao == 's':    d = self.direction_forward() * (-passo)
        elif direcao == 'a':    d = self.direction_right()   * (-passo)
        elif direcao == 'd':    d = self.direction_right()   * passo
        elif direcao == 'e':    d = self.direction_up()      * passo
        elif direcao == 'q':    d = self.direction_up()      * (-passo)
        else: return
        self.pos = self.pos + d

    def worldToScreenRender(self) -> tuple[list[Forma2D], list, list]:
        """
        Retorna (lista_formas_2d, lista_owner, lista_normais) onde owner[i] 
        é o Objeto de formas[i] e lista_normais[i] é a normal da forma[i]
        """
        objetosVistos = self.esp.objetos
        formas2D = []  # (forma3d [2d + distancia], obj)

        for obj in objetosVistos:
            for forma in obj.malha.formas:
                if isinstance(forma, Ponto3D):
                    self._processar_ponto(forma, obj, formas2D)
                elif isinstance(forma, Linha3D):
                    self._processar_linha(forma, obj, formas2D)
                elif isinstance(forma, Polígono3D):
                    self._processar_poligono(forma, obj, formas2D)

        formas  = [f for f, _, _, _, _ in formas2D]
        owners  = [o for _, o, _, _, _ in formas2D]
        normas  = [n for _, _, n, _, _ in formas2D]
        relpos  = [r for _, _, _, r, _ in formas2D]
        pos     = [p for _, _, _, _, p in formas2D]

        return formas, owners, normas, relpos, pos

    def _para_ppc(self, ponto: Ponto3D) -> tuple[Ponto3D, float]:
        """Converte ponto do mundo para PPC (coordenadas -1 a 1) e retorna Ponto3D(POnto2D, distância).

        Suporta dois modos:
          - 'perspectiva' : projeção perspectiva (COP no pos da câmera; área varia com z)
          - 'ortogonal'   : projeção paralela ortogonal (raios paralelos ao eixo Z da câmera)
        """
        # Transforma para o SRC (Sistema de Referência da Câmera).
        # Após esta transformação o VPN é (0,0,1), ou seja, paralelo ao eixo Z.
        p_cam = rel3(ponto - self.pos, self.rot)
        z = p_cam.z
        if z <= 0:
            return None  # atrás do plano próximo da câmera

        if self.__projection_mode == 'ortogonal':
            # -- Projeção Paralela Ortogonal ---------------------------------
            # Ignora z: projeta X e Y diretamente (raios paralelos a Z)
            escala = self.tmt * self.cdv
            if escala < 1e-10:
                return None
            x_ppc = p_cam.x / escala
            y_ppc = p_cam.y / escala
        else:
            # -- Projeção Perspectiva (COP = posição da câmera) --------------
            # A área de projeção cresce proporcionalmente a z (divisão por z)
            largura, altura = self.viewAreaAtDimesion(z)
            half_w = largura / 2
            half_h = altura / 2
            x_ppc = p_cam.x / half_w
            y_ppc = p_cam.y / half_h

        return Ponto3D(x_ppc, y_ppc, p_cam.distância(Ponto3D.zero()))

    def _ppc_para_viewport(self, ponto_ppc: Ponto3D) -> Ponto3D:
        """Converte PPC (-1 a 1) para viewport (0 a 1)"""
        return Ponto3D(
            (ponto_ppc.x + 1) / 2,
            (ponto_ppc.y + 1) / 2,
            ponto_ppc.z
        )

    def _processar_ponto(self, forma: Ponto3D, obj, formas2D):
        res = self._para_ppc(forma)
        if res is None:
            return
        ponto_ppc, dist = res

        # Clipping em PPC
        if self._clip_ponto_ppc(ponto_ppc):
            ponto_view = self._ppc_para_viewport(ponto_ppc)
            relcam = self.pos - forma.allPontos[0]
            formas2D.append((ponto_view, obj, None, (relcam.x, relcam.y, relcam.z), (ponto_view.x, ponto_view.y, ponto_view.z)))

    def _processar_linha(self, forma: Linha3D, obj, formas2D):
        pontos_ppc = []
        for v in forma.allPontos:
            res = self._para_ppc(v)
            if res is None:
                return  # linha com ponto atrás? melhor tratar segmento a segmento
            p_ppc = res
            pontos_ppc.append(p_ppc)

        # Segmentos da linha (considerando que linha pode ter vários pontos)
        for i in range(len(pontos_ppc)-1):
            clip_result = self.clipStrategyReta.clip(
                pontos_ppc[i], pontos_ppc[i+1]
            )

            if clip_result:
                p1_ppc, p2_ppc = clip_result
                p1_view = self._ppc_para_viewport(p1_ppc)
                p2_view = self._ppc_para_viewport(p2_ppc)

                linha2d = Linha3D(p1_view, p2_view, contorno=forma.contorno, grossura_linha=forma.grossura_linha)

                midpos = (p1_view + p2_view)/2
                relcam = self.pos - forma.allPontos[0]
                formas2D.append((linha2d, obj, None, (relcam.x, relcam.y, relcam.z), midpos))

    def _processar_poligono(self, forma: Polígono3D, obj, formas2D):
        pontos_ppc = []
        for v in forma.allPontos:
            res = self._para_ppc(v)
            if res is None:
                return
            p_ppc = res
            pontos_ppc.append(p_ppc)

        clip_result = self.clipStrategyPoligono.clip(pontos_ppc)
        if clip_result:
            pontos_view = [self._ppc_para_viewport(p) for p in clip_result]
            poli2d = Polígono3D(*pontos_view, contorno=forma.contorno, enchimento=forma.enchimento, grossura_linha=forma.grossura_linha)
            
            midpos = Ponto3D.zero()
            for pos in pontos_view: midpos = midpos + pos
            midpos/len(pontos_view)
            relcam = self.pos - forma.allPontos[0]
            formas2D.append((poli2d, obj, forma.calcular_normal(), (relcam.x, relcam.y, relcam.z), (midpos.x,midpos.y,midpos.z)))

    def _clip_ponto_ppc(self, ponto_ppc: Ponto3D) -> bool:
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
    def projection_mode(self) -> str:
        """Modo de projeção: 'perspectiva' ou 'ortogonal'."""
        return self.__projection_mode

    @projection_mode.setter
    def projection_mode(self, value: str):
        if value not in ('perspectiva', 'ortogonal'):
            raise ValueError("projection_mode deve ser 'perspectiva' ou 'ortogonal'")
        self.__projection_mode = value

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

