"""Pruebas de la matemática del cierre."""
import numpy as np
import pytest

from rosas.cierre import (candidatos, mejor_cierre, fraccion_continua, convergentes,
                          c_vectorizado, metrica_vectorizada)
from rosas.constantes import PHI, error_relativo, FAMILIAS, nombre_objetivo
from rosas.efemerides import PLANETAS


def test_razon_exacta_13_8_cierra_perfecto():
    cz = mejor_cierre(8.0, 13.0)
    assert (cz.p, cz.q, cz.k) == (13, 8, 5)
    assert cz.c == pytest.approx(0.0, abs=1e-12)


def test_venus_tierra_valores_conocidos():
    cz = mejor_cierre(PLANETAS["venus"].periodo_dias, PLANETAS["tierra"].periodo_dias)
    assert (cz.p, cz.q, cz.k) == (13, 8, 5)
    assert cz.deriva_grados == pytest.approx(-2.41, abs=0.02)   # el pentagrama gira ~2.4° cada 8 años
    assert cz.ciclo_anios == pytest.approx(7.99, abs=0.01)
    assert cz.c == pytest.approx(0.0335, abs=5e-4)


def test_c_aproxima_calidad_diofantica():
    """c ≈ q²·|r − p/q| (al primer orden)."""
    Ti, Te = 224.7008, 365.2564
    cz = mejor_cierre(Ti, Te)
    r = Te / Ti
    assert cz.c == pytest.approx(cz.q ** 2 * abs(r - cz.p / cz.q), rel=0.05)


def test_phi_es_mal_aproximable():
    """Si el cociente fuera φ, ninguna figura de 3–12 pétalos cerraría bien."""
    c = c_vectorizado(np.array([1 / (PHI - 1)]), 3, 12)[0]
    assert c > 0.4


def test_solo_ciclos_primitivos():
    for z in candidatos(100.0, 196.0, 1, 12):
        assert np.gcd(z.k, z.q) == 1


def test_fraccion_continua_y_convergentes():
    assert fraccion_continua(13 / 8, 8) == [1, 1, 1, 1, 2]
    assert convergentes([1, 1, 1, 1, 2])[-1] == (13, 8)


def test_vectorizado_coincide_con_escalar():
    rng = np.random.default_rng(0)
    Ti = rng.uniform(50, 500, 200); Te = Ti * rng.uniform(1.2, 8, 200)
    v = metrica_vectorizada(Ti, Te, 3, 12, "c")
    for a, b, x in zip(Ti, Te, v):
        cz = mejor_cierre(a, b, 3, 12)
        if cz is None:
            assert np.isinf(x)
        else:
            assert x == pytest.approx(cz.c, rel=1e-6)


def test_constantes():
    err, j = error_relativo(np.array([2 * np.pi * 1.001]), FAMILIAS["π: kπ/2 (k = 1…20), π², π³"])
    assert err[0] == pytest.approx(0.001, rel=1e-3)
    assert nombre_objetivo(2 * np.pi) == "2π"
    assert nombre_objetivo(PHI ** 10) == "φ¹⁰"
    assert nombre_objetivo(13 / 8) == "13/8"
