"""Figuras compuestas: ficha de un par y 'tabla de rosas' de los 28 pares."""
from __future__ import annotations

import itertools

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib import patheffects

from .efemerides import PLANETAS, ORDEN, posiciones, par_ordenado
from .cierre import mejor_cierre, fraccion_continua
from .graficos import imagen_rosa, dibujar_orbitas, conjunciones
from .temas import tema, FUENTE_TITULO


def _fmt(n, dec=1):
    return f"{n:,.{dec}f}".replace(",", " ")


def ficha_par(a, b, inicio="2026-01-01", ciclos=1, dias_por_linea=2.0, px=2400,
              nombre_tema="nocturno", k_min=3, k_max=12, modelo="kepler",
              conj=True, salida="ficha.png", dpi=300):
    i, e = par_ordenado(a, b)
    Pi, Pe = PLANETAS[i], PLANETAS[e]
    t = tema(nombre_tema)
    cz = mejor_cierre(Pi.periodo_dias, Pe.periodo_dias, k_min, k_max)
    anios = (cz.ciclo_anios if cz else Pe.periodo_dias / 365.25) * ciclos
    n = int(anios * 365.25 / dias_por_linea) + 1
    img, ext, A, B, jd = imagen_rosa(i, e, inicio, anios, n, px=px, modelo=modelo, nombre_tema=nombre_tema)

    fig = plt.figure(figsize=(10, 12.6), dpi=dpi, facecolor=t["fondo"])
    ax = fig.add_axes([0.04, 0.17, 0.92, 0.92 * 10 / 12.6])
    ax.imshow(img, extent=ext, interpolation="lanczos", zorder=1)
    dibujar_orbitas(ax, [i, e], inicio, t["orbita"], alpha=0.22, lw=0.5, modelo=modelo)
    ax.scatter([0], [0], s=60, color="#ffd27a", zorder=5, edgecolor="none")
    ax.scatter([0], [0], s=420, color="#ffd27a", alpha=0.12, zorder=4, edgecolor="none")
    if conj:
        tc = conjunciones(i, e, jd, modelo)
        Pc = posiciones(i, tc, modelo)[:, :2]
        if cz and len(Pc) == cz.k:          # un ciclo completo: cerrar la estrella
            Pc = np.vstack([Pc, Pc[:1]])
        halo = [patheffects.Stroke(linewidth=3.2, foreground=t["fondo"], alpha=0.7), patheffects.Normal()]
        ax.plot(Pc[:, 0], Pc[:, 1], color=t["texto"], lw=1.1, alpha=0.9, ls=(0, (5, 3)), zorder=6, path_effects=halo)
        ax.scatter(Pc[:, 0], Pc[:, 1], s=26, color=t["texto"], zorder=7, edgecolor=t["fondo"], linewidth=1.2)
    ax.set_xlim(ext[0], ext[1]); ax.set_ylim(ext[2], ext[3]); ax.set_aspect("equal"); ax.axis("off")

    # encabezado
    fig.text(0.06, 0.965, f"{Pi.nombre} · {Pe.nombre}", color=t["texto"], fontsize=30, fontfamily=FUENTE_TITULO, va="top")
    sub = (f"{_fmt(anios, 2)} años desde {inicio}  ·  {_fmt(n, 0)} líneas, una cada {dias_por_linea:g} días  ·  "
           "órbitas keplerianas (JPL)  ·  color = tiempo, de oscuro a claro")
    fig.text(0.06, 0.918, sub, color=t["texto_2"], fontsize=10.5, va="top")

    # fichas de métricas
    if cz:
        datos = [
            (f"{cz.p} : {cz.q}", f"vueltas de\n{Pi.nombre} : {Pe.nombre}"),
            (f"{cz.k}", "pétalos\n(conjunciones por ciclo)"),
            (f"{cz.deriva_grados:+.1f}°".replace("-", "−"), "giro de la figura\nen cada ciclo"),
            (f"{cz.c:.3f}", "índice de cierre c\n(fracción de pétalo\nperdida por ciclo)"),
            (f"≈{cz.anios_medio_petalo:,.0f}".replace(",", " "), "años hasta girar medio pétalo"),
        ]
    else:
        datos = [("—", f"sin cierre con {k_min}–{k_max} pétalos")]
    w = 0.88 / len(datos)
    for j, (v, lab) in enumerate(datos):
        x = 0.06 + j * w
        fig.text(x, 0.125, v, color=t["texto"], fontsize=24, fontfamily=FUENTE_TITULO, va="bottom")
        fig.text(x, 0.115, lab, color=t["texto_2"], fontsize=8.5, va="top", linespacing=1.3)
    cf = fraccion_continua(Pe.periodo_dias / Pi.periodo_dias, 7)
    pie = (f"r = T({Pe.nombre})/T({Pi.nombre}) = {Pe.periodo_dias/Pi.periodo_dias:.5f}   ·   "
           f"fracción continua [{cf[0]}; {', '.join(map(str, cf[1:]))}, …]   ·   "
           "línea punteada: conjunciones en orden temporal")
    fig.text(0.06, 0.045, pie, color=t["texto_2"], fontsize=8, va="bottom")
    fig.text(0.06, 0.025, "Elementos orbitales: JPL Solar System Dynamics, Approximate Positions of the Planets (Tabla 1)  ·  geometria_sagrada · borrador v0.1",
             color=t["texto_2"], fontsize=7, alpha=0.8, va="bottom")
    fig.savefig(salida, dpi=dpi, facecolor=t["fondo"])
    plt.close(fig)
    return cz


def tabla_de_rosas(inicio="2026-01-01", px=420, nombre_tema="nocturno", k_min=3, k_max=12,
                   lineas_por_orbita_interior=24, max_lineas=12000, modelo="kepler",
                   salida="tabla_de_rosas.png", dpi=220):
    """Matriz 8×8: arriba de la diagonal la rosa de cada par; abajo, sus números."""
    t = tema(nombre_tema)
    N = len(ORDEN)
    seq = LinearSegmentedColormap.from_list("c", ["#f2d27a", "#c9795a", "#5b3a6e", "#1b1d2e"])
    norm = Normalize(0, 0.5)
    fig, axs = plt.subplots(N, N, figsize=(17, 17.8), dpi=dpi, facecolor=t["fondo"])
    fig.subplots_adjust(left=0.02, right=0.98, bottom=0.06, top=0.93, wspace=0.04, hspace=0.04)
    for ax in axs.flat:
        ax.set_facecolor(t["fondo"]); ax.set_xticks([]); ax.set_yticks([])
        for s in ax.spines.values():
            s.set_visible(False)
    resultados = []
    for (ii, i), (jj, e) in itertools.combinations(enumerate(ORDEN), 2):
        Ti, Te = PLANETAS[i].periodo_dias, PLANETAS[e].periodo_dias
        cz = mejor_cierre(Ti, Te, k_min, k_max)
        dib = mejor_cierre(Ti, Te, 1, 40)
        anios = (dib.ciclo_anios if dib else Te / 365.25)
        n = int(min(max_lineas, max(600, anios * 365.25 / Ti * lineas_por_orbita_interior)))
        img, ext, *_ = imagen_rosa(i, e, inicio, anios, n, px=px, modelo=modelo,
                                   nombre_tema=nombre_tema, sigma_halo=3.0, halo=0.3)
        ax = axs[ii, jj]
        ax.imshow(img, extent=ext, interpolation="lanczos")
        ax.set_xlim(ext[0], ext[1]); ax.set_ylim(ext[2], ext[3])
        resultados.append((i, e, cz))
        # celda espejo con números
        axn = axs[jj, ii]
        if cz:
            axn.set_facecolor(seq(norm(min(cz.c, 0.5))))
            col = "#1b1d2e" if cz.c < 0.2 else t["texto"]
            axn.text(0.5, 0.64, f"{cz.p}:{cz.q}", ha="center", va="center", fontsize=17, color=col, fontfamily=FUENTE_TITULO, transform=axn.transAxes)
            axn.text(0.5, 0.40, f"c = {cz.c:.3f}", ha="center", va="center", fontsize=10.5, color=col, transform=axn.transAxes)
            axn.text(0.5, 0.22, f"{cz.k} pétalos · {cz.ciclo_anios:,.1f} a".replace(",", " "), ha="center", va="center", fontsize=8, color=col, transform=axn.transAxes)
        else:
            axn.text(0.5, 0.5, f"sin cierre\ncon {k_min}–{k_max} pétalos", ha="center", va="center", fontsize=8.5, color=t["texto_2"], transform=axn.transAxes, linespacing=1.4)
            axn.set_facecolor("#111320")
    for d, k in enumerate(ORDEN):
        axs[d, d].text(0.5, 0.5, PLANETAS[k].nombre, ha="center", va="center", fontsize=15, color=t["texto"], transform=axs[d, d].transAxes)
        axs[d, d].text(0.5, 0.3, f"{PLANETAS[k].periodo_dias/365.25:.2f} años", ha="center", va="center", fontsize=8.5, color=t["texto_2"], transform=axs[d, d].transAxes)
    fig.text(0.02, 0.975, "Tabla de rosas: los 28 pares de planetas", color=t["texto"], fontsize=26, fontfamily=FUENTE_TITULO, va="top")
    fig.text(0.02, 0.948, f"Arriba de la diagonal: la figura de cada par durante su mejor ciclo (≤ 40 pétalos).  Abajo: la mejor aproximación p:q con {k_min}–{k_max} pétalos y su índice de cierre c (0 = cierre perfecto; ≥ 0.5 = la figura gira medio pétalo o más por ciclo).   Fila: planeta interior · columna: exterior.",
             color=t["texto_2"], fontsize=10.5, va="top")
    cax = fig.add_axes([0.02, 0.025, 0.3, 0.012])
    cb = plt.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=seq), cax=cax, orientation="horizontal")
    cb.outline.set_visible(False); cax.tick_params(colors=t["texto_2"], labelsize=8)
    cb.set_label("índice de cierre c (menor = más cerrado)", color=t["texto_2"], fontsize=9)
    fig.text(0.98, 0.025, "Órbitas keplerianas, elementos JPL  ·  geometria_sagrada · borrador v0.1", ha="right", color=t["texto_2"], fontsize=8)
    fig.savefig(salida, dpi=dpi, facecolor=t["fondo"])
    plt.close(fig)
    return resultados
