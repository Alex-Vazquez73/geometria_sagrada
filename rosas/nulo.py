"""Modelos nulos: ¿qué tan seguido un sistema planetario "cualquiera" produce
rosas tan cerradas como la de Venus–Tierra?

A. Sistema Solar perturbado: cada periodo real × exp(N(0, σ)). Conserva la
   arquitectura (quién es vecino de quién, el tamaño de las razones) y borra el
   ajuste fino. Con σ = 5 % la razón Venus–Tierra se mueve ~7 %: suficiente para
   que la parte "afinada" sea aleatoria.
B. Arquitectura aleatoria: 8 planetas con razones entre vecinos log-uniformes
   en [1.5, 6.5] (el rango observado en el Sistema Solar).
C. Exoplanetas reales: pares de planetas confirmados en un mismo sistema de
   Kepler. Para comparar "el mejor de 28" se sortean 28 pares reales.

Tres pruebas (de la menos a la más honesta con la selección):
  par   ¿el par Venus–Tierra, por sí solo, cierra mejor que lo esperado?
  7     ¿el mejor de los 7 pares que incluyen a la Tierra? (sesgo del observador)
  28    ¿el mejor de los 28 pares? (corrección por mirar en todas partes)
"""
from __future__ import annotations

import csv
import itertools
from collections import defaultdict
from pathlib import Path

import numpy as np

from .cierre import metrica_vectorizada
from .efemerides import PLANETAS, ORDEN

PARES = list(itertools.combinations(range(8), 2))
T_REAL = np.array([PLANETAS[k].periodo_dias for k in ORDEN])
I_VT = PARES.index((1, 2))                                   # Venus–Tierra
I_TIERRA = [n for n, (i, j) in enumerate(PARES) if 2 in (i, j)]


# ─────────────────────────────────────────────── generadores de sistemas
def perturbados(n: int, sigma: float = 0.05, rng=None) -> np.ndarray:
    rng = rng if rng is not None else np.random.default_rng(0)
    logT = np.log(T_REAL)[None, :] + rng.normal(0.0, sigma, (n, 8))
    return np.exp(np.sort(logT, axis=1))


def aleatorios(n: int, razon=(1.5, 6.5), rng=None) -> np.ndarray:
    rng = rng if rng is not None else np.random.default_rng(1)
    T1 = np.exp(rng.uniform(np.log(60), np.log(120), (n, 1)))
    r = np.exp(rng.uniform(np.log(razon[0]), np.log(razon[1]), (n, 7)))
    return T1 * np.concatenate([np.ones((n, 1)), np.cumprod(r, axis=1)], axis=1)


def kepler_pares(ruta: str | Path, solo_vecinos: bool = False) -> tuple[np.ndarray, np.ndarray]:
    """Periodos (interior, exterior) de todos los pares dentro de cada sistema Kepler."""
    sis = defaultdict(list)
    with open(ruta, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            sis[row["kepid"]].append(float(row["periodo_dias"]))
    Ti, Te = [], []
    for v in sis.values():
        v = sorted(v)
        pares = zip(v[:-1], v[1:]) if solo_vecinos else itertools.combinations(v, 2)
        for a, b in pares:
            if b / a > 1.0001:
                Ti.append(a); Te.append(b)
    return np.array(Ti), np.array(Te)


# ─────────────────────────────────────────────── métricas sobre sistemas
def metricas_sistemas(T: np.ndarray, k_min=3, k_max=12, metrica="c") -> np.ndarray:
    """(n_sistemas, 28) con la mejor métrica de cada par."""
    Ti = np.stack([T[:, i] for i, j in PARES], axis=1)
    Te = np.stack([T[:, j] for i, j in PARES], axis=1)
    return metrica_vectorizada(Ti, Te, k_min, k_max, metrica)


def observado(k_min=3, k_max=12, metrica="c") -> np.ndarray:
    return metricas_sistemas(T_REAL[None, :], k_min, k_max, metrica)[0]


def pruebas(M: np.ndarray, obs_vt: float) -> dict:
    """p-valores de las tres pruebas a partir de la matriz simulada M (n×28)."""
    return {
        "par": float(np.mean(M[:, I_VT] <= obs_vt)),
        "7": float(np.mean(M[:, I_TIERRA].min(axis=1) <= obs_vt)),
        "28": float(np.mean(M.min(axis=1) <= obs_vt)),
    }


def pruebas_kepler(m_kepler: np.ndarray, obs_vt: float, n: int, rng=None) -> dict:
    """Mismas pruebas con pares reales de Kepler sorteados con reemplazo."""
    rng = rng if rng is not None else np.random.default_rng(2)
    p1 = float(np.mean(m_kepler <= obs_vt))
    out = {"par": p1}
    for m in (7, 28):
        idx = rng.integers(0, len(m_kepler), (n, m))
        out[str(m)] = float(np.mean(m_kepler[idx].min(axis=1) <= obs_vt))
    return out
