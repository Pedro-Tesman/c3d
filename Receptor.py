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

    def worldToScreenRender(self) -> list[Forma2D]:
        """
            Responsável por transformar os objetos do mundo tridimensional no
            seu campo de visão em uma representação dele sobre sua tela bidimensional.
        """
        objetosVistos = self.esp.objetos
#        for object in self.esp.objetos:
#            for forma in object.malha.formas:
#                for vértice in forma.allPontos:
#                    if Polígono3D.estáEmÁrea(self.view, vértice):
#                        objetosVistos.append(object)
#                        break

        formas2D = [] # lista de tupla (forma2D, distância), ordenada no final 
        for object in objetosVistos:
            for forma in object.malha.formas:
                if type(forma) == Ponto3D:
                    posRelV = rel3(forma - self.pos, self.rot) 
                    pontoRel = Ponto2D((posRelV.x/self.viewAreaAtDimesion(posRelV.z)[0]+0.5), (posRelV.y/self.viewAreaAtDimesion(posRelV.z)[1]+0.5))

                    clipResult = self.clip_ponto(pontoRel)
                    if clipResult != None: formas2D.append((pontoRel, self.dist_media(self.pos, [forma])))
                elif type(forma) == Linha3D:
                    pontos2d = []
                    for vértice in forma.allPontos: 
                        posRelV = rel3(vértice - self.pos, self.rot)
                        posiçãoRel = Ponto2D((posRelV.x/self.viewAreaAtDimesion(posRelV.z)[0]+0.5), (posRelV.y/self.viewAreaAtDimesion(posRelV.z)[1]+0.5))
                        pontos2d.append(posiçãoRel)

                    for i in range(len(pontos2d)-1):
                        clipResult = self.clipStrategyReta.clip(pontos2d[i], pontos2d[i+1])
                        if clipResult != None: 
                            lc = Linha2D(*clipResult, contorno=forma.contorno)
                            formas2D.append((lc, self.dist_media(self.pos, (forma.allPontos[i], forma.allPontos[i+1]))))
                elif type(forma) == Polígono3D:
                    pontos2d = []
                    for vértice in forma.allPontos: 
                        posRelV = rel3(vértice - self.pos, self.rot)
                        posiçãoRel = Ponto2D((posRelV.x/self.viewAreaAtDimesion(posRelV.z)[0]+0.5), (posRelV.y/self.viewAreaAtDimesion(posRelV.z)[1]+0.5))
                        pontos2d.append(posiçãoRel)

                    clipResult = self.clipStrategyPoligono.clip(pontos2d)
                    if clipResult != None: 
                        poli = Polígono2D(*clipResult, contorno=forma.contorno, enchimento=forma.enchimento)
                        formas2D.append((poli, self.dist_media(self.pos, forma.allPontos)))
                else:
                    print(f"Ignorando objeto desconhecido!") 
                    continue

        formas2D.sort(key=lambda tupla : tupla[1], reverse=True)

        return [obj[0] for obj in formas2D]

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

        return self.tmt*self.cdv*distance - (-self.tmt*self.cdv*distance), self.tmt*self.cdv*distance - (-self.tmt*self.cdv*distance)

    def dist_media(self, pos, pontos) -> float:
        """ Determina a distância média da forma para ordenar seu desenho no Canvas """
        média = Ponto3D(0,0,0)
        for ponto in pontos:
            média += ponto
        média = Ponto3D(média.x/len(pontos),média.y/len(pontos),média.z/len(pontos))

        return média.distância(pos)

    def clip_ponto(self, ponto):
        """Verifica se ponto está dentro da window"""
        x_min, y_min = 0,0
        x_max, y_max = 1,1
    
        if (x_min <= ponto.x <= x_max and 
            y_min <= ponto.y <= y_max):
            return ponto  # Visível
        return None  # Invisível