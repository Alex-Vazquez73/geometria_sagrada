"""Animación: la figura se va dibujando mientras los planetas giran.

Funciona con los modos lineas, relativa y punto_medio. Exporta MP4 (H.264,
requiere ffmpeg) o GIF (solo Pillow).
"""
from __future__ import annotations

import shutil
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, FFMpegWriter, PillowWriter
from matplotlib.collections import LineCollection

from .efemerides import PLANETAS, posiciones, par_ordenado, fecha_a_jd
from .cierre import mejor_cierre
from .graficos import geometria, dibujar_orbitas, conjunciones, tiempos, extension
from .temas import tema, FUENTE_TITULO


def animar(cfg: dict, a: str, b: str, salida: Path, modo: str | None = None) -> Path:
    d, an = cfg["dibujo"], cfg["animacion"]
    modo = modo or d["modo"]
    if modo == "conjunciones":
        modo = "lineas"
    i, e = par_ordenado(a, b)
    t = tema(d["tema"])
    cz = mejor_cierre(PLANETAS[i].periodo_dias, PLANETAS[e].periodo_dias, *cfg["analisis"]["petalos"])
    cz_dib = cz or mejor_cierre(PLANETAS[i].periodo_dias, PLANETAS[e].periodo_dias, 1, 40)
    anios = d["anios"] or (cz_dib.ciclo_anios if cz_dib else PLANETAS[e].periodo_dias / 365.25) * d["ciclos"]
    geo = geometria(modo, i, e, cfg["inicio"], anios, d["dias_por_linea"], cfg["modelo_orbital"], d["observador"])
    A, B, jd, sgeo = geo["A"], geo["B"], geo["jd"], geo["s"]
    paso = int(np.ceil(len(A) / an.get("max_segmentos", 4000)))
    if paso > 1:  # aligerar: cada cuadro redibuja todos los segmentos acumulados
        if modo == "lineas":
            A, B, jd, sgeo = A[::paso], B[::paso], jd[::paso], sgeo[::paso]
        else:
            P = np.vstack([A, B[-1:]])[::paso]
            A, B, jd, sgeo = P[:-1], P[1:], jd[::paso][:len(P) - 1], sgeo[::paso][:len(P) - 1]
    n = len(A)
    col = t["cmap"](sgeo)
    mod = cfg["modelo_orbital"]
    Pi_t = posiciones(i, jd, mod)[:, :2]; Pe_t = posiciones(e, jd, mod)[:, :2]
    centro_sol = modo != "relativa"
    ref = np.vstack([A, B] + ([Pe_t] if centro_sol else []))
    ext = extension(ref, ref[:1], 1.16)
    tc = conjunciones(i, e, tiempos(cfg["inicio"], anios, 1), mod) if (modo == "lineas" and cz) else np.array([])
    Pc = posiciones(i, tc, mod)[:, :2] if len(tc) else np.zeros((0, 2))

    dpi = 144
    lado = an["lado_px"] / dpi
    fig = plt.figure(figsize=(lado, lado), dpi=dpi, facecolor=t["fondo"])
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_facecolor(t["fondo"])
    ax.set_xlim(ext[0], ext[1]); ax.set_ylim(ext[2], ext[3]); ax.set_aspect("equal"); ax.axis("off")
    if centro_sol:
        dibujar_orbitas(ax, [i, e], cfg["inicio"], t["orbita"], alpha=0.15, lw=0.6, modelo=mod)
        ax.scatter([0], [0], s=40, color="#ffd27a", zorder=5)
    else:
        ax.scatter([0], [0], s=40, color="#9ad1ff", zorder=5)
    esc = an["lado_px"] / 1080                     # los textos y trazos escalan con el tamaño
    lw = (0.45 if modo == "lineas" else 1.1) * max(esc, 0.6)
    alfa = float(np.clip(20 / np.sqrt(n), 0.06, 0.55)) if modo == "lineas" else 0.9
    lc = LineCollection([], linewidths=lw, alpha=alfa, zorder=2)
    ax.add_collection(lc)
    actual, = ax.plot([], [], color="white", lw=1.2, alpha=0.9, zorder=6)
    pi_, = ax.plot([], [], "o", ms=6 * max(esc, 0.6), color="white", zorder=7)
    pe_, = ax.plot([], [], "o", ms=7 * max(esc, 0.6), color="#9ad1ff", zorder=7)
    estrella, = ax.plot([], [], color=t["texto"], lw=0.9, ls=(0, (4, 3)), alpha=0.85, zorder=6)
    ax.text(0.04, 0.96, f"{PLANETAS[i].nombre} · {PLANETAS[e].nombre}", transform=ax.transAxes,
            color=t["texto"], fontsize=17 * esc, fontfamily=FUENTE_TITULO, va="top")
    reloj = ax.text(0.04, 0.96 - 0.055, "", transform=ax.transAxes, color=t["texto_2"], fontsize=9.5 * esc, va="top")

    n_anim = int(an["segundos"] * an["fps"])
    n_total = n_anim + int(an["pausa_final"] * an["fps"])
    a0 = int(cfg["inicio"][:4]) + (fecha_a_jd(cfg["inicio"]) - fecha_a_jd(cfg["inicio"][:4] + "-01-01")) / 365.25

    def cuadro(f):
        m = max(1, min(n, int(round((f + 1) / n_anim * n))))
        lc.set_segments(np.stack([A[:m], B[:m]], axis=1)); lc.set_color(col[:m])
        if modo == "lineas":
            actual.set_data([A[m - 1, 0], B[m - 1, 0]], [A[m - 1, 1], B[m - 1, 1]])
            pi_.set_data([A[m - 1, 0]], [A[m - 1, 1]]); pe_.set_data([B[m - 1, 0]], [B[m - 1, 1]])
        elif modo == "punto_medio":
            pi_.set_data([Pi_t[m - 1, 0]], [Pi_t[m - 1, 1]]); pe_.set_data([Pe_t[m - 1, 0]], [Pe_t[m - 1, 1]])
            actual.set_data([Pi_t[m - 1, 0], Pe_t[m - 1, 0]], [Pi_t[m - 1, 1], Pe_t[m - 1, 1]])
        else:
            pi_.set_data([B[m - 1, 0]], [B[m - 1, 1]])
        hechas = Pc[tc <= jd[m - 1]] if len(tc) else Pc
        if cz and len(hechas) == cz.k and m == n:
            hechas = np.vstack([hechas, hechas[:1]])
        estrella.set_data(hechas[:, 0], hechas[:, 1])
        anio = a0 + (jd[m - 1] - jd[0]) / 365.25
        extra = f"   ·   conjunciones: {int((tc <= jd[m - 1]).sum())}" if len(tc) else ""
        reloj.set_text(f"año {anio:7.2f}{extra}")
        return lc, actual, pi_, pe_, estrella, reloj

    anim = FuncAnimation(fig, cuadro, frames=n_total, blit=False)
    salida = Path(salida)
    formato = an["formato"]
    if formato == "mp4" and not shutil.which("ffmpeg"):
        print("  (no encontré ffmpeg: guardo GIF en lugar de MP4)")
        formato = "gif"
    salida = salida.with_suffix("." + formato)
    salida.parent.mkdir(parents=True, exist_ok=True)
    if formato == "gif":
        anim.save(salida, writer=PillowWriter(fps=an["fps"]), dpi=dpi, savefig_kwargs={"facecolor": t["fondo"]})
    else:
        anim.save(salida, writer=FFMpegWriter(fps=an["fps"], bitrate=9000, codec="libx264",
                                              extra_args=["-pix_fmt", "yuv420p"]),
                  dpi=dpi, savefig_kwargs={"facecolor": t["fondo"]})
    plt.close(fig)
    return salida
