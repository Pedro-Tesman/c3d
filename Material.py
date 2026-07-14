from abc import ABC, abstractmethod
from Basics import normalizar
class Material(dict):
    """Estrutra auxiliar para carregar informações de shadering"""
    RED = 'r'
    GREEN = 'g'
    BLUE = 'b'

class ShaderList(list):
    """Lista de shaders, a serem aplicados em ordem"""
    def applyAll(self, data:Material):
        for shader in self:
            shader.apply(data)

class Shader(ABC):
    """Classe 'abstrata' representando o algorítimo de shader usado"""
    @staticmethod
    @abstractmethod
    def apply(data:Material) -> (RED, GREEN, BLUE): ...

class Flat(Shader):
    def __init__(self, red, green, blue):
        self.red, self.green, self.blue = red, green, blue 

    def apply(self, data:Material): 
        rc, gc, bc = self.red, self.green, self.blue
        if (Material.RED in data.keys()): data[RED] += rc
        else: data.update({Material.RED:rc})
        if (Material.GREEN in data.keys()): data[GREEN] += gc
        else: data.update({Material.GREEN:rg})
        if (Material.BLUE in data.keys()): data[BLUE] += bc
        else: data.update({Material.BLUE:rb})

class Phong(Shader):
    LIGHTS = 'ln'               # Quantidade de luzes pra iterar
    LIGHT_INTENSITIES = 'li'
    LIGHT_ANGLES = 'la'
    FACE_NORMAL = 'fn'
    RECEPTOR_RELATIVE_POSITION = 'rlp'
    def __init__(self, kd, ks, ka, kb=10): 
        self.kd, self.ks, self.ka, self.kb = kd, ks, ka, kb

    def apply(self, data:Material): 
        data.update({Material.RED:0})
        data.update({Material.GREEN:0})
        data.update({Material.BLUE:0})

        if Phong.LIGHTS not in data.keys() or data[Phong.LIGHTS] == 0:
            data.update({Material.REG:40})
            data.update({Material.GREEN:40})
            data.update({Material.BLUE:40})
            return

        for i in range(data[Phong.LIGHTS]):
            ambiente = (
                self.ka[0] * data[Phong.LIGHT_INTENSITIES][i][0],
                self.ka[1] * data[Phong.LIGHT_INTENSITIES][i][1],
                self.ka[2] * data[Phong.LIGHT_INTENSITIES][i][2]
            )

            difuso = (0.0, 0.0, 0.0)
            especular = (0.0, 0.0, 0.0)

            if data[Phong.LIGHT_ANGLES][i] and data[Phong.FACE_NORMAL]:
                la, fn = data[Phong.LIGHT_ANGLES][i], data[Phong.FACE_NORMAL]
                prod_escalar = max(0, la[0] * fn[0] + la[1] * fn[1] + la[2] * fn[2])
                difuso = (
                    self.kd[0] * data[Phong.LIGHT_INTENSITIES][i][0] * prod_escalar,
                    self.kd[1] * data[Phong.LIGHT_INTENSITIES][i][1] * prod_escalar,
                    self.kd[2] * data[Phong.LIGHT_INTENSITIES][i][2] * prod_escalar
                )
                R = (2 * prod_escalar * fn[0] - data[Phong.LIGHT_ANGLES][i][0],
                    2 * prod_escalar * fn[1] - data[Phong.LIGHT_ANGLES][i][1],
                    2 * prod_escalar * fn[2] - data[Phong.LIGHT_ANGLES][i][2])
                V = normalizar(*data[Phong.RECEPTOR_RELATIVE_POSITION][i])
                prod = max(0, R[0] * V[0] + R[1] * V[1] + R[2] * V[2])
                especular = (
                    self.ks[0] * data[Phong.LIGHT_INTENSITIES][i][0] * (prod ** self.kb),
                    self.ks[1] * data[Phong.LIGHT_INTENSITIES][i][1] * (prod ** self.kb),
                    self.ks[2] * data[Phong.LIGHT_INTENSITIES][i][2] * (prod ** self.kb)
                )

            data.update({Material.RED:int((difuso[0] + ambiente[0] + especular[0])*255)})
            data.update({Material.GREEN:int((difuso[1] + ambiente[1] + especular[1])*255)})
            data.update({Material.BLUE:int((difuso[2] + ambiente[2] + especular[2])*255)})


class Toon(Shader): ...

class Outline(Shader): ...

class Bloom(Shader): ...

class Irradiance(Shader): ...

class FauxTerrain: ...