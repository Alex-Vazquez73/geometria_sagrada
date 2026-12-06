"""Temas visuales. Cada tema define fondo, tinta y el degradado temporal.

El color de cada línea codifica el TIEMPO (de la primera a la última línea), así
que se usan mapas de luminosidad monótona: lo claro es lo reciente.

'aditivo' = la luz se suma sobre fondo oscuro (como una foto de larga exposición).
'sustractivo' = la tinta se acumula sobre papel claro (apto para imprimir).
"""
import numpy as np
import matplotlib
from matplotlib.colors import LinearSegmentedColormap, to_rgb

TEMAS = {
    "nocturno": dict(
        fondo="#07080f", texto="#e9e6dc", texto_2="#9a978d", orbita="#ffffff",
        mezcla="aditivo",
        degradado=("plasma", 0.12, 0.97),
        series=["#338ced", "#e76624", "#00a888"], destacado="#f2d27a", rejilla="#24273a",
        leyenda_tiempo="de oscuro a claro",
    ),
    "pergamino": dict(
        fondo="#f4efe3", texto="#2a2620", texto_2="#6f675a", orbita="#2a2620",
        mezcla="sustractivo",
        degradado=["#1d3557", "#3b2f63", "#7a2e3b"],
        series=["#257de0", "#f47230", "#00b894"], destacado="#9c4a1a", rejilla="#e2dccd",
        leyenda_tiempo="del azul al rojo",
    ),
    "aurora": dict(
        fondo="#020c0c", texto="#e3f2ee", texto_2="#8fb3aa", orbita="#bfe9df",
        mezcla="aditivo",
        degradado=("viridis", 0.25, 1.0),
        series=["#338ced", "#e76624", "#00a888"], destacado="#ff8fc7", rejilla="#14302b",
        leyenda_tiempo="de oscuro a claro",
    ),
}

import matplotlib.font_manager as _fm

_DISPONIBLES = {f.name for f in _fm.fontManager.ttflist}


def _primera(*opciones):
    """Primera fuente instalada de la lista (Mac, Windows o Linux)."""
    return [f for f in opciones if f in _DISPONIBLES] + ["DejaVu Sans"]


FUENTES = _primera("Inter", "Helvetica Neue", "Segoe UI", "Arial")
FUENTE_TITULO = _primera("Inter Display Light", "Inter Light", "Helvetica Neue", "Segoe UI Light", "Arial")[0]


def tema(nombre: str) -> dict:
    t = dict(TEMAS[nombre])
    d = t["degradado"]
    if isinstance(d, tuple):  # (mapa perceptualmente uniforme, desde, hasta): luminosidad monótona = tiempo
        base = matplotlib.colormaps[d[0]]
        t["cmap"] = LinearSegmentedColormap.from_list(nombre, base(np.linspace(d[1], d[2], 256)))
    else:
        t["cmap"] = LinearSegmentedColormap.from_list(nombre, [to_rgb(c) for c in d])
    t["fondo_rgb"] = to_rgb(t["fondo"])
    return t
