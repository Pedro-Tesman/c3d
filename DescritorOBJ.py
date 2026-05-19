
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
                if isinstance(forma, Ponto3D):
                    linhas.append(f"v {forma.x} {forma.y} {forma.z}")
                    linhas.append(f"p {v_count}")
                    v_count += 1
                else:
                    for vertice in forma.allPontos:
                        linhas.append(f"v {vertice.x} {vertice.y} {vertice.z}")
                        v_count += 1

                    if isinstance(forma, Polígono3D):
                        linhas.append(f"f {str(list(range(st, v_count))).replace(',', '')[1:-1]}")
                    elif isinstance(forma, Linha3D):
                        linhas.append(f"l {str(list(range(st, v_count))).replace(',', '')[1:-1]}")

        text = ""
        for linha in linhas:
            text += linha+'\n'
        return text
    
    @staticmethod
    def obj_para_objeto(obj: str) -> List[Objeto]: 
        objetos = []
        pontos = []
        objeto = None
        linhas = [linha.strip() for linha in obj.strip().split('\n')]
        for linha in linhas:
            if len(linha) == 0: continue
            if linha.startswith('#'): continue

            partes = linha.split()
            if not partes: continue
            tipo = partes[0]

            if tipo == "o":
                name = linha[2:].strip() if len(linha) > 2 else "Objeto"
                malha = Malha([])
                objeto = Objeto(malha, Ponto3D.zero(), Ponto3D.zero(), Ponto3D.one(), name)
                objetos.append(objeto)
            elif tipo == "v":
                valores = [float(n) for n in partes[1:4]]
                pontos.append(Ponto3D(*valores))
            elif tipo in ("l", "f", "p"):
                if objeto is None:
                    malha = Malha([])
                    objeto = Objeto(malha, Ponto3D.zero(), Ponto3D.zero(), Ponto3D.one(), "Objeto")
                    objetos.append(objeto)

                def parse_idx(s):
                    return int(s.split('/')[0])

                if tipo == "l":
                    indices = [parse_idx(n) for n in partes[1:]]
                    vertices = [pontos[i - 1] for i in indices]
                    objeto.malhaPura.formas.append(Linha3D(*vertices, contorno="#000000"))
                elif tipo == "f":
                    indices = [parse_idx(n) for n in partes[1:]]
                    vertices = [pontos[i - 1] for i in indices]
                    objeto.malhaPura.formas.append(Polígono3D(*vertices, contorno="#000000"))
                elif tipo == "p":
                    indices = [parse_idx(n) for n in partes[1:]]
                    for idx in indices:
                        p = pontos[idx - 1]
                        p.contorno = "#000000"
                        objeto.malhaPura.formas.append(p)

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
