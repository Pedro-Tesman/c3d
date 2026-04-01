
import os
from typing import List, Tuple, Optional, Union
from Geometrics import Ponto3D, Ponto2D, Linha3D, Polígono3D, Forma3D
from Malha import Malha
from Objeto import Objeto
from Espaço import Espaço

class DescritorOBJ:
    """
    Classe para ler/escrever arquivos no formato Wavefront .obj
    """
    @staticmethod
    def objetos_para_obj(objetos: List[Objeto]) -> str: 
        linhas = [] 
        v_count = 1

        for objeto in objetos:
            linhas.append(f"o {objeto.label}")
            for forma in objeto.malha.formas:
                st = v_count
                for vertice in forma.allPontos:
                    linhas.append(f"v {vertice.x} {vertice.y} {vertice.z}")
                    v_count += 1

                if type(forma) == Linha3D:
                    linhas.append(f"l {str(list(range(st, v_count))).replace(",", "")[1:-1]}")
                if type(forma) == Polígono3D:
                    linhas.append(f"f {str(list(range(st, v_count))).replace(",", "")[1:-1]}")

        text = ""
        for linha in linhas:
            text += linha+'\n'
        return text
    @staticmethod
    def obj_para_objeto(obj: str) -> List[Objeto]: 
        objetos = []
        pontos = []
        linhas = [linha.strip() for linha in obj.strip().split('\n')]
        for linha in linhas:
            if len(linha) == 0: continue

            match linha[0]:
                case "o": 
                    name = linha[1:]
                    malha = Malha([])
                    objeto = Objeto(malha, Ponto3D.zero(), Ponto3D.zero(), Ponto3D.one(), name)
                    objetos.append(objeto)
                case "v": 
                    valores = [float(n) for n in linha[2:].split(" ")]
                    pontos.append(Ponto3D(*valores))
                case "l": 
                    valores = [pontos[int(n)-1] for n in linha[2:].split(" ")]
                    objeto.malhaPura.formas.append(Linha3D(*valores))
                case "f": 
                    valores = [pontos[int(n)-1] for n in linha[2:].split(" ")]
                    objeto.malhaPura.formas.append(Polígono3D(*valores))
                case "g": ...
                case "#": ...

        return objetos

    @staticmethod
    def ler_arquivo_obj(path: str, espaco: Optional[Espaço] = None) -> List[Objeto]:
        if not os.path.exists(path):
            return []

        try:
            with open(path, 'r', encoding='utf-8') as arquivo:
                conteudo = arquivo.read()

            objs = DescritorOBJ.obj_para_objeto(conteudo)

            if espaco:
                for obj in objs:
                    espaco.addObjeto(obj)

            return objs
        except:
            return []

    @staticmethod
    def escrever_arquivo_obj(path: str, espaco: Optional[Espaço] = None) -> List[Objeto]:
        if espaco:
            with open(path, 'w', encoding='utf-8') as arquivo:
                arquivo.write(DescritorOBJ.objetos_para_obj(espaco.objetos))
            return espaco.objetos
        return []

