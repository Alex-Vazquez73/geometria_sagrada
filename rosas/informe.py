"""Resumen automático en Markdown a partir de resultados.json."""
from __future__ import annotations

import numpy as np


def _pct(x: float) -> str:
    return f"{100 * x:.1f} %"


def resumen_md(R: dict) -> str:
    P = R["principal"]
    k0, k1 = P["especificacion"]["petalos"]
    L = ["# Resumen automático del análisis", "",
         f"Especificación principal: {k0}–{k1} pétalos, métrica `{P['especificacion']['metrica']}`, "
         + f"{P['especificacion']['simulaciones']:,}".replace(",", "\u202f") + " simulaciones por modelo.", "",
         f"- Índice de cierre de Venus–Tierra: **c = {P['venus_tierra']:.4f}** "
         f"(lugar {P['rango_vt_en_sistema_solar']} de 28 en el Sistema Solar).",
         f"- Pares del Sistema Solar con c < 0.1: **{P['pares_bajo_0.1_observados']}**.", "",
         "## Probabilidad de que el azar iguale o supere a Venus–Tierra", "",
         "| Modelo nulo | Solo ese par | Mejor de los 7 con la Tierra | Mejor de los 28 | Pares con c < 0.1 (media) |",
         "|---|---|---|---|---|"]
    for nulo, v in P["nulos"].items():
        L.append(f"| {nulo} | {_pct(v['p']['par'])} | {_pct(v['p']['7'])} | {_pct(v['p']['28'])} | {v['pares_bajo_0.1_media']:.2f} |")
    C = P["nulos"].get("C Kepler", {})
    if C:
        L += ["", f"En Kepler, {C['pares_kepler_igual_o_mejor']} de {C['pares_kepler']} pares reales cierran igual o mejor que Venus–Tierra."]

    curva = R["curva"]
    L += ["", "## Curva de especificación", ""]
    for prueba, nombre in (("par", "solo ese par"), ("7", "mejor de 7"), ("28", "mejor de 28")):
        ps = np.array([r["p"] for r in curva if r["prueba"] == prueba])
        L.append(f"- {nombre}: p mínimo {_pct(ps.min())}, mediana {_pct(np.median(ps))}, "
                 f"{int((ps < 0.05).sum())} de {len(ps)} especificaciones con p < 5 %.")
    combos = {(r["metrica"], r["k_min"], r["k_max"]): r["vt_es_el_mejor"] for r in curva}
    L.append(f"- Venus–Tierra es el par más cerrado del Sistema Solar en {sum(combos.values())} de {len(combos)} "
             "combinaciones de métrica y pétalos.")

    L += ["", "## φ, π y Fibonacci (coincidencias a menos de 1 %)", "",
          "| Familia | Números «especiales» | Coincidencias | P(≥ igual) A | B | C |", "|---|---|---|---|---|---|"]
    for fam, v in R["constantes"].items():
        n = v["nulos"]
        L.append(f"| {fam} | {v['objetivos']} | {v['obs_0.01']} | {_pct(n['A σ=5%']['0.01']['p'])} | "
                 f"{_pct(n['B']['0.01']['p'])} | {_pct(n['C Kepler']['0.01']['p'])} |")
    L += ["", "## Resonancias en Kepler (pares vecinos, ±2 %)", "", "| Fracción | Justo adentro | Justo afuera |", "|---|---|---|"]
    for f, v in R["kepler"]["conteos"].items():
        L.append(f"| {f} | {v['justo_adentro_-2%_0']} | {v['justo_afuera_0_+2%']} |")
    return "\n".join(L) + "\n"
