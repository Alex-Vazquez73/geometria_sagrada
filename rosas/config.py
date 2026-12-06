"""Carga de la configuración: valores por defecto + YAML del usuario + línea de comandos."""
from __future__ import annotations

import copy
import unicodedata
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parent.parent
POR_DEFECTO = RAIZ / "config" / "default.yaml"


def _fusionar(base: dict, extra: dict) -> dict:
    out = copy.deepcopy(base)
    for k, v in (extra or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _fusionar(out[k], v)
        elif v is not None:
            out[k] = v
    return out


def cargar(ruta: str | Path | None = None, **cambios) -> dict:
    """Lee default.yaml, encima el YAML indicado y encima los cambios (dict anidado)."""
    with open(POR_DEFECTO, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    if ruta:
        with open(ruta, encoding="utf-8") as f:
            cfg = _fusionar(cfg, yaml.safe_load(f) or {})
    cfg = _fusionar(cfg, cambios)
    cfg["inicio"] = str(cfg["inicio"])
    return cfg


def normalizar(nombre: str) -> str:
    """'Júpiter' → 'jupiter'."""
    s = unicodedata.normalize("NFKD", nombre.strip().lower())
    return "".join(c for c in s if not unicodedata.combining(c))


def ruta_datos(cfg: dict, clave: str) -> Path:
    p = Path(cfg["analisis"][clave])
    return p if p.is_absolute() else RAIZ / p
