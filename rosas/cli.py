"""Línea de comandos:  python -m rosas <comando> [opciones]

  planetas                      lista los planetas y sus periodos
  dibujar  venus tierra         ficha de un par (PNG/SVG/PDF)
  animar   venus tierra         animación MP4/GIF
  tabla                         la tabla de rosas de los 28 pares
  ratios                        CSV con los 28 cocientes + figura de números especiales
  analizar                      modelos nulos, curva de especificación y figuras
  todo                          todo lo anterior según el YAML

Ejemplos:
  python -m rosas dibujar venus tierra --ciclos 4 --tema pergamino --formatos png svg
  python -m rosas dibujar tierra marte --modo relativa
  python -m rosas animar jupiter saturno --formato gif --segundos 8
  python -m rosas todo --config config/mi_config.yaml
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

from .config import cargar, normalizar
from .efemerides import PLANETAS, ORDEN


def _planeta(nombre: str) -> str:
    k = normalizar(nombre)
    if k not in PLANETAS:
        raise SystemExit(f"No conozco el planeta '{nombre}'. Opciones: {', '.join(ORDEN)}")
    return k


def _pares(cfg) -> list[tuple[str, str]]:
    p = cfg["pares"]
    if p == "todos" or p == ["todos"]:
        import itertools
        return list(itertools.combinations(ORDEN, 2))
    out = []
    for s in p:
        a, b = s.split("-")
        out.append((_planeta(a), _planeta(b)))
    return out


def _comunes(sp):
    sp.add_argument("--config", help="YAML con tu configuración (se fusiona con config/default.yaml)")
    sp.add_argument("--tema", choices=["nocturno", "pergamino", "aurora"])
    sp.add_argument("--inicio", help="fecha de inicio AAAA-MM-DD")
    sp.add_argument("--modelo", choices=["kepler", "circular"], help="modelo orbital")
    sp.add_argument("--salida", help="carpeta de salida (por defecto: salidas/)")
    sp.add_argument("--formatos", nargs="+", choices=["png", "svg", "pdf"])
    sp.add_argument("--dpi", type=int)


def _dibujo(sp):
    sp.add_argument("planeta_a"); sp.add_argument("planeta_b")
    sp.add_argument("--modo", choices=["lineas", "relativa", "punto_medio", "conjunciones"])
    sp.add_argument("--ciclos", type=float, help="ciclos completos a dibujar")
    sp.add_argument("--anios", type=float, help="duración en años (ignora --ciclos)")
    sp.add_argument("--dias-por-linea", type=float)
    sp.add_argument("--observador", help="(modo relativa) planeta desde el que se mira")


def _cfg(args) -> dict:
    g = lambda k: getattr(args, k, None)  # noqa: E731
    cambios = {
        "inicio": g("inicio"), "modelo_orbital": g("modelo"),
        "dibujo": {"tema": g("tema"), "modo": g("modo"), "ciclos": g("ciclos"), "anios": g("anios"),
                   "dias_por_linea": g("dias_por_linea"), "render": g("render"),
                   "observador": normalizar(g("observador")) if g("observador") else None,
                   "exposicion": g("exposicion")},
        "salida": {"carpeta": g("salida"), "formatos": g("formatos"), "dpi": g("dpi"), "px": g("px")},
        "animacion": {"formato": g("formato"), "segundos": g("segundos"), "fps": g("fps"), "lado_px": g("lado_px")},
        "analisis": {"simulaciones": g("simulaciones"), "simulaciones_curva": g("simulaciones_curva"),
                     "semilla": g("semilla")},
    }
    cfg = cargar(g("config"), **cambios)
    if g("sin_orbitas"): cfg["dibujo"]["mostrar"]["orbitas"] = False
    if g("sin_conjunciones"): cfg["dibujo"]["mostrar"]["conjunciones"] = False
    if g("sin_metricas"): cfg["dibujo"]["mostrar"]["metricas"] = False
    if (cfg["dibujo"]["render"] == "densidad" and cfg["dibujo"]["modo"] != "conjunciones"
            and any(f in ("svg", "pdf") for f in cfg["salida"]["formatos"])):
        print("  nota: en SVG/PDF el render por densidad queda como imagen incrustada; usa --render vector para líneas nítidas")
    return cfg


def _carpeta(cfg) -> Path:
    return Path(cfg["salida"]["carpeta"])


def cmd_planetas(args):
    print(f"{'clave':10s} {'nombre':10s} {'periodo (días)':>15s} {'periodo (años)':>15s}")
    for k in ORDEN:
        p = PLANETAS[k]
        print(f"{k:10s} {p.nombre:10s} {p.periodo_dias:15.4f} {p.periodo_dias / 365.25:15.4f}")


def cmd_dibujar(args, cfg=None, a=None, b=None):
    from .figuras import ficha_par
    cfg = cfg or _cfg(args)
    a = a or _planeta(args.planeta_a); b = b or _planeta(args.planeta_b)
    modo = cfg["dibujo"]["modo"]
    rutas = ficha_par(cfg, a, b, _carpeta(cfg) / "fichas" / f"{a}-{b}_{modo}")
    for r in rutas:
        print(f"  ✓ {r}")


def cmd_animar(args, cfg=None, a=None, b=None):
    from .animacion import animar
    cfg = cfg or _cfg(args)
    a = a or _planeta(args.planeta_a); b = b or _planeta(args.planeta_b)
    modo = cfg["dibujo"]["modo"]
    r = animar(cfg, a, b, _carpeta(cfg) / "animaciones" / f"{a}-{b}_{modo}")
    print(f"  ✓ {r}")


def cmd_tabla(args, cfg=None):
    from .figuras import tabla_de_rosas
    cfg = cfg or _cfg(args)
    for r in tabla_de_rosas(cfg, _carpeta(cfg) / "tabla_de_rosas"):
        print(f"  ✓ {r}")


def cmd_ratios(args, cfg=None):
    from .ratios import escribir_csv
    from .analisis import constantes
    from .figuras import numeros_especiales
    cfg = cfg or _cfg(args)
    print(f"  ✓ {escribir_csv(_carpeta(cfg) / 'ratios_28_pares.csv', *cfg['analisis']['petalos'])}")
    for r in numeros_especiales(cfg, constantes(cfg), _carpeta(cfg) / "analisis" / "numeros_especiales"):
        print(f"  ✓ {r}")


def cmd_analizar(args, cfg=None):
    from . import figuras as F
    from .analisis import correr
    from .informe import resumen_md
    cfg = cfg or _cfg(args)
    out = _carpeta(cfg) / "analisis"
    R = correr(cfg, out, log=lambda s: print(" ", s))
    for f, datos, nombre in [(F.mejor_de_28, R["principal"], "mejor_de_28"), (F.ranking, R["por_par"], "ranking_por_par"),
                             (F.curva, R["curva"], "curva_de_especificacion"), (F.numeros_especiales, R["constantes"], "numeros_especiales"),
                             (F.kepler_resonancias, R["kepler"], "kepler_resonancias")]:
        for r in f(cfg, datos, out / nombre):
            print(f"  ✓ {r}")
    md = out / "resumen.md"
    md.write_text(resumen_md(R), encoding="utf-8")
    print(f"  ✓ {md}  (resultados completos en {out / 'resultados.json'})")


def cmd_todo(args):
    cfg = _cfg(args)
    t0 = time.time()
    pares = _pares(cfg)
    print("▸ fichas"); [cmd_dibujar(None, cfg, a, b) for a, b in pares]
    print("▸ animación"); cmd_animar(None, cfg, *pares[0])
    print("▸ tabla de rosas"); cmd_tabla(None, cfg)
    print("▸ análisis"); cmd_analizar(None, cfg)
    from .ratios import escribir_csv
    print(f"  ✓ {escribir_csv(_carpeta(cfg) / 'ratios_28_pares.csv', *cfg['analisis']['petalos'])}")
    print(f"listo en {time.time() - t0:.0f} s → {_carpeta(cfg).resolve()}")


def main(argv=None):
    p = argparse.ArgumentParser(prog="python -m rosas", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("planetas", help="lista planetas y periodos").set_defaults(f=cmd_planetas)

    d = sub.add_parser("dibujar", help="ficha de un par"); _comunes(d); _dibujo(d)
    d.add_argument("--render", choices=["densidad", "vector"])
    d.add_argument("--px", type=int, help="resolución del lienzo de densidad")
    d.add_argument("--exposicion", type=float)
    d.add_argument("--sin-orbitas", action="store_true"); d.add_argument("--sin-conjunciones", action="store_true")
    d.add_argument("--sin-metricas", action="store_true")
    d.set_defaults(f=cmd_dibujar)

    a = sub.add_parser("animar", help="animación MP4/GIF"); _comunes(a); _dibujo(a)
    a.add_argument("--formato", choices=["mp4", "gif"]); a.add_argument("--segundos", type=float)
    a.add_argument("--fps", type=int); a.add_argument("--lado-px", type=int)
    a.set_defaults(f=cmd_animar)

    t = sub.add_parser("tabla", help="tabla de rosas 8×8"); _comunes(t); t.set_defaults(f=cmd_tabla)
    r = sub.add_parser("ratios", help="CSV de ratios + números especiales"); _comunes(r); r.set_defaults(f=cmd_ratios)
    for nombre, fn, ayuda in [("analizar", cmd_analizar, "modelos nulos y curva de especificación"),
                              ("todo", cmd_todo, "todo según el YAML")]:
        s = sub.add_parser(nombre, help=ayuda); _comunes(s)
        s.add_argument("--simulaciones", type=int); s.add_argument("--simulaciones-curva", type=int)
        s.add_argument("--semilla", type=int)
        s.set_defaults(f=fn)
    args = p.parse_args(argv)
    args.f(args)


if __name__ == "__main__":
    main(sys.argv[1:])
