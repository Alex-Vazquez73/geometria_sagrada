"""Dibujo de rosas planetarias.

Render 'densidad': cada línea entre planetas se muestrea a paso constante y se
acumula en un histograma 2D (como un datashader casero). La acumulación se
comprime con un mapeo logarítmico y se le añade un halo (bloom). Resultado:
imágenes luminosas de alta resolución en las que se ve dónde se superponen
miles de líneas.
Render 'lineas': LineCollection vectorial, ideal para SVG/PDF.
"""
from __future__ import annotations

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection

try:
    from scipy.ndimage import gaussian_filter
except ImportError:  # el halo es opcional
    gaussian_filter = None

from .efemerides import PLANETAS, posiciones, fecha_a_jd
from .temas import tema, FUENTES

plt.rcParams["font.family"] = FUENTES


# ---------------------------------------------------------------- geometría
def segmentos(interior: str, exterior: str, inicio: str, anios: float, n_lineas: int,
              modelo: str = "kepler"):
    """Extremos de las líneas interior→exterior y sus tiempos (JD)."""
    jd0 = fecha_a_jd(inicio)
    jd = jd0 + np.linspace(0.0, anios * 365.25, n_lineas)
    A = posiciones(interior, jd, modelo)[:, :2]
    B = posiciones(exterior, jd, modelo)[:, :2]
    return A, B, jd


def conjunciones(interior: str, exterior: str, jd: np.ndarray, modelo: str = "kepler"):
    """Instantes (aprox.) de conjunción heliocéntrica dentro de la ventana jd."""
    t = np.linspace(jd[0], jd[-1], max(4000, 40 * len(jd)))
    A = posiciones(interior, t, modelo)
    B = posiciones(exterior, t, modelo)
    dif = np.unwrap(np.arctan2(A[:, 1], A[:, 0]) - np.arctan2(B[:, 1], B[:, 0]))
    vueltas = np.floor(dif / (2 * np.pi))
    idx = np.nonzero(np.diff(vueltas) != 0)[0]
    return t[idx]


# ---------------------------------------------------------------- render
def acumular(A, B, colores, extent, px, ds_px=0.5):
    """Rasteriza segmentos A→B en un acumulador RGB + conteo."""
    (x0, x1, y0, y1) = extent
    escala = px / (x1 - x0)
    L = np.hypot(*(B - A).T) * escala                  # longitud en píxeles
    n = np.maximum(2, np.ceil(L / ds_px).astype(int))
    idx = np.repeat(np.arange(len(A)), n)
    inicio = np.repeat(np.cumsum(n) - n, n)
    s = (np.arange(n.sum()) - inicio + 0.5) / n[idx]
    P = A[idx] + s[:, None] * (B - A)[idx]
    bins = [np.linspace(x0, x1, px + 1), np.linspace(y0, y1, px + 1)]
    cnt, _, _ = np.histogram2d(P[:, 0], P[:, 1], bins=bins)
    rgb = np.stack([np.histogram2d(P[:, 0], P[:, 1], bins=bins, weights=colores[idx, i])[0]
                    for i in range(3)], axis=-1)
    return cnt.T[::-1], rgb.transpose(1, 0, 2)[::-1]


def tonemap(cnt, rgb, t, exposicion=1.0, gamma=0.85, halo=0.35, sigma_halo=6.0, suavizado=0.6):
    """Acumulación → imagen RGB final según el tema (aditivo o sustractivo)."""
    if gaussian_filter is not None and suavizado > 0:
        cnt = gaussian_filter(cnt, suavizado)
        rgb = np.stack([gaussian_filter(rgb[..., i], suavizado) for i in range(3)], -1)
    color = rgb / np.maximum(cnt, 1e-9)[..., None]
    ref = np.percentile(cnt[cnt > 0], 99.5) if np.any(cnt > 0) else 1.0
    v = np.clip(np.log1p(exposicion * cnt / ref * 20) / np.log1p(20), 0, 1) ** gamma
    luz = color * v[..., None]
    if gaussian_filter is not None and halo > 0:
        luz = luz + halo * np.stack([gaussian_filter(luz[..., i], sigma_halo) for i in range(3)], -1)
    fondo = np.array(t["fondo_rgb"])
    if t["mezcla"] == "aditivo":
        img = fondo + luz
    else:  # tinta sobre papel
        tinta = np.clip(luz, 0, 1)
        img = fondo * (1 - v[..., None] * 0.92) + tinta * 0.92 * v[..., None] * 0.35
    return np.clip(img, 0, 1)


def imagen_rosa(interior, exterior, inicio, anios, n_lineas, px=1600, modelo="kepler",
                nombre_tema="nocturno", margen=1.06, **tm):
    """Devuelve (imagen RGB, extent, A, B, jd) para un par."""
    t = tema(nombre_tema)
    A, B, jd = segmentos(interior, exterior, inicio, anios, n_lineas, modelo)
    R = margen * max(np.abs(np.vstack([A, B])).max(), 1e-3)
    extent = (-R, R, -R, R)
    colores = t["cmap"](np.linspace(0, 1, len(A)))[:, :3]
    cnt, rgb = acumular(A, B, colores, extent, px)
    return tonemap(cnt, rgb, t, **tm), extent, A, B, jd


def dibujar_orbitas(ax, claves, inicio, color, alpha=0.18, lw=0.6, modelo="kepler"):
    for k in claves:
        T = PLANETAS[k].periodo_dias
        jd = fecha_a_jd(inicio) + np.linspace(0, T, 721)
        P = posiciones(k, jd, modelo)
        ax.plot(P[:, 0], P[:, 1], color=color, alpha=alpha, lw=lw, zorder=3)


def lineas_vectoriales(ax, A, B, cmap, lw=0.35, alpha=0.35):
    segs = np.stack([A, B], axis=1)
    lc = LineCollection(segs, colors=cmap(np.linspace(0, 1, len(A))), linewidths=lw, alpha=alpha)
    ax.add_collection(lc)
