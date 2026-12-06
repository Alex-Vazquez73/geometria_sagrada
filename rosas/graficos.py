"""Geometría y render de las rosas planetarias.

Cuatro modos de dibujo, todos reducidos a una lista de segmentos A→B:

  lineas       la línea entre los dos planetas cada N días (la rosa clásica)
  relativa     la trayectoria de un planeta visto desde el otro (p. ej. Venus
               visto desde la Tierra: los 5 bucles retrógrados)
  punto_medio  la curva que describe el punto medio de esa línea
  conjunciones el polígono estrellado de las conjunciones, ciclo tras ciclo

Dos formas de render:

  densidad  cada segmento se muestrea a paso constante y se acumula en un
            histograma 2D (la idea de datashader). La acumulación se comprime
            con un mapeo logarítmico y se le añade un halo: parece una foto de
            larga exposición. Ideal para PNG de alta resolución.
  vector    LineCollection de matplotlib: líneas nítidas para SVG/PDF.
"""
from __future__ import annotations

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection

try:
    from scipy.ndimage import gaussian_filter
except ImportError:  # sin scipy no hay halo ni suavizado, pero todo funciona
    gaussian_filter = None

from .efemerides import PLANETAS, posiciones, fecha_a_jd
from .temas import FUENTES

plt.rcParams["font.family"] = FUENTES
plt.rcParams["svg.fonttype"] = "none"

MODOS = ("lineas", "relativa", "punto_medio", "conjunciones")


# ──────────────────────────────────────────────────────────────── geometría
def tiempos(inicio: str, anios: float, paso_dias: float) -> np.ndarray:
    jd0 = fecha_a_jd(inicio)
    n = max(2, int(anios * 365.25 / paso_dias) + 1)
    return jd0 + np.linspace(0.0, anios * 365.25, n)


def conjunciones(interior: str, exterior: str, jd: np.ndarray, modelo: str = "kepler") -> np.ndarray:
    """Instantes de conjunción heliocéntrica (misma longitud) dentro de la ventana jd."""
    n = int(max(4000, 40 * (jd[-1] - jd[0]) / PLANETAS[interior].periodo_dias))
    t = np.linspace(jd[0], jd[-1], n)
    A = posiciones(interior, t, modelo)
    B = posiciones(exterior, t, modelo)
    dif = np.unwrap(np.arctan2(A[:, 1], A[:, 0]) - np.arctan2(B[:, 1], B[:, 0]))
    vueltas = np.floor(dif / (2 * np.pi))
    idx = np.nonzero(np.diff(vueltas) != 0)[0]
    # refinamiento lineal entre las dos muestras que encierran el cruce
    d0, d1 = dif[idx] - 2 * np.pi * vueltas[idx + 1], dif[idx + 1] - 2 * np.pi * vueltas[idx + 1]
    f = np.where(d1 != d0, -d0 / (d1 - d0), 0.5)
    return t[idx] + f * (t[idx + 1] - t[idx])


def geometria(modo: str, interior: str, exterior: str, inicio: str, anios: float,
              dias_por_linea: float = 2.0, modelo: str = "kepler", observador: str = "auto",
              k: int | None = None) -> dict:
    """Devuelve dict con segmentos A, B (n×2), tiempo de cada segmento (0–1) y extras."""
    if modo not in MODOS:
        raise ValueError(f"modo '{modo}' no existe; usa uno de {MODOS}")
    if modo == "lineas":
        jd = tiempos(inicio, anios, dias_por_linea)
        A = posiciones(interior, jd, modelo)[:, :2]
        B = posiciones(exterior, jd, modelo)[:, :2]
        return dict(A=A, B=B, s=np.linspace(0, 1, len(jd)), jd=jd, puntos=(A, B))

    if modo in ("relativa", "punto_medio"):
        paso = min(dias_por_linea, PLANETAS[interior].periodo_dias / 200)  # curva suave
        jd = tiempos(inicio, anios, paso)
        A = posiciones(interior, jd, modelo)[:, :2]
        B = posiciones(exterior, jd, modelo)[:, :2]
        if modo == "relativa":
            if observador == "auto":
                observador = "tierra" if "tierra" in (interior, exterior) else interior
            P = (A - B) if observador == exterior else (B - A)
            centro = PLANETAS[observador].nombre
        else:
            P = (A + B) / 2
            centro = None
        return dict(A=P[:-1], B=P[1:], s=np.linspace(0, 1, len(P) - 1), jd=jd[:-1],
                    curva=P, observador=centro)

    # conjunciones: polígono estrellado, coloreado ciclo a ciclo
    jd = tiempos(inicio, anios, max(1.0, dias_por_linea))
    tc = conjunciones(interior, exterior, jd, modelo)
    Pc = posiciones(interior, tc, modelo)[:, :2]
    return dict(A=Pc[:-1], B=Pc[1:], s=np.linspace(0, 1, max(1, len(Pc) - 1)), jd=tc[:-1],
                vertices=Pc)


# ──────────────────────────────────────────────────────────────── render
def acumular(A, B, colores, extent, px, ds_px=0.5):
    """Rasteriza segmentos A→B: devuelve conteo (px×px) y color acumulado (px×px×3)."""
    x0, x1, y0, y1 = extent
    escala = px / (x1 - x0)
    L = np.hypot(*(B - A).T) * escala
    n = np.maximum(2, np.ceil(L / ds_px).astype(np.int64))
    cnt = np.zeros((px, px)); rgb = np.zeros((px, px, 3))
    bins = [np.linspace(x0, x1, px + 1), np.linspace(y0, y1, px + 1)]
    # por bloques para no agotar la memoria con millones de puntos
    bloque = 2_000_000
    cortes = np.searchsorted(np.cumsum(n), np.arange(bloque, n.sum() + bloque, bloque))
    ini = 0
    for fin in np.unique(np.append(cortes, len(A))):
        if fin <= ini:
            continue
        nn = n[ini:fin]
        idx = np.repeat(np.arange(ini, fin), nn)
        base = np.repeat(np.cumsum(nn) - nn, nn)
        s = (np.arange(nn.sum()) - base + 0.5) / n[idx]
        P = A[idx] + s[:, None] * (B - A)[idx]
        cnt += np.histogram2d(P[:, 0], P[:, 1], bins=bins)[0]
        for c in range(3):
            rgb[..., c] += np.histogram2d(P[:, 0], P[:, 1], bins=bins, weights=colores[idx, c])[0]
        ini = fin
    return cnt.T[::-1], rgb.transpose(1, 0, 2)[::-1]


def tonemap(cnt, rgb, t, exposicion=1.0, gamma=0.85, halo=0.35, sigma_halo=None, suavizado=0.6):
    """Acumulación → imagen RGB final según el tema (luz aditiva o tinta sobre papel)."""
    px = cnt.shape[0]
    sigma_halo = sigma_halo if sigma_halo is not None else px / 400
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
    else:  # tinta: oscurece el papel hacia el color de la tinta
        a = np.clip(v * 0.95, 0, 1)[..., None]
        img = fondo * (1 - a) + np.clip(color, 0, 1) * a
    return np.clip(img, 0, 1)


def extension(A, B, margen=1.06):
    R = margen * max(np.abs(np.vstack([A, B])).max(), 1e-3)
    return (-R, R, -R, R)


def imagen_densidad(geo: dict, t: dict, px: int, extent=None, exposicion=1.0, halo=0.35, **kw):
    extent = extent or extension(geo["A"], geo["B"])
    colores = t["cmap"](geo["s"])[:, :3]
    cnt, rgb = acumular(geo["A"], geo["B"], colores, extent, px)
    return tonemap(cnt, rgb, t, exposicion=exposicion, halo=halo, **kw), extent


def lineas_vectoriales(ax, geo: dict, t: dict, lw=None, alpha=None):
    n = len(geo["A"])
    lw = lw if lw is not None else float(np.clip(60 / np.sqrt(n), 0.15, 1.2))
    alpha = alpha if alpha is not None else float(np.clip(25 / np.sqrt(n), 0.12, 0.9))
    segs = np.stack([geo["A"], geo["B"]], axis=1)
    ax.add_collection(LineCollection(segs, colors=t["cmap"](geo["s"]), linewidths=lw,
                                     alpha=alpha, capstyle="round", zorder=2))


def dibujar_orbitas(ax, claves, inicio, color, alpha=0.18, lw=0.6, modelo="kepler"):
    for k in claves:
        T = PLANETAS[k].periodo_dias
        jd = fecha_a_jd(inicio) + np.linspace(0, T, 721)
        P = posiciones(k, jd, modelo)
        ax.plot(P[:, 0], P[:, 1], color=color, alpha=alpha, lw=lw, zorder=3)
