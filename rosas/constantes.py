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
