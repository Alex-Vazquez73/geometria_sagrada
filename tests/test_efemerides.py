"""Pruebas de las posiciones planetarias."""
import numpy as np
import pytest

from rosas.efemerides import PLANETAS, posiciones, fecha_a_jd, J2000_JD
from rosas.graficos import conjunciones, tiempos, geometria


def test_fecha_juliana():
    assert fecha_a_jd("2000-01-01") == pytest.approx(J2000_JD - 0.5)


@pytest.mark.parametrize("clave", list(PLANETAS))
def test_distancia_entre_perihelio_y_afelio(clave):
    p = PLANETAS[clave]
    jd = fecha_a_jd("2026-01-01") + np.linspace(0, p.periodo_dias, 400)
    r = np.linalg.norm(posiciones(clave, jd), axis=1)
    a, e = p.a[0], p.e[0]
    assert r.min() == pytest.approx(a * (1 - e), rel=3e-3)
    assert r.max() == pytest.approx(a * (1 + e), rel=3e-3)


def test_periodo_de_la_tierra():
    assert PLANETAS["tierra"].periodo_dias == pytest.approx(365.256, abs=0.01)


def test_cinco_conjunciones_en_ocho_anios():
    jd = tiempos("2026-01-01", 7.99, 1)
    assert len(conjunciones("venus", "tierra", jd)) == 5


def test_conjuncion_de_venus_2026():
    """Conjunción inferior de Venus: 24 de octubre de 2026 (±2 días con elementos medios)."""
    jd = tiempos("2026-01-01", 1.0, 1)
    tc = conjunciones("venus", "tierra", jd)
    assert len(tc) == 1
    assert tc[0] == pytest.approx(fecha_a_jd("2026-10-24"), abs=2.0)


@pytest.mark.parametrize("modo", ["lineas", "relativa", "punto_medio", "conjunciones"])
def test_modos_de_geometria(modo):
    g = geometria(modo, "venus", "tierra", "2026-01-01", 8, 5)
    assert g["A"].shape == g["B"].shape and g["A"].shape[1] == 2
    assert len(g["s"]) == len(g["A"])
