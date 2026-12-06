"""Animación de la rosa: las líneas se van acumulando mientras los planetas giran."""
from __future__ import annotations

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, FFMpegWriter, PillowWriter
from matplotlib.collections import LineCollection

from .efemerides import PLANETAS, posiciones, par_ordenado, fecha_a_jd
from .cierre import mejor_cierre
from .graficos import segmentos, dibujar_orbitas, conjunciones
from .temas import tema, FUENTE_TITULO


def animar(a, b, inicio="2026-01-01", ciclos=1, dias_por_linea=2.0, segundos=10, fps=30,
           pausa_final=2.0, lado_px=1080, nombre_tema="nocturno", modelo="kepler",
           salida="rosa.mp4"):
    i, e = par_ordenado(a, b)
    t = tema(nombre_tema)
    cz = mejor_cierre(PLANETAS[i].periodo_dias, PLANETAS[e].periodo_dias)
    anios = (cz.ciclo_anios if cz else PLANETAS[e].periodo_dias / 365.25) * ciclos
    n = int(anios * 365.25 / dias_por_linea) + 1
    A, B, jd = segmentos(i, e, inicio, anios, n, modelo)
    col = t["cmap"](np.linspace(0, 1, n))
    tc = conjunciones(i, e, jd, modelo)
    Pc = posiciones(i, tc, modelo)[:, :2]
    R = 1.08 * np.abs(np.vstack([A, B])).max()

    dpi = 144
    fig = plt.figure(figsize=(lado_px / dpi, lado_px / dpi), dpi=dpi, facecolor=t["fondo"])
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_facecolor(t["fondo"])
    ax.set_xlim(-R, R); ax.set_ylim(-R, R); ax.set_aspect("equal"); ax.axis("off")
    dibujar_orbitas(ax, [i, e], inicio, t["orbita"], alpha=0.15, lw=0.6, modelo=modelo)
    ax.scatter([0], [0], s=40, color="#ffd27a", zorder=5)
    lc = LineCollection([], linewidths=0.45, alpha=0.55, zorder=2); ax.add_collection(lc)
    linea_actual, = ax.plot([], [], color="white", lw=1.2, alpha=0.9, zorder=6)
    pi_, = ax.plot([], [], "o", ms=6, color="white", zorder=7)
    pe_, = ax.plot([], [], "o", ms=7, color="#9ad1ff", zorder=7)
    estrella, = ax.plot([], [], color=t["texto"], lw=0.9, ls=(0, (4, 3)), alpha=0.85, zorder=6)
    titulo = ax.text(0.04, 0.96, f"{PLANETAS[i].nombre} · {PLANETAS[e].nombre}", transform=ax.transAxes,
                     color=t["texto"], fontsize=17, fontfamily=FUENTE_TITULO, va="top")
    reloj = ax.text(0.04, 0.905, "", transform=ax.transAxes, color=t["texto_2"], fontsize=9.5, va="top")

    n_anim = int(segundos * fps)
    n_total = n_anim + int(pausa_final * fps)
    a0 = int(str(inicio)[:4]) + (fecha_a_jd(inicio) - fecha_a_jd(f"{str(inicio)[:4]}-01-01")) / 365.25

    def cuadro(f):
        m = max(1, min(n, int(round((f + 1) / n_anim * n))))
        lc.set_segments(np.stack([A[:m], B[:m]], axis=1)); lc.set_color(col[:m])
        linea_actual.set_data([A[m - 1, 0], B[m - 1, 0]], [A[m - 1, 1], B[m - 1, 1]])
        pi_.set_data([A[m - 1, 0]], [A[m - 1, 1]]); pe_.set_data([B[m - 1, 0]], [B[m - 1, 1]])
        hechas = Pc[tc <= jd[m - 1]]
        if cz and len(hechas) == cz.k and m == n:
            hechas = np.vstack([hechas, hechas[:1]])
        estrella.set_data(hechas[:, 0], hechas[:, 1])
        anio = a0 + (jd[m - 1] - jd[0]) / 365.25
        reloj.set_text(f"año {anio:7.2f}   ·   conjunciones: {min(len(tc), int((tc <= jd[m-1]).sum()))}")
        return lc, linea_actual, pi_, pe_, estrella, reloj

    anim = FuncAnimation(fig, cuadro, frames=n_total, blit=False)
    if str(salida).endswith(".gif"):
        anim.save(salida, writer=PillowWriter(fps=fps), dpi=dpi, savefig_kwargs={"facecolor": t["fondo"]})
    else:
        anim.save(salida, writer=FFMpegWriter(fps=fps, bitrate=9000, codec="libx264",
                                              extra_args=["-pix_fmt", "yuv420p"]),
                  dpi=dpi, savefig_kwargs={"facecolor": t["fondo"]})
    plt.close(fig)
    return salida
