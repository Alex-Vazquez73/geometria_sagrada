"""Tabla de los 28 cocientes de periodos: fracción continua, convergentes,
periodo sinódico, el φ / π / Fibonacci más cercano y el mejor cierre."""
from __future__ import annotations

import csv
import itertools
from pathlib import Path

import numpy as np

from .cierre import fraccion_continua, convergentes, mejor_cierre
from .constantes import FAMILIAS, error_relativo, nombre_objetivo
from .efemerides import PLANETAS, ORDEN

COLUMNAS = ["par", "r", "periodo_sinodico_anios", "fraccion_continua", "convergentes",
            "phi_cercana", "phi_error_pct", "pi_cercana", "pi_error_pct", "fibonacci_cercana", "fibonacci_error_pct",
            "cierre_p_q", "cierre_petalos", "cierre_c", "cierre_giro_grados", "cierre_ciclo_anios"]


def filas(k_min: int = 3, k_max: int = 12) -> list[dict]:
    out = []
    for i, e in itertools.combinations(ORDEN, 2):
        Ti, Te = PLANETAS[i].periodo_dias, PLANETAS[e].periodo_dias
        r = Te / Ti
        cf = fraccion_continua(r, 7)
        cv = [f"{p}/{q}" for p, q in convergentes(cf) if q <= 200][1:5]
        f = {"par": f"{PLANETAS[i].nombre}–{PLANETAS[e].nombre}", "r": round(r, 6),
             "periodo_sinodico_anios": round(1 / (1 / Ti - 1 / Te) / 365.25, 4),
             "fraccion_continua": f"[{cf[0]}; " + ", ".join(map(str, cf[1:6])) + "]",
             "convergentes": " · ".join(cv)}
        for (fam, obj), clave in zip(FAMILIAS.items(), ("phi", "pi", "fibonacci")):
            err, j = error_relativo(np.array([r]), obj)
            f[f"{clave}_cercana"] = nombre_objetivo(obj[j[0]])
            f[f"{clave}_error_pct"] = round(100 * float(err[0]), 3)
        cz = mejor_cierre(Ti, Te, k_min, k_max)
        f.update({"cierre_p_q": f"{cz.p}:{cz.q}" if cz else "", "cierre_petalos": cz.k if cz else "",
                  "cierre_c": round(cz.c, 4) if cz else "", "cierre_giro_grados": round(cz.deriva_grados, 3) if cz else "",
                  "cierre_ciclo_anios": round(cz.ciclo_anios, 3) if cz else ""})
        out.append(f)
    return out


def escribir_csv(ruta: Path, k_min=3, k_max=12) -> Path:
    ruta = Path(ruta); ruta.parent.mkdir(parents=True, exist_ok=True)
    with open(ruta, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNAS)
        w.writeheader(); w.writerows(filas(k_min, k_max))
    return ruta
