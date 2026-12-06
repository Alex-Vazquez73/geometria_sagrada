"""¿Qué tan 'cerrada' queda la figura de un par de planetas?

Idea central
------------
Sea T_i el periodo del planeta interior y T_e el del exterior (r = T_e/T_i > 1).
Entre dos conjunciones (un periodo sinódico S) el planeta exterior avanza

    x = T_i / (T_e − T_i) = 1 / (r − 1)   vueltas.

Tras k periodos sinódicos el exterior ha dado k·x vueltas. Si k·x es casi un
entero q, las conjunciones regresan casi al mismo lugar: la figura se cierra
con simetría de orden k (k "pétalos"), en un ciclo de q vueltas del exterior
y p = q + k vueltas del interior.  r ≈ p/q.

El desajuste por ciclo es la deriva δ = 360°·(k·x − q): la figura entera gira δ.
Como los pétalos están separados 360°/k, la fracción de pétalo que se pierde
en cada ciclo es

    c = k · |k·x − q|      (índice de cierre; 0 = cierre perfecto)

Al primer orden, c ≈ q²·|r − p/q|: la calidad diofántica clásica de la
aproximación racional p/q. El criterio visual y el aritmético coinciden.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from math import floor, gcd

import numpy as np


@dataclass
class Cierre:
    k: int              # pétalos = periodos sinódicos por ciclo
    q: int              # vueltas del planeta exterior por ciclo
    p: int              # vueltas del planeta interior por ciclo
    c: float            # índice de cierre (fracción de pétalo que gira por ciclo)
    deriva_grados: float  # giro de la figura completa por ciclo
    ciclo_anios: float
    anios_medio_petalo: float  # tiempo hasta que la figura gira medio pétalo (máxima borrosidad)

    def dict(self):
        return asdict(self)


def candidatos(T_i: float, T_e: float, k_min: int = 1, k_max: int = 12, q_min: int = 1) -> list[Cierre]:
    """Todas las aproximaciones con k_min ≤ k ≤ k_max y al menos q_min vueltas del exterior."""
    r = T_e / T_i
    x = 1.0 / (r - 1.0)
    S = 1.0 / (1.0 / T_i - 1.0 / T_e)  # periodo sinódico [días]
    out = []
    for k in range(k_min, k_max + 1):
        q = int(round(k * x))
        if q < q_min or gcd(k, q) != 1:   # (k, q) no primitivo = la misma figura repetida
            continue
        d = k * x - q
        c = k * abs(d)
        ciclo = k * S / 365.25
        out.append(Cierre(k, q, q + k, c, 360.0 * d, ciclo,
                          ciclo / (2 * c) if c > 0 else np.inf))
    return out


def mejor_cierre(T_i: float, T_e: float, k_min: int = 3, k_max: int = 12, q_min: int = 1) -> Cierre | None:
    """La mejor aproximación dentro del 'presupuesto' de pétalos; None si no hay ninguna."""
    cs = candidatos(T_i, T_e, k_min, k_max, q_min)
    return min(cs, key=lambda z: z.c) if cs else None


def fraccion_continua(r: float, n: int = 8) -> list[int]:
    """Coeficientes [a0; a1, a2, ...] de la fracción continua de r."""
    a = []
    for _ in range(n):
        ai = floor(r + 1e-9)          # tolerancia al redondeo de punto flotante
        a.append(ai)
        f = r - ai
        if abs(f) < 1e-9:
            break
        r = 1.0 / f
    return a


def convergentes(a: list[int]) -> list[tuple[int, int]]:
    """Convergentes p/q de una fracción continua."""
    p0, q0, p1, q1 = 1, 0, a[0], 1
    out = [(p1, q1)]
    for ai in a[1:]:
        p0, q0, p1, q1 = p1, q1, ai * p1 + p0, ai * q1 + q0
        out.append((p1, q1))
    return out


def c_vectorizado(x: np.ndarray, k_min: int = 3, k_max: int = 12, q_min: int = 1) -> np.ndarray:
    """Índice de cierre mínimo para muchos valores de x a la vez (modelo nulo)."""
    x = np.asarray(x, dtype=float)
    best = np.full(x.shape, np.inf)
    for k in range(k_min, k_max + 1):
        kx = k * x
        q = np.rint(kx)
        prim = np.gcd(k, q.astype(np.int64)) == 1
        c = np.where((q >= q_min) & prim, k * np.abs(kx - q), np.inf)
        best = np.minimum(best, c)
    return best


METRICAS = {
    "c": "índice de cierre c (fracción de pétalo que gira por ciclo)",
    "deriva": "giro de la figura por ciclo (grados)",
    "deriva_por_vuelta": "giro de la figura por cada vuelta del planeta exterior (grados)",
}


def metrica_vectorizada(T_i: np.ndarray, T_e: np.ndarray, k_min: int = 3, k_max: int = 12,
                        metrica: str = "c", q_min: int = 1) -> np.ndarray:
    """Mejor valor (mínimo) de la métrica elegida para muchos pares a la vez.

    T_i, T_e: arreglos del mismo tamaño (periodos interior/exterior, en días).
    Devuelve np.inf donde no hay ningún ciclo válido dentro del presupuesto.
    """
    T_i = np.asarray(T_i, dtype=float); T_e = np.asarray(T_e, dtype=float)
    x = T_i / (T_e - T_i)
    S = T_i * T_e / (T_e - T_i)  # periodo sinódico [días]
    best = np.full(np.broadcast(T_i, T_e).shape, np.inf)
    for k in range(k_min, k_max + 1):
        kx = k * x
        q = np.rint(kx)
        d = np.abs(kx - q)
        ok = (q >= q_min) & (np.gcd(k, q.astype(np.int64)) == 1)
        if metrica == "c":
            m = k * d
        elif metrica == "deriva":
            m = 360.0 * d
        elif metrica == "deriva_por_vuelta":
            # giro por vuelta del exterior: no depende de la escala de tiempo, así que
            # compara igual al Sistema Solar con sistemas de Kepler (periodos de días)
            m = 360.0 * d / np.maximum(q, 1)
        else:
            raise ValueError(f"métrica desconocida: {metrica}")
        best = np.minimum(best, np.where(ok, m, np.inf))
    return best
