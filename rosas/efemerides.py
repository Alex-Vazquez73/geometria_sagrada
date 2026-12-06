"""Posiciones heliocéntricas de los planetas.

Fuente: JPL Solar System Dynamics, "Approximate Positions of the Planets",
Tabla 1 (elementos keplerianos medios y sus tasas, válidos 1800–2050 d. C.).
https://ssd.jpl.nasa.gov/planets/approx_pos.html

Fuera de 1800–2050 los elementos se extrapolan linealmente: sirve para
dibujar, no para efemérides de precisión.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime

import numpy as np

J2000_JD = 2451545.0          # 2000-01-01 12:00 TT
DIAS_SIGLO = 36525.0


@dataclass(frozen=True)
class Planeta:
    nombre: str
    # valor en J2000 y tasa por siglo juliano: a [UA], e, I [°], L [°], ϖ [°], Ω [°]
    a: tuple[float, float]
    e: tuple[float, float]
    I: tuple[float, float]
    L: tuple[float, float]
    peri: tuple[float, float]
    nodo: tuple[float, float]

    @property
    def periodo_dias(self) -> float:
        """Periodo sideral medio derivado de la tasa de longitud media."""
        return 360.0 * DIAS_SIGLO / self.L[1]


PLANETAS: dict[str, Planeta] = {
    "mercurio": Planeta("Mercurio", (0.38709927, 0.00000037), (0.20563593, 0.00001906),
                        (7.00497902, -0.00594749), (252.25032350, 149472.67411175),
                        (77.45779628, 0.16047689), (48.33076593, -0.12534081)),
    "venus":    Planeta("Venus", (0.72333566, 0.00000390), (0.00677672, -0.00004107),
                        (3.39467605, -0.00078890), (181.97909950, 58517.81538729),
                        (131.60246718, 0.00268329), (76.67984255, -0.27769418)),
    "tierra":   Planeta("Tierra", (1.00000261, 0.00000562), (0.01671123, -0.00004392),
                        (-0.00001531, -0.01294668), (100.46457166, 35999.37244981),
                        (102.93768193, 0.32327364), (0.0, 0.0)),
    "marte":    Planeta("Marte", (1.52371034, 0.00001847), (0.09339410, 0.00007882),
                        (1.84969142, -0.00813131), (-4.55343205, 19140.30268499),
                        (-23.94362959, 0.44441088), (49.55953891, -0.29257343)),
    "jupiter":  Planeta("Júpiter", (5.20288700, -0.00011607), (0.04838624, -0.00013253),
                        (1.30439695, -0.00183714), (34.39644051, 3034.74612775),
                        (14.72847983, 0.21252668), (100.47390909, 0.20469106)),
    "saturno":  Planeta("Saturno", (9.53667594, -0.00125060), (0.05386179, -0.00050991),
                        (2.48599187, 0.00193609), (49.95424423, 1222.49362201),
                        (92.59887831, -0.41897216), (113.66242448, -0.28867794)),
    "urano":    Planeta("Urano", (19.18916464, -0.00196176), (0.04725744, -0.00004397),
                        (0.77263783, -0.00242939), (313.23810451, 428.48202785),
                        (170.95427630, 0.40805281), (74.01692503, 0.04240589)),
    "neptuno":  Planeta("Neptuno", (30.06992276, 0.00026291), (0.00859048, 0.00005105),
                        (1.77004347, 0.00035372), (-55.12002969, 218.45945325),
                        (44.96476227, -0.32241464), (131.78422574, -0.00508664)),
}
ORDEN = list(PLANETAS)  # de dentro hacia fuera


def fecha_a_jd(f: str | date | datetime) -> float:
    """Fecha (ISO 'AAAA-MM-DD' o date) → día juliano (calendario gregoriano, 0h)."""
    if isinstance(f, str):
        f = date.fromisoformat(f)
    return f.toordinal() + 1721424.5


def _kepler(M: np.ndarray, e: np.ndarray) -> np.ndarray:
    """Resuelve E − e·sin E = M (radianes) por Newton, vectorizado."""
    E = M + e * np.sin(M)
    for _ in range(12):
        E = E - (E - e * np.sin(E) - M) / (1.0 - e * np.cos(E))
    return E


def posiciones(clave: str, jd: np.ndarray, modelo: str = "kepler") -> np.ndarray:
    """Coordenadas heliocéntricas eclípticas (x, y, z) en UA, forma (n, 3).

    modelo = "kepler"   → elipse real con excentricidad e inclinación.
    modelo = "circular" → círculo de radio a, recorrido con la longitud media.
    """
    p = PLANETAS[clave]
    T = (np.asarray(jd, dtype=float) - J2000_JD) / DIAS_SIGLO
    el = lambda par: par[0] + par[1] * T  # noqa: E731
    a, L = el(p.a), np.radians(el(p.L))
    if modelo == "circular":
        return np.stack([a * np.cos(L), a * np.sin(L), np.zeros_like(L)], axis=-1)

    e, I = el(p.e), np.radians(el(p.I))
    varpi, Om = np.radians(el(p.peri)), np.radians(el(p.nodo))
    w = varpi - Om
    M = np.mod(L - varpi + np.pi, 2 * np.pi) - np.pi
    E = _kepler(M, e)
    xp = a * (np.cos(E) - e)
    yp = a * np.sqrt(1 - e**2) * np.sin(E)
    cw, sw, cO, sO, cI, sI = np.cos(w), np.sin(w), np.cos(Om), np.sin(Om), np.cos(I), np.sin(I)
    x = (cw * cO - sw * sO * cI) * xp + (-sw * cO - cw * sO * cI) * yp
    y = (cw * sO + sw * cO * cI) * xp + (-sw * sO + cw * cO * cI) * yp
    z = (sw * sI) * xp + (cw * sI) * yp
    return np.stack([x, y, z], axis=-1)


def par_ordenado(a: str, b: str) -> tuple[str, str]:
    """Devuelve (interior, exterior) según el orden heliocéntrico."""
    return (a, b) if ORDEN.index(a) < ORDEN.index(b) else (b, a)
