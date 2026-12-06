"""Pruebas de los modelos nulos y de la línea de comandos."""
import numpy as np

from rosas.config import cargar, ruta_datos, normalizar
from rosas.nulo import perturbados, aleatorios, kepler_pares, metricas_sistemas, observado, pruebas, I_VT
from rosas.cli import main


def test_config_por_defecto_y_cambios():
    cfg = cargar(dibujo={"tema": "pergamino"})
    assert cfg["dibujo"]["tema"] == "pergamino"
    assert cfg["dibujo"]["modo"] == "lineas"
    assert normalizar("Júpiter") == "jupiter"


def test_generadores_ordenados():
    for T in (perturbados(100), aleatorios(100)):
        assert T.shape == (100, 8)
        assert np.all(np.diff(T, axis=1) > 0)


def test_venus_tierra_es_el_mejor_del_sistema_solar():
    obs = observado(3, 12, "c")
    assert np.nanargmin(np.where(np.isfinite(obs), obs, np.nan)) == I_VT


def test_pruebas_monotonas():
    """Mirar más pares solo puede hacer menos rara a Venus: p(par) ≤ p(7) ≤ p(28)."""
    M = metricas_sistemas(perturbados(5000, rng=np.random.default_rng(3)))
    p = pruebas(M, observado()[I_VT])
    assert p["par"] <= p["7"] <= p["28"]


def test_kepler_csv():
    Ti, Te = kepler_pares(ruta_datos(cargar(), "kepler_csv"))
    assert len(Ti) > 900 and np.all(Te > Ti)


def test_cli_dibujar(tmp_path):
    main(["dibujar", "venus", "tierra", "--dpi", "40", "--salida", str(tmp_path), "--sin-metricas"])
    assert (tmp_path / "fichas" / "venus-tierra_lineas.png").exists()


def test_cli_ratios_csv(tmp_path):
    from rosas.ratios import escribir_csv
    ruta = escribir_csv(tmp_path / "r.csv")
    lineas = ruta.read_text(encoding="utf-8").splitlines()
    assert len(lineas) == 29 and "Venus–Tierra" in "".join(lineas)
