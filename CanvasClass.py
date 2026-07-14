import tkinter as tk
from Geometrics import *
from Basics import *
from typing import *
from math import inf
from Style import *
from Material import *
from Luz import *

from PIL import Image, ImageTk

VIEWPORT_MARGIN = 40
HANDLE_SIZE = 4  # metade do lado do quadrado dos handles

class Canvas(tk.Canvas):
    """ Classe que representa a janela do programa """
    def __init__(self, app, bg=None, highlightthickness=None, width=300,height=300,widthfb=300,heightfb=300) -> None:
        super().__init__(app,width=width,height=height, bg=bg, highlightthickness=highlightthickness)
        self.__width = width
        self.__height = height

        self.__framebuffer = Framebuffer(widthfb, heightfb)
        self.__frame = None

        # Dados da última renderização (para hit-test de seleção)
        self._last_formas = []
        self._last_owners = []
        self._selected_obj = None

        self.pack()

    def _vp_x(self, x: float) -> float:
        m = VIEWPORT_MARGIN
        return int(m + x/self.__framebuffer.width * (self.__width - 2 * m))

    def _vp_y(self, y: float) -> float:
        m = VIEWPORT_MARGIN
        return int(m + y/self.__framebuffer.height * (self.__height - 2 * m))

    def _draw_viewport_border(self) -> None:
        m = VIEWPORT_MARGIN

        self.create_rectangle(
                0, 0, self.__width, self.__height,
                outline="#1a1c1f", fill=BG_CANVAS
        )

        self.create_rectangle(
                m, m, self.__width - m, self.__height - m,
                outline="#3a4f7a", width=2, dash=(8,4)
        )

        lbl_style = {"font": ("JetBrains Mono", 7), "fill": "#3a4f7a"}
        self.create_text(m + 4, m + 6, text="(-1,+1)", anchor=tk.NW, **lbl_style)
        self.create_text(self.__width - m - 4, m + 6, text="(+1,+1)", anchor=tk.NE, **lbl_style)
        self.create_text(m + 4, self.__height - m - 6, text="(-1,-1)", anchor=tk.SW, **lbl_style)
        self.create_text(self.__width - m - 4, self.__height - m - 6, text="(+1,-1)", anchor=tk.SE, **lbl_style)

    def drawn(self, formas, owners, normas, vectors, pos) -> None:
        self._draw_viewport_border()
        if owners is None:
            owners = [None] * len(formas) if formas else []
        self._last_formas = formas if formas else []
        self._last_owners = owners
        self.draw(formas, owners, normas, vectors, pos)
        self._draw_selection()

    def draw(self, formas:list, owners, normas, vectors, pos) -> None:
        if not isinstance(formas, list):
            raise TypeError("Formas não é uma lista")

        self.__framebuffer.limpar()

        for i in range(len(formas)):
            forma, owner, normal, vector = formas[i], owners[i], normas[i], vectors
            positions = []
            for ponto in forma.allPontos:
                positions.append((
                    int((1-ponto.x)*(self.__framebuffer.width-1)),
                    int((ponto.y)*(self.__framebuffer.height-1)),
                    ponto.z
                    ))
            # [print(i.x,i.y,i.z) for i in forma.allPontos]
            if isinstance(forma, Ponto3D):
                cx, cy, cz = positions[0]
                cor = forma.contorno or "#ffffff"
                self.__framebuffer.esboçar_pixel(cx,cy, cz, self.hex2tuple(cor))

            elif isinstance(forma, Polígono3D):
                mat = Material()
                mat.update({
                    Phong.LIGHTS:len(luzes), 
                    Phong.LIGHT_ANGLES:[luz.dir for luz in luzes], 
                    Phong.FACE_NORMAL:(normal.x,normal.y,normal.z), 
                    Phong.LIGHT_INTENSITIES:[(0.4,0.4,0.4)], 
                    Phong.RECEPTOR_RELATIVE_POSITION:vector})

                owner.malhaPura.shader.applyAll(mat)
                cor = (max(0,min(255,mat[Material.RED])), max(0,min(255,mat[Material.GREEN])), max(0,min(255,mat[Material.BLUE])))
                self.__framebuffer.esboçar_poligono_com_z(positions, cor)

            elif isinstance(forma, Linha3D):
                self.__framebuffer.esboçar_linha(positions[0][0], positions[0][1], positions[0][2], positions[1][0], positions[1][1], positions[1][2], self.hex2tuple(cor)) # TODO: ta feio isso aq. dar suporte a multilinha

        dados = []
        for i in self.__framebuffer.frame:
            for j in i:
                for k in j:
                    dados.append(k)

        self.__frameImage = Image.frombytes('RGB', (self.__framebuffer.width, self.__framebuffer.height), bytes(bytearray(dados))).resize((self.width-VIEWPORT_MARGIN*2, self.height-VIEWPORT_MARGIN*2), Image.Resampling.NEAREST).rotate(90, expand=True)
        self.frame = ImageTk.PhotoImage(self.__frameImage)

        self.create_image(VIEWPORT_MARGIN,VIEWPORT_MARGIN, image=self.frame, anchor="nw")

    def _draw_selection(self) -> None:
        """Desenha outline tracejado amarelo + handles de vértice para o objeto selecionado."""
        if self._selected_obj is None:
            return

        SEL_COLOR = "#FFD700"
        SEL_WIDTH_EXTRA = 2

        for forma, owner in zip(self._last_formas, self._last_owners):
            if owner is not self._selected_obj:
                continue

            positions = []
            for ponto in forma.allPontos:
                positions.append(self._vp_x(ponto.x))
                positions.append(self._vp_y(ponto.y))

            # Outline tracejado (camada abaixo)
            if isinstance(forma, Polígono2D):
                base_w = forma.grossura_linha if forma.grossura_linha else 1
                self.create_polygon(*positions,
                                    outline=SEL_COLOR, fill="",
                                    width=base_w + SEL_WIDTH_EXTRA,
                                    dash=(6, 4))
            elif isinstance(forma, Linha2D):
                base_w = forma.grossura_linha if forma.grossura_linha else 1
                self.create_line(*positions,
                                 fill=SEL_COLOR,
                                 width=base_w + SEL_WIDTH_EXTRA,
                                 dash=(6, 4))

            # Handles de vértice (quadradinhos preenchidos)
            hs = HANDLE_SIZE
            for i in range(0, len(positions), 2):
                cx, cy = positions[i], positions[i+1]
                self.create_rectangle(cx - hs, cy - hs, cx + hs, cy + hs,
                                      outline=SEL_COLOR, fill=SEL_COLOR)

    # ---- Hit-test ------------------------------------------------
    def hit_test(self, sx: int, sy: int, threshold: float = 8.0):
        """Dado um ponto de tela (sx, sy), retorna o Objeto mais próximo ou None.
        Procura de trás para frente (último desenhado = mais no topo)."""

        # Percorre de trás pra frente (objetos desenhados por último estão na frente)
        for i in range(len(self._last_formas) - 1, -1, -1):
            forma = self._last_formas[i]
            owner = self._last_owners[i]
            if owner is None:
                continue

            positions = []
            for ponto in forma.allPontos:
                positions.append(self._vp_x(ponto.x))
                positions.append(self._vp_y(ponto.y))

            if isinstance(forma, Polígono2D):
                if self._point_in_polygon(sx, sy, positions):
                    return owner
                # Também verificar proximidade das arestas
                if self._near_polyline(sx, sy, positions, closed=True, threshold=threshold):
                    return owner
            elif isinstance(forma, Linha2D):
                if self._near_polyline(sx, sy, positions, closed=False, threshold=threshold):
                    return owner
            elif isinstance(forma, Ponto2D):
                cx, cy = positions[0], positions[1]
                if (sx - cx)**2 + (sy - cy)**2 <= threshold**2:
                    return owner

        return None

    @staticmethod
    def _point_in_polygon(px, py, positions):
        """Ray-casting para verificar se (px,py) está dentro do polígono."""
        n = len(positions) // 2
        inside = False
        j = n - 1
        for i in range(n):
            xi, yi = positions[i*2], positions[i*2+1]
            xj, yj = positions[j*2], positions[j*2+1]
            if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi) + xi):
                inside = not inside
            j = i
        return inside

    @staticmethod
    def _near_polyline(px, py, positions, closed=False, threshold=8.0):
        """Verifica se (px,py) está próximo de algum segmento da polilinha."""
        n = len(positions) // 2
        segments = n if closed else n - 1
        for i in range(segments):
            x1, y1 = positions[(i*2) % len(positions)], positions[(i*2+1) % len(positions)]
            x2, y2 = positions[((i+1)*2) % len(positions)], positions[((i+1)*2+1) % len(positions)]
            dist = Canvas._dist_point_segment(px, py, x1, y1, x2, y2)
            if dist <= threshold:
                return True
        return False

    @staticmethod
    def _dist_point_segment(px, py, x1, y1, x2, y2):
        """Distância de um ponto a um segmento de reta."""
        dx, dy = x2 - x1, y2 - y1
        if dx == 0 and dy == 0:
            return ((px - x1)**2 + (py - y1)**2) ** 0.5
        t = max(0, min(1, ((px - x1)*dx + (py - y1)*dy) / (dx*dx + dy*dy)))
        proj_x = x1 + t * dx
        proj_y = y1 + t * dy
        return ((px - proj_x)**2 + (py - proj_y)**2) ** 0.5

    @property
    def selected_obj(self):
        return self._selected_obj

    @selected_obj.setter
    def selected_obj(self, obj):
        self._selected_obj = obj

    @property
    def width(self): return self.__width
    @property
    def height(self): return self.__height

    def drawn_pixel(self, x, y, t, color):
        self.create_rectangle(x,y,x+t,y+t,fill=color,outline=color)

    @staticmethod
    def hex2tuple(hex:str) -> tuple[int,int,int]:
        r = hex[1] + hex[2]
        g = hex[3] + hex[4]
        b = hex[5] + hex[6] # d o r

        return (int(r, 16), int(g, 16), int(b, 16))

    @staticmethod
    def tuple2hex(tuple) -> str:
        r = format(tuple[0], '02x')
        g = format(tuple[1], '02x')
        b = format(tuple[2], '02x')

        return '#' + r + g + b

class Framebuffer:
    def __init__(self, largura, altura): 
        self.__frame = [[(0, 0, 0) for _ in range(altura)] for _ in range(largura)]
        self.__zbuffer = [[float('inf') for _ in range(altura)] for _ in range(largura)]
        self.__largura = largura
        self.__altura = altura

    def limpar(self): 
        for i in range(self.__largura): 
            for j in range(self.__altura):
                self.__frame[i][j] = (0, 0, 0)
                self.__zbuffer[i][j] = float('inf')

    def esboçar_pixel(self, x, y, cor):
        x = int(round(x))
        y = int(round(y))
        if 0 <= x < self.__largura and 0 <= y < self.__altura:
            self.__frame[x][y] = (cor[0], cor[1], cor[2])

    def esboçar_pixel_com_z(self, x, y, z, cor):
        x = int(round(x))
        y = int(round(y))
        if 0 <= x < self.__largura and 0 <= y < self.__altura:
            if z < self.__zbuffer[x][y]:
                self.__frame[x][y] = (cor[0], cor[1], cor[2])
                self.__zbuffer[x][y] = z

    def esboçar_linha(self, x1, y1, x2, y2, cor):
        dx = abs(x2 - x1)
        dy = abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        erro = dx - dy

        x, y = x1, y1
        while True:
            self.esboçar_pixel(x, y, cor)
            if x == x2 and y == y2:
                break
            e2 = 2 * erro
            if e2 > -dy:
                erro -= dy
                x += sx
            if e2 < dx:
                erro += dx
                y += sy

    def esboçar_linha_com_z(self, x1, y1, z1, x2, y2, z2, cor):
        dx = abs(x2 - x1)
        dy = abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        erro = dx - dy

        x, y = x1, y1
        z = z1
        comprimento = max(dx, dy) + 1
        dz = (z2 - z1) / comprimento if comprimento > 0 else 0

        while True:
            self.esboçar_pixel_com_z(x, y, z, cor)
            if x == x2 and y == y2:
                break
            e2 = 2 * erro
            if e2 > -dy:
                erro -= dy
                x += sx
            if e2 < dx:
                erro += dx
                y += sy
            z += dz

    def esboçar_poligono(self, vertices, cor):
        if len(vertices) < 3:
            return
        
        y_min = int(min(v[1] for v in vertices))
        y_max = int(max(v[1] for v in vertices))

        for y in range(y_min, y_max + 1):
            interseccoes = []

            for i in range(len(vertices)):
                v1 = vertices[i]
                v2 = vertices[(i + 1) % len(vertices)]

                if (v1[1] <= y < v2[1]) or (v2[1] <= y < v1[1]):
                    if v2[1] - v1[1] == 0:
                        continue
                    
                    t = (y - v1[1]) / (v2[1] - v1[1])
                    x = v1[0] + t * (v2[0] - v1[0])
                    interseccoes.append(x)

            interseccoes.sort()
            for i in range(0, len(interseccoes) - 1, 2):
                x1 = int(interseccoes[i])
                x2 = int(interseccoes[i + 1])
                for x in range(x1, x2 + 1):
                    self.esboçar_pixel(x, y, cor)

    def esboçar_poligono_com_z(self, vertices, cor):
        if len(vertices) < 3:
            return
        
        y_min = int(min(v[1] for v in vertices))
        y_max = int(max(v[1] for v in vertices))

        for y in range(y_min, y_max + 1):
            interseccoes = []

            for i in range(len(vertices)):
                v1 = vertices[i]
                v2 = vertices[(i + 1) % len(vertices)]

                if (v1[1] <= y < v2[1]) or (v2[1] <= y < v1[1]):
                    if v2[1] - v1[1] == 0:
                        continue
                    
                    t = (y - v1[1]) / (v2[1] - v1[1])
                    x = v1[0] + t * (v2[0] - v1[0])
                    z = v1[2] + t * (v2[2] - v1[2])
                    interseccoes.append((x, z))

            interseccoes.sort(key=lambda p: p[0])
            
            for i in range(0, len(interseccoes) - 1, 2):
                x1, z1 = interseccoes[i]
                x2, z2 = interseccoes[i + 1]
                
                for x in range(int(x1), int(x2) + 1):
                    t = (x - x1) / (x2 - x1) if (x2 - x1) != 0 else 0
                    z = z1 + t * (z2 - z1)
                    self.esboçar_pixel_com_z(x, y, z, cor)

    def esboçar_triangulo_com_z(self, v0, v1, v2, cor):
        if v0[1] > v1[1]: v0, v1 = v1, v0
        if v0[1] > v2[1]: v0, v2 = v2, v0
        if v1[1] > v2[1]: v1, v2 = v2, v1
        
        y_min = int(v0[1])
        y_max = int(v2[1])
        
        for y in range(y_min, y_max + 1):
            arestas = []
            
            for a, b in [(v0, v1), (v1, v2), (v2, v0)]:
                if (a[1] <= y < b[1]) or (b[1] <= y < a[1]):
                    if a[1] != b[1]:
                        t = (y - a[1]) / (b[1] - a[1])
                        x = a[0] + t * (b[0] - a[0])
                        z = a[2] + t * (b[2] - a[2])
                        arestas.append((x, z))
            
            if len(arestas) < 2:
                continue
            
            arestas.sort(key=lambda p: p[0])
            
            x_esq, z_esq = arestas[0]
            x_dir, z_dir = arestas[-1]
            
            for x in range(int(x_esq), int(x_dir) + 1):
                t = (x - x_esq) / (x_dir - x_esq) if (x_dir - x_esq) != 0 else 0
                z = z_esq + t * (z_dir - z_esq)
                self.esboçar_pixel_com_z(x, y, z, cor)

    @property
    def frame(self): return self.__frame

    @property
    def zbuffer(self): return self.__zbuffer

    @property
    def width(self): return self.__largura

    @property
    def height(self): return self.__altura