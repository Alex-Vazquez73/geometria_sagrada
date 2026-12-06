"""Modelos nulos: ¿qué tan seguido un sistema planetario 'cualquiera'
produce rosas tan cerradas como la de Venus–Tierra?

A. 'Sistema Solar perturbado': cada periodo real × exp(N(0, σ)). Conserva la
   arquitectura (quién es vecino de quién, tamaños de razones) pero borra el
   ajuste fino.
B. 'Arquitectura aleatoria': 8 planetas con razones entre vecinos
   log-uniformes en [1.5, 6.5] (el rango observado en el Sistema Solar).
"""
from __future__ import annotations

import itertools

import numpy as np

from .cierre import c_vectorizado
from .efemerides import PLANETAS, ORDEN

PARES = list(itertools.combinations(range(8), 2))
T_REAL = np.array([PLANETAS[k].periodo_dias for k in ORDEN])


def perturbados(n: int, sigma: float = 0.05, rng=None) -> np.ndarray:
    rng = rng or np.random.default_rng(0)
    logT = np.log(T_REAL)[None, :] + rng.normal(0.0, sigma, (n, 8))
    return np.exp(np.sort(logT, axis=1))


def aleatorios(n: int, razon=(1.5, 6.5), rng=None) -> np.ndarray:
    rng = rng or np.random.default_rng(1)
    T1 = np.exp(rng.uniform(np.log(60), np.log(120), (n, 1)))
    r = np.exp(rng.uniform(np.log(razon[0]), np.log(razon[1]), (n, 7)))
    return T1 * np.concatenate([np.ones((n, 1)), np.cumprod(r, axis=1)], axis=1)


def razones(T: np.ndarray) -> np.ndarray:
    """(n_sistemas, 28) razones T_ext/T_int en el orden de PARES."""
    return np.stack([T[:, j] / T[:, i] for i, j in PARES], axis=1)


def indices_cierre(T: np.ndarray, k_min=3, k_max=12) -> np.ndarray:
    R = razones(T)
    return c_vectorizado(1.0 / (R - 1.0), k_min, k_max)
