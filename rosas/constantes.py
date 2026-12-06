"""¿Las razones de periodos se parecen a φ, a π o a cocientes de Fibonacci?

Cuidado: con suficientes 'números especiales' cualquier conjunto de razones
tendrá coincidencias. Por eso cada familia se declara de antemano (aquí) y se
compara contra el modelo nulo con exactamente las mismas reglas.
"""
from __future__ import annotations

import numpy as np

PHI = (1 + 5 ** 0.5) / 2
FIB = [1, 2, 3, 5, 8, 13, 21, 34, 55, 89]

FAMILIAS: dict[str, np.ndarray] = {
    "φ^n (n = 1…14)": np.array([PHI ** n for n in range(1, 15)]),
    "π: kπ/2 (k = 1…20), π², π³": np.array([k * np.pi / 2 for k in range(1, 21)] + [np.pi ** 2, np.pi ** 3]),
    "Fibonacci F_a/F_b (F ≤ 89)": np.array(sorted({a / b for a in FIB for b in FIB if a > b})),
}


def error_relativo(r: np.ndarray, objetivos: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Error relativo |r/obj − 1| al objetivo más cercano (en escala log) y su índice."""
    r = np.asarray(r, dtype=float)
    d = np.abs(np.log(r)[..., None] - np.log(objetivos))
    j = d.argmin(axis=-1)
    return np.expm1(np.take_along_axis(d, j[..., None], -1)[..., 0]), j


_SUP = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")


def nombre_objetivo(valor: float) -> str:
    """Nombre legible de un 'número especial': φ³, 5π/2, 13/8…"""
    for n in range(1, 15):
        if abs(valor - PHI ** n) < 1e-9:
            return "φ" if n == 1 else "φ" + str(n).translate(_SUP)
    if abs(valor - np.pi ** 2) < 1e-9:
        return "π²"
    if abs(valor - np.pi ** 3) < 1e-9:
        return "π³"
    m = valor / (np.pi / 2)
    if abs(m - round(m)) < 1e-9:
        k = int(round(m))
        return {1: "π/2", 2: "π"}.get(k, f"{k // 2}π" if k % 2 == 0 else f"{k}π/2")
    for a in FIB:
        for b in FIB:
            if a > b and abs(a / b - valor) < 1e-12:
                return f"{a}/{b}"
    return f"{valor:.4g}"
