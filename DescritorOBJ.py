
import os
from typing import List, Tuple, Optional, Union
from Geometrics import Ponto3D, Ponto2D, Linha3D, Polígono3D, Forma3D
from Malha import Malha, Superficie3D, SBezier3D, SBSpline3D
from Objeto import Objeto
from Espaço import Espaço
from Material import ShaderList, Phong, Material
class DescritorOBJ:
    """
    Classe para ler/escrever arquivos no formato Wavefront .obj.

    Extensão para superfícies:
        surf bezier <gpoints> i1 i2 ... iN2
        surf bspline <gpoints> i1 i2 ... iN2

    Suporta matrizes de controle de 4x4 (16 índices) até 20x20 (400 índices).
    Para matrizes maiores que 4x4, o SGI subdivide automaticamente em
    retalhos 4x4 usando janela deslizante.

    Cada linha 'surf' referencia N2 vértices (por índice 1-based, igual a 'f').
    Todos os retalhos de um mesmo objeto 'o' com o mesmo tipo/gpoints são
    agrupados em uma única SBezier3D (ou SBSpline3D).
    """

    @staticmethod
    def objetos_para_obj(objetos: List[Objeto]) -> str:
        linhas = []
        v_count = 1

        for objeto in objetos:
            linhas.append(f"o {objeto.label}")
            malha = objeto.malha  # malha transformada

            # --- Superfície ---
            if isinstance(malha, Superficie3D):
                tipo_surf = "bspline" if isinstance(malha, SBSpline3D) else "bezier"
                gp = malha.gpoints
                for retalho in malha.retalhos:
                    indices = []
                    for linha_ctrl in retalho:
                        for p in linha_ctrl:
                            linhas.append(f"v {p.x} {p.y} {p.z}")
                            indices.append(v_count)
                            v_count += 1
                    idx_str = " ".join(str(i) for i in indices)
                    linhas.append(f"surf {tipo_surf} {gp} {idx_str}")
                continue

            # --- Malha normal ---
            for forma in malha.formas:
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

        return "\n".join(linhas) + "\n"

    @staticmethod
    def obj_para_objeto(obj: str) -> List[Objeto]:
        objetos = []
        pontos = []          # pool global de vértices (1-indexed)
        objeto = None        # objeto corrente
        # Para agrupar retalhos de superfície pendentes do objeto corrente:
        _surf_pendentes: dict = {}  # {tipo: {"gpoints": int, "retalhos": [...]}}

        def _flush_superficies():
            """Cria objetos de superfície para os grupos pendentes."""
            if not _surf_pendentes or objeto is None:
                return
            for tipo_key, info in _surf_pendentes.items():
                gp = info["gpoints"]
                retalhos = info["retalhos"]
                if tipo_key == "bezier":
                    sup = SBezier3D(*retalhos, gpoints=gp, contorno="#4488FF")
                else:
                    sup = SBSpline3D(*retalhos, gpoints=gp, contorno="#4488FF")
                # Substitui a malha vazia do objeto pai pela superfície
                objeto._Objeto__malha = sup
            _surf_pendentes.clear()

        def _novo_objeto(name: str):
            nonlocal objeto
            _flush_superficies()
            malha = Malha([])
            objeto = Objeto(malha, Ponto3D.zero(), Ponto3D.zero(), Ponto3D.one(), name)
            objetos.append(objeto)

        linhas_texto = [l.strip() for l in obj.strip().split('\n')]

        for linha in linhas_texto:
            if not linha or linha.startswith('#'):
                continue

            partes = linha.split()
            if not partes:
                continue
            tipo = partes[0]

            if tipo == "o":
                name = linha[2:].strip() if len(linha) > 2 else "Objeto"
                _novo_objeto(name)

            elif tipo == "v":
                valores = [float(n) for n in partes[1:4]]
                pontos.append(Ponto3D(*valores))

            elif tipo == "surf":
                # surf <tipo> <gpoints> i1 i2 ... iN2
                # Mínimo 19 partes (3 + 16 índices para 4x4)
                if len(partes) < 19:
                    continue
                if objeto is None:
                    _novo_objeto("Superficie")
                tipo_surf = partes[1]          # "bezier" ou "bspline"
                gp = int(partes[2])
                all_indices = [int(s.split('/')[0]) for s in partes[3:]]
                n_indices = len(all_indices)

                # Detecta dimensão da matriz: N2 índices -> NxN
                import math
                n = int(round(math.sqrt(n_indices)))
                if n * n != n_indices or n < 4 or n > 20:
                    # Fallback: tenta usar apenas os primeiros 16 (4x4)
                    if n_indices >= 16:
                        n = 4
                        all_indices = all_indices[:16]
                    else:
                        continue

                pts_flat = [pontos[i - 1] for i in all_indices]

                # Constrói a matriz NxN
                matriz = [pts_flat[r * n:(r + 1) * n] for r in range(n)]

                # Subdivide em retalhos 4x4 com janela deslizante
                for ri in range(n - 3):
                    for rj in range(n - 3):
                        retalho = []
                        for di in range(4):
                            linha_ret = []
                            for dj in range(4):
                                linha_ret.append(matriz[ri + di][rj + dj])
                            retalho.append(linha_ret)

                        key = tipo_surf
                        if key not in _surf_pendentes:
                            _surf_pendentes[key] = {"gpoints": gp, "retalhos": []}
                        _surf_pendentes[key]["retalhos"].append(retalho)

            elif tipo in ("l", "f", "p"):
                if objeto is None:
                    _novo_objeto("Objeto")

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

        # Gera um shader padrão para os objetos, já que não foi implementado descritor para
        # arquivos de material (.mtl). Será um Phong amarelo básico
        for objeto in objetos:
            objeto.malhaPura.shader = ShaderList([Phong((0.5, 0.5, 0.05),(0.1, 0.1, 0.1),(0.05, 0.05, 0))])

        # Garante que as superfícies do último objeto sejam criadas
        _flush_superficies()

        # Remove objetos-placeholder (Malha vazia) criados como pai das superfícies
        # (esses placeholders têm malha Malha pura e nenhuma forma, e seu label
        #  é duplicado pelo objeto superfície gerado em _flush_superficies)
        nomes_superficie = {o.label for o in objetos if isinstance(o.malhaPura, Superficie3D)}
        resultado = [
            o for o in objetos
            if not (isinstance(o.malhaPura, Malha)
                    and not isinstance(o.malhaPura, Superficie3D)
                    and len(o.malhaPura.formas) == 0
                    and o.label in nomes_superficie)
        ]

        return resultado

    @staticmethod
    def ler_arquivo_obj(path: str, espaco: Optional[Espaço] = None) -> List[Objeto]:
        if not os.path.exists(path):
            return []

        try:
            with open(path, 'r', encoding='utf-8') as arquivo:
                conteudo = arquivo.read()

            objs = DescritorOBJ.obj_para_objeto(conteudo)

            if espaco:
                for o in objs:
                    espaco.addObjeto(o)

            return objs
        except Exception as exc:
            print(f"[DescritorOBJ] Erro ao ler '{path}': {exc}")
            return []

    @staticmethod
    def escrever_arquivo_obj(path: str, espaco: Optional[Espaço] = None) -> List[Objeto]:
        if espaco:
            with open(path, 'w', encoding='utf-8') as arquivo:
                arquivo.write(DescritorOBJ.objetos_para_obj(espaco.objetos))
            return espaco.objetos
        return []
