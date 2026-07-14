from Basics import normalizar

class Luz():
    def __init__(self, pos:tuple(x,y,z), dir:tuple(x,y,z), intensidade:tuple(r,g,b)):
        self.__pos = pos
        self.__dir = normalizar(*dir) # Se zero, é luz de ponto
        self.__intensidade = intensidade

    @property
    def dir(self): return self.__dir
    @dir.setter
    def dir(self, other): self.__dir = normalizar(*other)

    @property
    def pos(self): return self.__pos
    @pos.setter
    def pos(self, other): self.__pos = other

    @property
    def intensidade(self): return self.__intensidade
    @intensidade.setter
    def intensidade(self, other): self.__intensidade = other


# Como não há interface para configurar iluminação, será deixada a configuração aqui
luzes = [
    Luz((0,0,0), (0,0,1), (0.5,0.5,0.5))]
# Com suporte apenas a uma luz direcional por enquanto