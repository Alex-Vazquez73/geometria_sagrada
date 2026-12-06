"""Figuras: ficha de un par, tabla de rosas y las gráficas del análisis."""
from __future__ import annotations

import itertools
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from matplotlib import patheffects
from matplotlib.colors import LinearSegmentedColormap, Normalize

from .efemerides import PLANETAS, ORDEN, posiciones, par_ordenado
from .cierre import mejor_cierre, fraccion_continua
from .constantes import FAMILIAS, nombre_objetivo
from .graficos import (geometria, imagen_densidad, lineas_vectoriales, dibujar_orbitas,
                       conjunciones, tiempos, extension)
from .temas import tema, FUENTE_TITULO

PIE = "geometria_sagrada · rosas planetarias"


def _fmt(n, dec=1):
    return f"{n:,.{dec}f}".replace(",", " ")


def _menos(s: str) -> str:
    return s.replace("-", "−")


def _guardar(fig, base: Path, formatos, dpi, fondo):
    base = Path(base)
    base.parent.mkdir(parents=True, exist_ok=True)
    rutas = []
    for f in formatos:
        r = base.with_suffix("." + f)
        fig.savefig(r, dpi=dpi, facecolor=fondo)
        rutas.append(r)
    plt.close(fig)
    return rutas


def _log_fmt(eje):
    eje.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:g}"))


def _halo(t, w=3):
    return [patheffects.withStroke(linewidth=w, foreground=t["fondo"])]


def _ejes_limpios(ax, t):
    ax.set_facecolor(t["fondo"])
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(t["texto_2"]); ax.spines[s].set_alpha(0.5)
    ax.tick_params(colors=t["texto_2"], labelsize=9)
    ax.grid(color=t["rejilla"], lw=0.6, zorder=0)
    ax.set_axisbelow(True)


def _titulo(fig, t, titulo, sub, y=0.965):
    fig.text(0.05, y, titulo, color=t["texto"], fontsize=24, fontfamily=FUENTE_TITULO, va="top")
    fig.text(0.05, y - 0.055, sub, color=t["texto_2"], fontsize=10.5, va="top", linespacing=1.45)


# ════════════════════════════════════════════════════════════════ ficha de un par
def ficha_par(cfg: dict, a: str, b: str, base: Path, modo: str | None = None):
    """Ficha de alta resolución de un par. Devuelve las rutas escritas."""
    d, s = cfg["dibujo"], cfg["salida"]
    modo = modo or d["modo"]
    i, e = par_ordenado(a, b)
    Pi, Pe = PLANETAS[i], PLANETAS[e]
    t = tema(d["tema"])
    cz = mejor_cierre(Pi.periodo_dias, Pe.periodo_dias, *cfg["analisis"]["petalos"])
    cz_dib = cz or mejor_cierre(Pi.periodo_dias, Pe.periodo_dias, 1, 40)
    ciclo = cz_dib.ciclo_anios if cz_dib else Pe.periodo_dias / 365.25
    anios = d["anios"] or ciclo * d["ciclos"]
    geo = geometria(modo, i, e, cfg["inicio"], anios, d["dias_por_linea"], cfg["modelo_orbital"],
                    d["observador"])
    vectorial = d["render"] == "vector" or modo == "conjunciones"

    fig = plt.figure(figsize=(10, 12.6), dpi=s["dpi"], facecolor=t["fondo"])
    ax = fig.add_axes([0.04, 0.17, 0.92, 0.92 * 10 / 12.6])
    ax.set_facecolor(t["fondo"])
    centro_sol = modo in ("lineas", "punto_medio", "conjunciones")
    ref = np.vstack([geo["A"], geo["B"]])
    if centro_sol and d["mostrar"]["orbitas"]:
        jd = tiempos(cfg["inicio"], Pe.periodo_dias / 365.25, 1)
        ref = np.vstack([ref, posiciones(e, jd, cfg["modelo_orbital"])[:, :2]])
    ext = extension(ref, ref[:1])
    if vectorial:
        lineas_vectoriales(ax, geo, t, lw=1.0 if modo == "conjunciones" else None,
                           alpha=0.75 if modo == "conjunciones" else None)
    else:
        curva = {"suavizado": max(1.2, s["px"] / 1500)} if modo in ("relativa", "punto_medio") else {}
        img, _ = imagen_densidad(geo, t, s["px"], extent=ext, exposicion=d["exposicion"], halo=d["halo"], **curva)
        ax.imshow(img, extent=ext, interpolation="lanczos", zorder=1)
    if centro_sol:
        if d["mostrar"]["orbitas"]:
            dibujar_orbitas(ax, [i, e], cfg["inicio"], t["orbita"], alpha=0.22, lw=0.5, modelo=cfg["modelo_orbital"])
        if d["mostrar"]["sol"]:
            ax.scatter([0], [0], s=60, color="#ffd27a", zorder=5, edgecolor="none")
            ax.scatter([0], [0], s=420, color="#ffd27a", alpha=0.12, zorder=4, edgecolor="none")
    else:
        ax.scatter([0], [0], s=46, color="#9ad1ff", zorder=5, edgecolor=t["fondo"], linewidth=1)
        ax.annotate(geo.get("observador") or "", (0, 0), xytext=(8, -14), textcoords="offset points",
                    color=t["texto_2"], fontsize=9, zorder=6)
    if d["mostrar"]["conjunciones"] and modo == "lineas" and cz:
        jd = tiempos(cfg["inicio"], cz.ciclo_anios, 1)
        tc = conjunciones(i, e, jd, cfg["modelo_orbital"])
        Pc = posiciones(i, tc, cfg["modelo_orbital"])[:, :2]
        if len(Pc) == cz.k:
            Pc = np.vstack([Pc, Pc[:1]])
        halo = [patheffects.Stroke(linewidth=3.2, foreground=t["fondo"], alpha=0.7), patheffects.Normal()]
        ax.plot(Pc[:, 0], Pc[:, 1], color=t["texto"], lw=1.1, alpha=0.9, ls=(0, (5, 3)), zorder=6, path_effects=halo)
        ax.scatter(Pc[:, 0], Pc[:, 1], s=26, color=t["texto"], zorder=7, edgecolor=t["fondo"], linewidth=1.2)
    ax.set_xlim(ext[0], ext[1]); ax.set_ylim(ext[2], ext[3]); ax.set_aspect("equal"); ax.axis("off")

    nombres_modo = {"lineas": "línea entre los planetas", "relativa": f"trayectoria vista desde {geo.get('observador')}",
                    "punto_medio": "punto medio de la línea", "conjunciones": "estrella de conjunciones, ciclo tras ciclo"}
    fig.text(0.06, 0.965, f"{Pi.nombre} · {Pe.nombre}", color=t["texto"], fontsize=30, fontfamily=FUENTE_TITULO, va="top")
    paso = f"una línea cada {d['dias_por_linea']:g} días  ·  " if modo == "lineas" else ""
    sub = (f"{_fmt(anios, 2)} años desde {cfg['inicio']}  ·  {nombres_modo[modo]}  ·  {paso.rstrip(' ·')}\n"
           f"órbitas {'keplerianas (JPL)' if cfg['modelo_orbital'] == 'kepler' else 'circulares'}  ·  color = tiempo, {t['leyenda_tiempo']}")
    fig.text(0.06, 0.922, sub.replace("  ·  \n", "\n"), color=t["texto_2"], fontsize=10, va="top", linespacing=1.5)

    if d["mostrar"]["metricas"]:
        if cz:
            datos = [
                (f"{cz.p} : {cz.q}", f"vueltas de\n{Pi.nombre} : {Pe.nombre}"),
                (f"{cz.k}", "pétalos\n(conjunciones por ciclo)"),
                (_menos(f"{cz.deriva_grados:+.1f}°"), "giro de la figura\nen cada ciclo"),
                (f"{cz.c:.3f}", "índice de cierre c\n(fracción de pétalo\nperdida por ciclo)"),
                (f"≈{_fmt(cz.anios_medio_petalo, 0)}", "años hasta girar\nmedio pétalo"),
            ]
        else:
            k0, k1 = cfg["analisis"]["petalos"]
            datos = [(f"{Pe.periodo_dias / Pi.periodo_dias:.3f}", "razón de periodos"),
                     ("—", f"sin cierre con\n{k0} a {k1} pétalos")]
        w = 0.88 / max(len(datos), 4)
        for j, (v, lab) in enumerate(datos):
            x = 0.06 + j * w
            fig.text(x, 0.125, v, color=t["texto"], fontsize=24, fontfamily=FUENTE_TITULO, va="bottom")
            fig.text(x, 0.115, lab, color=t["texto_2"], fontsize=8.5, va="top", linespacing=1.3)
    cf = fraccion_continua(Pe.periodo_dias / Pi.periodo_dias, 7)
    pie = (f"r = T({Pe.nombre}) / T({Pi.nombre}) = {Pe.periodo_dias / Pi.periodo_dias:.5f}   ·   "
           f"fracción continua [{cf[0]}; {', '.join(map(str, cf[1:]))}, …]"
           + ("   ·   línea punteada: conjunciones en orden temporal" if modo == "lineas" and cz and d["mostrar"]["conjunciones"] else ""))
    fig.text(0.06, 0.045, pie, color=t["texto_2"], fontsize=8, va="bottom")
    fig.text(0.06, 0.025, f"Elementos orbitales: JPL Solar System Dynamics, Approximate Positions of the Planets (Tabla 1)  ·  {PIE}",
             color=t["texto_2"], fontsize=7, alpha=0.8, va="bottom")
    return _guardar(fig, base, s["formatos"], s["dpi"], t["fondo"])


# ════════════════════════════════════════════════════════════════ tabla de rosas
def tabla_de_rosas(cfg: dict, base: Path, lineas_por_orbita_interior=24, max_lineas=12000):
    """Matriz 8×8: arriba de la diagonal la rosa de cada par; abajo, sus números."""
    t = tema(cfg["dibujo"]["tema"])
    k_min, k_max = cfg["analisis"]["petalos"]
    px, dpi = cfg["tabla"]["px_por_celda"], cfg["tabla"]["dpi"]
    N = len(ORDEN)
    oscuro = t["mezcla"] == "aditivo"
    seq = LinearSegmentedColormap.from_list("c", ["#f2d27a", "#c9795a", "#5b3a6e", "#1b1d2e"] if oscuro
                                            else ["#7a2e1a", "#b5653e", "#dcc5a0", "#efe8da"])
    norm = Normalize(0, 0.5)
    fig, axs = plt.subplots(N, N, figsize=(17, 17.8), dpi=dpi, facecolor=t["fondo"])
    fig.subplots_adjust(left=0.02, right=0.98, bottom=0.06, top=0.93, wspace=0.04, hspace=0.04)
    for ax in axs.flat:
        ax.set_facecolor(t["fondo"]); ax.set_xticks([]); ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_visible(False)
    for (ii, i), (jj, e) in itertools.combinations(enumerate(ORDEN), 2):
        Ti, Te = PLANETAS[i].periodo_dias, PLANETAS[e].periodo_dias
        cz = mejor_cierre(Ti, Te, k_min, k_max)
        dib = mejor_cierre(Ti, Te, 1, 40)
        anios = dib.ciclo_anios if dib else Te / 365.25
        n = int(min(max_lineas, max(600, anios * 365.25 / Ti * lineas_por_orbita_interior)))
        geo = geometria("lineas", i, e, cfg["inicio"], anios, anios * 365.25 / n, cfg["modelo_orbital"])
        img, ext = imagen_densidad(geo, t, px, halo=0.3, sigma_halo=3.0)
        ax = axs[ii, jj]
        ax.imshow(img, extent=ext, interpolation="lanczos")
        ax.set_xlim(ext[0], ext[1]); ax.set_ylim(ext[2], ext[3])
        axn = axs[jj, ii]
        if cz:
            axn.set_facecolor(seq(norm(min(cz.c, 0.5))))
            fuerte = cz.c < 0.2  # celda de color intenso → texto contrastante
            col = ("#1b1d2e" if fuerte else t["texto"]) if oscuro else ("#f4efe3" if fuerte else t["texto"])
            axn.text(0.5, 0.64, f"{cz.p}:{cz.q}", ha="center", va="center", fontsize=17, color=col, fontfamily=FUENTE_TITULO, transform=axn.transAxes)
            axn.text(0.5, 0.40, f"c = {cz.c:.3f}", ha="center", va="center", fontsize=10.5, color=col, transform=axn.transAxes)
            axn.text(0.5, 0.22, f"{cz.k} pétalos · {_fmt(cz.ciclo_anios)} a", ha="center", va="center", fontsize=8, color=col, transform=axn.transAxes)
        else:
            axn.text(0.5, 0.5, f"sin cierre\ncon {k_min}–{k_max} pétalos", ha="center", va="center", fontsize=8.5,
                     color=t["texto_2"], transform=axn.transAxes, linespacing=1.4)
            axn.set_facecolor("#111320" if oscuro else "#ebe5d6")
    for dd, k in enumerate(ORDEN):
        axs[dd, dd].text(0.5, 0.5, PLANETAS[k].nombre, ha="center", va="center", fontsize=15, color=t["texto"], transform=axs[dd, dd].transAxes)
        axs[dd, dd].text(0.5, 0.3, f"{PLANETAS[k].periodo_dias / 365.25:.2f} años", ha="center", va="center", fontsize=8.5, color=t["texto_2"], transform=axs[dd, dd].transAxes)
    fig.text(0.02, 0.975, "Tabla de rosas: los 28 pares de planetas", color=t["texto"], fontsize=26, fontfamily=FUENTE_TITULO, va="top")
    fig.text(0.02, 0.948, f"Arriba de la diagonal: la figura de cada par durante su mejor ciclo (≤ 40 pétalos).  Abajo: la mejor aproximación p:q con {k_min}–{k_max} pétalos y su índice de cierre c "
             "(0 = cierre perfecto; ≥ 0.5 = la figura gira medio pétalo o más por ciclo).   Fila: planeta interior · columna: exterior.",
             color=t["texto_2"], fontsize=10, va="top")
    cax = fig.add_axes([0.02, 0.025, 0.3, 0.012])
    cb = plt.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=seq), cax=cax, orientation="horizontal")
    cb.outline.set_visible(False); cax.tick_params(colors=t["texto_2"], labelsize=8)
    cb.set_label("índice de cierre c (menor = más cerrado; 0.5 o más = sin cierre visible)", color=t["texto_2"], fontsize=9)
    fig.text(0.98, 0.025, f"Órbitas keplerianas, elementos JPL  ·  {PIE}", ha="right", color=t["texto_2"], fontsize=8)
    return _guardar(fig, base, ["png"], dpi, t["fondo"])


# ════════════════════════════════════════════════════════════════ análisis
def ranking(cfg: dict, filas: list[dict], base: Path):
    """Cada par contra su gemelo perturbado (modelo A)."""
    t = tema(cfg["dibujo"]["tema"])
    validas = sorted([f for f in filas if f["observado"] is not None and f["cuantiles_nulo"]],
                     key=lambda f: f["observado"], reverse=True)
    sin = [f["par"] for f in filas if f["observado"] is None]
    fig = plt.figure(figsize=(12, 10.5), dpi=cfg["salida"]["dpi"], facecolor=t["fondo"])
    _titulo(fig, t, "Cada par contra su gemelo perturbado",
            f"Punto: índice de cierre c real (3–12 pétalos).  Barra gris: lo que da el mismo par con periodos movidos ±{100 * cfg['analisis']['sigma_perturbacion']:.0f} % "
            "(modelo A).\nLa línea delgada cubre del percentil 5 al 95; la gruesa, del 25 al 75. A la derecha: qué fracción de los gemelos cierra igual o mejor.")
    ax = fig.add_axes([0.2, 0.12, 0.66, 0.72]); _ejes_limpios(ax, t)
    ax.grid(axis="y", visible=False)
    for y, f in enumerate(validas):
        q5, q25, q50, q75, q95 = f["cuantiles_nulo"]
        ax.plot([q5, q95], [y, y], color=t["texto_2"], lw=1.2, alpha=0.5, solid_capstyle="round", zorder=2)
        ax.plot([q25, q75], [y, y], color=t["texto_2"], lw=5, alpha=0.45, solid_capstyle="round", zorder=2)
        es_vt = f["par"] == "Venus–Tierra"
        ax.scatter([f["observado"]], [y], s=110 if es_vt else 60, color=t["destacado"] if es_vt else t["series"][0],
                   zorder=4, edgecolor=t["fondo"], linewidth=2)
        ax.text(1.02, y, f"{100 * f['percentil']:.1f} %", transform=ax.get_yaxis_transform(), va="center",
                color=t["texto"] if es_vt else t["texto_2"], fontsize=10 if es_vt else 9,
                fontweight="bold" if es_vt else "normal")
    ax.set_yticks(range(len(validas)))
    ax.set_yticklabels([f["par"] for f in validas], color=t["texto"], fontsize=10)
    ax.set_xscale("log"); ax.set_xlim(0.01, 6); _log_fmt(ax.xaxis)
    ax.set_xlabel("índice de cierre c  (escala log; a la izquierda = más cerrado)", color=t["texto_2"], fontsize=10)
    ax.set_ylim(-0.7, len(validas) - 0.3)
    fig.text(0.86, 0.855, "gemelos que\ncierran igual o mejor", color=t["texto_2"], fontsize=8.5, ha="left", va="bottom")
    texto_sin = "Sin ciclo de 3–12 pétalos (el exterior casi no se mueve mientras el interior da vueltas): "
    import textwrap
    fig.text(0.05, 0.065, "\n".join(textwrap.wrap(texto_sin + ", ".join(sin) + ".", 150)),
             color=t["texto_2"], fontsize=8.5, linespacing=1.4, va="top")
    fig.text(0.05, 0.015, PIE, color=t["texto_2"], fontsize=7, alpha=0.8)
    return _guardar(fig, base, cfg["salida"]["formatos"], cfg["salida"]["dpi"], t["fondo"])


def mejor_de_28(cfg: dict, P: dict, base: Path):
    """Izquierda: curva acumulada del mejor par de 28. Derecha: cómo se evapora la significancia."""
    t = tema(cfg["dibujo"]["tema"])
    g = np.array(P["rejilla"]); vt = P["venus_tierra"]
    fig = plt.figure(figsize=(14, 7.6), dpi=cfg["salida"]["dpi"], facecolor=t["fondo"])
    _titulo(fig, t, "¿Qué tan rara es una rosa como la de Venus? Depende de cuántas mires",
            "Izquierda: fracción de sistemas al azar cuyo MEJOR par (de 28) cierra igual o mejor que cada valor de c.  "
            "Derecha: probabilidad de igualar a Venus–Tierra\nsi miras un solo par, los 7 pares de la Tierra o los 28. Cuanto más miras, menos raro es.")
    ax = fig.add_axes([0.06, 0.12, 0.5, 0.66]); _ejes_limpios(ax, t)
    etiquetas = {"A σ=5%": "A · Sistema Solar perturbado", "B": "B · arquitectura aleatoria", "C Kepler": "C · pares reales de Kepler"}
    posiciones_etq = {"A σ=5%": 0.012, "B": 0.0055, "C Kepler": 0.004}
    for (nulo, et), col in zip(etiquetas.items(), t["series"]):
        y = np.array(P["nulos"][nulo]["ecdf_mejor28"])
        ax.plot(g, y, color=col, lw=2, zorder=3)
        p = P["nulos"][nulo]["p"]["28"]
        ax.scatter([vt], [p], color=col, s=50, zorder=5, edgecolor=t["fondo"], linewidth=1.5)
        xe = posiciones_etq[nulo]
        ax.text(xe, np.interp(np.log(xe), np.log(g), y) + 0.035, et, color=col, fontsize=9.5, ha="left", va="bottom",
                path_effects=[patheffects.withStroke(linewidth=3, foreground=t["fondo"])])
        dy = {"A σ=5%": 7, "B": -9, "C Kepler": 0}[nulo]
        ax.annotate(f"{100 * p:.0f} %", (vt, p), xytext=(-10, dy), textcoords="offset points", ha="right", va="center",
                    color=col, fontsize=10, path_effects=_halo(t))
    ax.axvline(vt, color=t["destacado"], lw=1.2, ls=(0, (4, 3)), zorder=2)
    ax.text(vt * 1.08, 0.04, f"Venus–Tierra\nc = {vt:.3f}", color=t["destacado"], fontsize=9.5, va="bottom")
    ax.set_xscale("log"); ax.set_xlim(3e-3, 1); ax.set_ylim(0, 1.02); _log_fmt(ax.xaxis)
    ax.set_xlabel("índice de cierre c del mejor par del sistema", color=t["texto_2"])
    ax.set_ylabel("fracción de sistemas al azar", color=t["texto_2"])
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{100 * v:.0f} %"))

    ax2 = fig.add_axes([0.66, 0.12, 0.3, 0.66]); _ejes_limpios(ax2, t)
    pruebas = [("par", "solo ese par"), ("7", "mejor de los 7\ncon la Tierra"), ("28", "mejor de\nlos 28 pares")]
    for (nulo, et), col in zip(etiquetas.items(), t["series"]):
        ys = [P["nulos"][nulo]["p"][k] for k, _ in pruebas]
        ax2.plot(range(3), ys, color=col, lw=1.4, alpha=0.6, zorder=2)
        ax2.scatter(range(3), ys, color=col, s=55, zorder=3, edgecolor=t["fondo"], linewidth=1.5)
    ax2.axhline(0.05, color=t["texto_2"], lw=1, ls=":", zorder=1)
    ax2.text(2.12, 0.05, "5 %", color=t["texto_2"], fontsize=8.5, va="center")
    ax2.set_xticks(range(3)); ax2.set_xticklabels([e for _, e in pruebas], color=t["texto"], fontsize=9.5)
    ax2.set_ylim(0, 1); ax2.set_xlim(-0.3, 2.3)
    ax2.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{100 * v:.0f} %"))
    ax2.set_ylabel("probabilidad de igualar o superar a Venus–Tierra", color=t["texto_2"])
    ax2.grid(axis="x", visible=False)
    fig.text(0.05, 0.03, f"{_fmt(P['especificacion']['simulaciones'], 0)} sistemas por modelo  ·  especificación principal: 3–12 pétalos, métrica c  ·  {PIE}",
             color=t["texto_2"], fontsize=7.5, alpha=0.85)
    return _guardar(fig, base, cfg["salida"]["formatos"], cfg["salida"]["dpi"], t["fondo"])


def curva(cfg: dict, filas: list[dict], base: Path):
    """Curva de especificación: el p-valor de Venus–Tierra en 432 análisis razonables."""
    t = tema(cfg["dibujo"]["tema"])
    orden = sorted(filas, key=lambda r: r["p"])
    n = len(orden)
    fig = plt.figure(figsize=(16, 10.5), dpi=cfg["salida"]["dpi"], facecolor=t["fondo"])
    k0, k1 = cfg["analisis"]["petalos"]
    _titulo(fig, t, f"Curva de especificación: {n} maneras razonables de hacer la misma pregunta",
            "Arriba: probabilidad de que el azar iguale a Venus–Tierra en cada análisis, ordenados de menor a mayor.  Abajo: qué decisiones componen cada análisis.\n"
            "Si Venus fuera excepcional de verdad, los puntos de «mejor de los 28 pares» estarían bajo la línea del 5 %. Ninguno lo está.")
    ax = fig.add_axes([0.2, 0.5, 0.76, 0.33]); _ejes_limpios(ax, t)
    colp = {"par": t["series"][0], "7": t["series"][1], "28": t["series"][2]}
    etp = {"par": "solo ese par", "7": "mejor de los 7 con la Tierra", "28": "mejor de los 28 pares"}
    x = np.arange(n)
    for pr in ("par", "7", "28"):
        m = np.array([r["prueba"] == pr for r in orden])
        ax.scatter(x[m], np.array([max(r["p"], 1e-3) for r in orden])[m], s=10, color=colp[pr], zorder=3, label=etp[pr], linewidths=0)
    principal = [j for j, r in enumerate(orden) if r["metrica"] == cfg["analisis"]["metrica"] and r["k_min"] == k0
                 and r["k_max"] == k1 and r["nulo"] == "A σ=5%"]
    for j in principal:
        ax.axvline(j, color=t["destacado"], lw=0.8, alpha=0.7, zorder=1)
    ax.axhline(0.05, color=t["texto_2"], lw=1, ls=":")
    ax.text(n + 3, 0.05, "5 %", color=t["texto_2"], va="center", fontsize=9)
    ax.set_yscale("log"); ax.set_ylim(3e-3, 1.3); ax.set_xlim(-3, n + 14)
    ax.set_xticks([])
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{100 * v:g} %"))
    ax.set_ylabel("p (escala log)", color=t["texto_2"])
    leg = ax.legend(loc="upper left", frameon=False, fontsize=9.5, markerscale=2.2)
    for tx in leg.get_texts():
        tx.set_color(t["texto"])
    ax.text(0.995, 0.04, "líneas verticales doradas: la especificación principal (modelo A, 3–12 pétalos, métrica c)", transform=ax.transAxes,
            ha="right", color=t["destacado"], fontsize=8.5)

    grupos = [("métrica", "metrica", [("c", "c (fracción de pétalo)"), ("deriva", "giro por ciclo"), ("deriva_por_vuelta", "giro por vuelta")]),
              ("pétalos mín.", "k_min", [(1, "1"), (2, "2"), (3, "3")]),
              ("pétalos máx.", "k_max", [(6, "6"), (8, "8"), (12, "12"), (20, "20")]),
              ("modelo nulo", "nulo", [("A σ=5%", "A σ = 5 %"), ("A σ=10%", "A σ = 10 %"), ("B", "B aleatorio"), ("C Kepler", "C Kepler")]),
              ("prueba", "prueba", [("par", "solo ese par"), ("7", "mejor de 7"), ("28", "mejor de 28")])]
    ax2 = fig.add_axes([0.2, 0.05, 0.76, 0.41]); ax2.set_facecolor(t["fondo"])
    for sp in ax2.spines.values():
        sp.set_visible(False)
    y = 0; ticks, labels = [], []
    col_all = np.array([colp[r["prueba"]] for r in orden], dtype=object)
    for nombre, clave, opciones in grupos:
        ax2.text(-0.115, y + 0.15, nombre.upper(), transform=ax2.get_yaxis_transform(), ha="left", va="bottom",
                 color=t["texto_2"], fontsize=7.5)
        for val, et in opciones:
            m = np.array([r[clave] == val for r in orden])
            ax2.scatter(x[m], np.full(m.sum(), y), s=5, marker="s", color=list(col_all[m]), linewidths=0)
            ticks.append(y); labels.append(et); y -= 1
        y -= 1.2
    ax2.set_yticks(ticks); ax2.set_yticklabels(labels, color=t["texto"], fontsize=8.5)
    ax2.tick_params(length=0, colors=t["texto"]); ax2.set_xticks([])
    ax2.set_xlim(-3, n + 14); ax2.set_ylim(y + 0.6, 1.4)
    ps28 = np.array([r["p"] for r in filas if r["prueba"] == "28"])
    vt_mejor = len({(r["metrica"], r["k_min"], r["k_max"]) for r in filas if r["vt_es_el_mejor"]})
    fig.text(0.05, 0.015, f"Mejor de 28: p mínimo {100 * ps28.min():.0f} %, mediana {100 * np.median(ps28):.0f} %.  "
             f"Venus–Tierra es el par más cerrado del Sistema Solar en {vt_mejor} de 36 combinaciones de métrica y pétalos.  ·  "
             f"{_fmt(cfg['analisis']['simulaciones_curva'], 0)} simulaciones por análisis  ·  {PIE}",
             color=t["texto_2"], fontsize=7.5)
    return _guardar(fig, base, cfg["salida"]["formatos"], cfg["salida"]["dpi"], t["fondo"])


def numeros_especiales(cfg: dict, C: dict, base: Path):
    """Los 28 ratios sobre un eje log, rodeados de todos los 'números especiales'."""
    from .nulo import PARES, T_REAL
    t = tema(cfg["dibujo"]["tema"])
    R = T_REAL[[j for i, j in PARES]] / T_REAL[[i for i, j in PARES]]
    fams = list(FAMILIAS.items())
    fig = plt.figure(figsize=(16, 11), dpi=cfg["salida"]["dpi"], facecolor=t["fondo"])
    _titulo(fig, t, "La regla de los números especiales",
            "Arriba: los 28 cocientes de periodos (puntos blancos) frente a cada potencia de φ, cada múltiplo de π/2 y cada cociente de Fibonacci (rayas).  "
            "Se rotulan los que quedan a menos de 1 %.\nAbajo: cuántas coincidencias así tienen los sistemas al azar (barras) contra el Sistema Solar (línea). "
            "Con tantas rayas en el eje, es difícil no caer cerca de alguna.")
    ax = fig.add_axes([0.06, 0.47, 0.9, 0.37]); ax.set_facecolor(t["fondo"])
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.spines["bottom"].set_color(t["texto_2"])
    ax.tick_params(colors=t["texto_2"], labelsize=9)
    nombres_cortos = ["φⁿ", "π · k/2, π², π³", "Fibonacci Fa/Fb"]
    for fila, ((fam, obj), col, nom) in enumerate(zip(fams, t["series"], nombres_cortos)):
        y0 = 3.2 - fila
        ax.vlines(obj, y0 - 0.32, y0 + 0.32, color=col, lw=1.1, alpha=0.85)
        ax.text(0.86, y0, nom, color=col, fontsize=10, ha="right", va="center")
    ax.axhline(0, color=t["rejilla"], lw=0.8, zorder=1)
    ax.scatter(R, np.zeros(28), s=42, color=t["texto"], zorder=4, edgecolor=t["fondo"], linewidth=1)
    por_par = {}
    for fila, ((fam, obj), col) in enumerate(zip(fams, t["series"])):
        for pr in C[fam]["pares"]:
            if pr["error_pct"] < 1.0:
                e = por_par.setdefault(pr["par"], {"r": pr["r"], "lineas": [], "col": col, "y0": []})
                e["lineas"].append(f"{pr['error_pct']:.2f} % de {nombre_objetivo(pr['objetivo'])}")
                e["y0"].append((3.2 - fila, col))
    for n, (par, e) in enumerate(sorted(por_par.items(), key=lambda z: z[1]["r"])):
        r = e["r"]; dy = -0.45 - 0.85 * (n % 3)
        ax.plot([r, r], [-0.1, dy + 0.08], color=t["texto_2"], lw=0.8, alpha=0.8)
        for y0, col in e["y0"]:
            ax.plot([r, r], [0.1, y0 - 0.32], color=col, lw=0.7, alpha=0.5, ls=":")
        ax.text(r, dy, par + "\n" + "\n".join(e["lineas"]), color=t["texto"], fontsize=8, ha="center", va="top",
                linespacing=1.25, path_effects=_halo(t))
    ax.set_xscale("log"); ax.set_xlim(0.8, 1000); ax.set_ylim(-3.3, 3.8); ax.set_yticks([]); _log_fmt(ax.xaxis)
    ax.set_xlabel("cociente de periodos T_exterior / T_interior (escala log)", color=t["texto_2"])

    for j, ((fam, datos), col, nom) in enumerate(zip(C.items(), t["series"], nombres_cortos)):
        a2 = fig.add_axes([0.06 + j * 0.31, 0.08, 0.26, 0.25]); _ejes_limpios(a2, t)
        h = np.array(datos["nulos"]["A σ=5%"]["0.01"]["hist"], dtype=float)
        h = h / h.sum()
        a2.bar(np.arange(len(h)), h, color=col, width=0.8, alpha=0.85, zorder=2)
        obs = datos["obs_0.01"]
        a2.axvline(obs, color=t["destacado"], lw=2, zorder=3)
        a2.text(obs + 0.2, h.max() * 0.98, f"Sistema\nSolar: {obs}", color=t["destacado"], fontsize=9, va="top",
                path_effects=_halo(t))
        pA, pB, pC = (datos["nulos"][k]["0.01"]["p"] for k in ("A σ=5%", "B", "C Kepler"))
        a2.set_title(f"{nom}: {datos['objetivos']} números «especiales»", color=t["texto"], fontsize=10, loc="left")
        a2.text(0.98, 0.98, f"P(≥ {obs} por azar)\nA {100 * pA:.0f} % · B {100 * pB:.0f} % · C {100 * pC:.0f} %",
                transform=a2.transAxes, ha="right", va="top", color=t["texto_2"], fontsize=8.5, linespacing=1.4)
        a2.set_xlim(-0.6, 9.6); a2.set_xticks(range(0, 10))
        a2.set_xlabel("pares a menos de 1 % (de 28)", color=t["texto_2"], fontsize=9)
        a2.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{100 * v:.0f} %"))
        a2.grid(axis="x", visible=False)
    fig.text(0.05, 0.015, f"Barras: modelo A (Sistema Solar perturbado).  B: arquitectura aleatoria.  C: 28 pares reales de Kepler sorteados.  ·  {PIE}",
             color=t["texto_2"], fontsize=7.5)
    return _guardar(fig, base, cfg["salida"]["formatos"], cfg["salida"]["dpi"], t["fondo"])


def kepler_resonancias(cfg: dict, K: dict, base: Path):
    """Histograma de razones entre vecinos en Kepler: así se ve una resonancia real."""
    from .nulo import T_REAL
    t = tema(cfg["dibujo"]["tema"])
    r = np.array(K["razones_vecinos"])
    fig = plt.figure(figsize=(14, 7.6), dpi=cfg["salida"]["dpi"], facecolor=t["fondo"])
    _titulo(fig, t, "Así se ve una resonancia de verdad",
            f"Cocientes de periodos entre planetas vecinos en {K['pares_vecinos']} pares de sistemas confirmados de Kepler.  Las resonancias físicas (3:2, 2:1) dejan un exceso\n"
            "asimétrico de pares JUSTO AFUERA de la fracción exacta (Fabrycky et al. 2014). Alrededor de 13:8, la «resonancia» de Venus–Tierra, no hay nada así.")
    ax = fig.add_axes([0.06, 0.16, 0.9, 0.6]); _ejes_limpios(ax, t)
    bins = np.arange(1.0, 3.62, 0.02)
    ax.hist(r, bins=bins, color=t["series"][0], alpha=0.85, zorder=2, edgecolor=t["fondo"], linewidth=0.6)
    ymax = ax.get_ylim()[1]
    f0 = 0.24 / 1.31  # fracción del eje donde está el cero (ver set_ylim abajo)
    for p, q in [(4, 3), (3, 2), (5, 3), (2, 1), (5, 2), (3, 1)]:
        v = p / q
        ax.axvline(v, ymin=f0, color=t["texto_2"], lw=0.9, ls=":", zorder=1)
        ax.text(v, ymax * 1.0, f"{p}:{q}", color=t["texto"], ha="center", va="bottom", fontsize=10)
    ax.axvline(13 / 8, ymin=f0, color=t["destacado"], lw=1.4, ls=(0, (4, 3)), zorder=3)
    ax.text(13 / 8 + 0.01, ymax * 0.86, "13:8\n(Venus–Tierra)", color=t["destacado"], fontsize=9.5, va="top")
    sol = {"Venus–Tierra": T_REAL[2] / T_REAL[1], "Tierra–Marte": T_REAL[3] / T_REAL[2],
           "Urano–Neptuno": T_REAL[7] / T_REAL[6], "Júpiter–Saturno": T_REAL[5] / T_REAL[4],
           "Mercurio–Venus": T_REAL[1] / T_REAL[0], "Saturno–Urano": T_REAL[6] / T_REAL[5]}
    for n, (et, v) in enumerate(sorted(sol.items(), key=lambda z: z[1])):
        ax.scatter([v], [-ymax * 0.05], marker="^", s=70, color=t["series"][1], zorder=4, clip_on=False)
        ax.text(v, -ymax * (0.1 + 0.06 * (n % 2)), et, color=t["texto_2"], fontsize=8, ha="center", va="top")
    ax.set_xlim(1.0, 3.6); ax.set_ylim(-ymax * 0.24, ymax * 1.07)
    ax.set_xlabel("cociente de periodos entre vecinos", color=t["texto_2"])
    ax.set_ylabel("pares de planetas", color=t["texto_2"])
    ax.set_yticks([v for v in ax.get_yticks() if 0 <= v <= ymax])
    c = K["conteos"]
    fig.text(0.06, 0.05, f"Justo adentro / justo afuera (±2 %):   3:2 → {c['3:2']['justo_adentro_-2%_0']} / {c['3:2']['justo_afuera_0_+2%']}   ·   "
             f"2:1 → {c['2:1']['justo_adentro_-2%_0']} / {c['2:1']['justo_afuera_0_+2%']}   ·   13:8 → {c['13:8']['justo_adentro_-2%_0']} / {c['13:8']['justo_afuera_0_+2%']}"
             "        Triángulos: pares vecinos del Sistema Solar.",
             color=t["texto"], fontsize=9)
    fig.text(0.06, 0.02, f"Datos: tabla KOI de Kepler, planetas confirmados (NASA Exoplanet Archive)  ·  {PIE}", color=t["texto_2"], fontsize=7.5)
    return _guardar(fig, base, cfg["salida"]["formatos"], cfg["salida"]["dpi"], t["fondo"])
