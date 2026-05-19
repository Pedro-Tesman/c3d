import tkinter as tk
from Geometrics import *
from Basics import *
from typing import *

from Style import *

VIEWPORT_MARGIN = 40
HANDLE_SIZE = 4  # metade do lado do quadrado dos handles

class Canvas(tk.Canvas):
    """ Classe que representa a janela do programa """
    def __init__(self, app, bg=None, highlightthickness=None, width=700,height=700) -> None:
        super().__init__(app,width=width,height=height, bg=bg, highlightthickness=highlightthickness)
        self.__width = width
        self.__height = height

        # Dados da última renderização (para hit-test de seleção)
        self._last_formas = []
        self._last_owners = []
        self._selected_obj = None

        self.pack()

    def _vp_x(self, x: float) -> float:
        m = VIEWPORT_MARGIN
        return m + (1.0 - x) * (self.__width - 2 * m)

    def _vp_y(self, y: float) -> float:
        m = VIEWPORT_MARGIN
        return m + (1.0 - y) * (self.__height - 2 * m)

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

    def drawn(self, formas, owners=None) -> None:
        self._draw_viewport_border()
        if owners is None:
            owners = [None] * len(formas) if formas else []
        self._last_formas = formas if formas else []
        self._last_owners = owners
        if formas:
            self.draw(formas)
            self._draw_selection()

    def draw(self, formas: list) -> None:
        if not isinstance(formas, list):
            raise TypeError("Formas não é uma lista")
 
        for forma in formas:
            positions = []
            for ponto in forma.allPontos:
                positions.append(self._vp_x(ponto.x))
                positions.append(self._vp_y(ponto.y))
 
            if isinstance(forma, Ponto2D):
                cx, cy = positions[0], positions[1]
                cor = forma.contorno or "#ffffff"
                self.create_oval(cx - 3, cy - 3, cx + 3, cy + 3,
                                 outline=cor, fill=cor)
 
            elif isinstance(forma, Polígono2D):
                outline = forma.contorno or ""
                fill    = forma.enchimento or ""
                self.create_polygon(*positions,
                                    outline=outline, fill=fill,
                                    width=forma.grossura_linha)
 
            elif isinstance(forma, Linha2D):
                self.create_line(*positions,
                                 fill=forma.contorno or "#ffffff",
                                 width=forma.grossura_linha)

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

    # ──── Hit-test ────────────────────────────────────────────────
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
