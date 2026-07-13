from abc import ABC, abstractmethod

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
        else: data.update({Material.RED, rc})
        if (Material.GREEN in data.keys()): data[GREEN] += gc
        else: data.update({Material.GREEN, rg})
        if (Material.BLUE in data.keys()): data[BLUE] += bc
        else: data.update({Material.BLUE, rb})

class Phong(Shader):
    LIGHTS = 'ln'               # Quantidade de luzes pra iterar
    LIGHT_INTENSITIES = 'li'
    LIGHT_ANGLES = 'la'

    def __init__(self, kd, ks, ka): 
        self.kd, self.ks, self.ka = kd, ks, ka 

    def apply(self, data:Material): 
        if Phong.LIGHTS not in data.keys() or data[Phong.LIGHTS] == 0:
            data.update({Material.REG, 40})
            data.update({Material.GREEN, 40})
            data.update({Material.BLUE, 40})
            return

        for i in range(data[Phong.LIGHTS]):
            ambiente = (
                self.ka[0] * data[Phong.LIGHT_INTENSITIES][i][0],
                self.ka[1] * data[Phong.LIGHT_INTENSITIES][i][1],
                self.ka[2] * data[Phong.LIGHT_INTENSITIES][i][2]
            )

            difuso = (0.0, 0.0, 0.0)
            if data[Phong.LIGHT_ANGLES][i] is not None:
                prod_escalar = data[Phong.LIGHT_ANGLES]
                difuso = (
                    self.kd[0] * data[Phong.LIGHT_INTENSITIES][i][0] * prod_escalar[i],
                    self.kd[1] * data[Phong.LIGHT_INTENSITIES][i][1] * prod_escalar[i],
                    self.kd[2] * data[Phong.LIGHT_INTENSITIES][i][2] * prod_escalar[i]
                )

            data.update({Material.RED:int((difuso[0] + ambiente[0])*255)})
            data.update({Material.GREEN:int((difuso[1] + ambiente[1])*255)})
            data.update({Material.BLUE:int((difuso[2] + ambiente[2])*255)})

            break


class Toon(Shader): ...

class Outline(Shader): ...

class Bloom(Shader): ...

class Irradiance(Shader): ...

class FauxTerrain: ...