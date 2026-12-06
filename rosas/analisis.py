"""El análisis completo: ¿Venus es excepcional o es sesgo humano?

Produce un diccionario de resultados (que se guarda como JSON) con:
  principal   la especificación principal (3–12 pétalos, métrica c) en los 4 nulos
  por_par     percentil de cada uno de los 28 pares bajo el modelo A
  curva       la curva de especificación (432 combinaciones razonables)
  constantes  coincidencias con φ, π y Fibonacci, contra los mismos nulos
  kepler      razones entre planetas vecinos de Kepler (firma de resonancias)
"""
from __future__ import annotations

import itertools
import json
from pathlib import Path

import numpy as np

from .cierre import metrica_vectorizada
from .config import ruta_datos
from .constantes import FAMILIAS, error_relativo
from .efemerides import PLANETAS, ORDEN
from .nulo import (PARES, T_REAL, I_VT, I_TIERRA, perturbados, aleatorios, kepler_pares,
                   metricas_sistemas, observado, pruebas, pruebas_kepler)

NOMBRES = [PLANETAS[k].nombre for k in ORDEN]
ETIQ_PAR = [f"{NOMBRES[i]}–{NOMBRES[j]}" for i, j in PARES]
NULOS = ("A σ=5%", "A σ=10%", "B", "C Kepler")
REJILLA = np.geomspace(1e-3, 1.0, 160)  # valores de c para las curvas acumuladas


def _sistemas(nulo: str, n: int, cfg: dict, rng) -> np.ndarray | None:
    a = cfg["analisis"]
    if nulo == "A σ=5%":
        return perturbados(n, a["sigma_perturbacion"], rng)
    if nulo == "A σ=10%":
        return perturbados(n, 2 * a["sigma_perturbacion"], rng)
    if nulo == "B":
        return aleatorios(n, tuple(a["razon_vecinos"]), rng)
    return None  # C usa pares reales


def _candidatos(Ti, Te, k_max, metrica):
    """Arreglo (..., k_max) con la métrica de cada k (inf si el ciclo no es válido)."""
    return np.stack([metrica_vectorizada(Ti, Te, k, k, metrica).astype(np.float32)
                     for k in range(1, k_max + 1)], axis=-1)


def _pares_de(T):
    Ti = np.stack([T[:, i] for i, j in PARES], axis=1)
    Te = np.stack([T[:, j] for i, j in PARES], axis=1)
    return Ti, Te


def principal(cfg: dict) -> dict:
    a = cfg["analisis"]
    kmin, kmax = a["petalos"]; met = a["metrica"]; n = a["simulaciones"]
    rng = np.random.default_rng(a["semilla"])
    obs = observado(kmin, kmax, met)
    out = {"especificacion": {"petalos": [kmin, kmax], "metrica": met, "simulaciones": n},
           "rejilla": REJILLA.tolist(),
           "observado": {ETIQ_PAR[i]: (None if not np.isfinite(v) else float(v)) for i, v in enumerate(obs)},
           "venus_tierra": float(obs[I_VT]),
           "rango_vt_en_sistema_solar": int(np.sum(obs < obs[I_VT]) + 1),
           "pares_bajo_0.1_observados": int(np.sum(obs < 0.1)),
           "nulos": {}}
    for nulo in NULOS:
        if nulo == "C Kepler":
            Ti, Te = kepler_pares(ruta_datos(cfg, "kepler_csv"))
            m = metrica_vectorizada(Ti, Te, kmin, kmax, met)
            p = pruebas_kepler(m, obs[I_VT], n, rng)
            idx = rng.integers(0, len(m), (n, 28))
            bajo = (m[idx] < 0.1).sum(axis=1)
            extra = {"pares_kepler": int(len(m)), "pares_kepler_igual_o_mejor": int(np.sum(m <= obs[I_VT]))}
            mejor28 = m[idx].min(axis=1)
        else:
            M = metricas_sistemas(_sistemas(nulo, n, cfg, rng), kmin, kmax, met)
            p = pruebas(M, obs[I_VT])
            bajo = (M < 0.1).sum(axis=1)
            extra = {}
            mejor28 = M.min(axis=1)
        extra["ecdf_mejor28"] = [float(np.mean(mejor28 <= g)) for g in REJILLA]
        out["nulos"][nulo] = {"p": p, "pares_bajo_0.1_media": float(bajo.mean()),
                              "p_pares_bajo_0.1_ge_obs": float(np.mean(bajo >= out["pares_bajo_0.1_observados"])),
                              **extra}
    return out


def por_par(cfg: dict) -> list[dict]:
    """Percentil de cada par frente a su propia versión perturbada (modelo A)."""
    a = cfg["analisis"]
    kmin, kmax = a["petalos"]; met = a["metrica"]
    rng = np.random.default_rng(a["semilla"] + 1)
    obs = observado(kmin, kmax, met)
    M = metricas_sistemas(perturbados(a["simulaciones"] // 2, a["sigma_perturbacion"], rng), kmin, kmax, met)
    filas = []
    for i in range(28):
        col = M[:, i]
        fin = col[np.isfinite(col)]
        q = np.percentile(fin, [5, 25, 50, 75, 95]).tolist() if len(fin) > 100 else None
        filas.append({"par": ETIQ_PAR[i], "observado": None if not np.isfinite(obs[i]) else float(obs[i]),
                      "percentil": float(np.mean(col <= obs[i])) if np.isfinite(obs[i]) else None,
                      "fraccion_sin_cierre_nulo": float(np.mean(~np.isfinite(col))),
                      "cuantiles_nulo": q})
    return filas


def curva_especificacion(cfg: dict) -> list[dict]:
    a = cfg["analisis"]
    n = a["simulaciones_curva"]
    rng = np.random.default_rng(a["semilla"] + 2)
    kmins, kmaxs = (1, 2, 3), (6, 8, 12, 20)
    filas = []
    Ti_k, Te_k = kepler_pares(ruta_datos(cfg, "kepler_csv"))
    sistemas = {nulo: _sistemas(nulo, n, cfg, rng) for nulo in NULOS if nulo != "C Kepler"}
    idx7 = rng.integers(0, len(Ti_k), (n, 7)); idx28 = rng.integers(0, len(Ti_k), (n, 28))
    for met in ("c", "deriva", "deriva_por_vuelta"):
        obs_c = _candidatos(*_pares_de(T_REAL[None, :]), 20, met)[0]          # (28, 20)
        sim_c = {nulo: _candidatos(*_pares_de(T), 20, met) for nulo, T in sistemas.items()}
        kep_c = _candidatos(Ti_k, Te_k, 20, met)                             # (npares, 20)
        for kmin, kmax in itertools.product(kmins, kmaxs):
            obs = obs_c[:, kmin - 1:kmax].min(axis=1)
            vt = obs[I_VT]
            es_mejor = bool(np.all(obs[np.arange(28) != I_VT] > vt))
            for nulo in NULOS:
                if nulo == "C Kepler":
                    m = kep_c[:, kmin - 1:kmax].min(axis=1)
                    p = {"par": float(np.mean(m <= vt)),
                         "7": float(np.mean(m[idx7].min(axis=1) <= vt)),
                         "28": float(np.mean(m[idx28].min(axis=1) <= vt))}
                else:
                    M = sim_c[nulo][:, :, kmin - 1:kmax].min(axis=2)
                    p = pruebas(M, vt)
                for prueba, pv in p.items():
                    filas.append({"metrica": met, "k_min": kmin, "k_max": kmax, "nulo": nulo,
                                  "prueba": prueba, "p": pv, "vt": float(vt), "vt_es_el_mejor": es_mejor})
        del sim_c
    return filas


def constantes(cfg: dict) -> dict:
    a = cfg["analisis"]; n = a["simulaciones"] // 2
    rng = np.random.default_rng(a["semilla"] + 3)
    R = T_REAL[[j for i, j in PARES]] / T_REAL[[i for i, j in PARES]]
    Ti_k, Te_k = kepler_pares(ruta_datos(cfg, "kepler_csv"))
    Rk = Te_k / Ti_k
    nulos = {"A σ=5%": perturbados(n, a["sigma_perturbacion"], rng),
             "B": aleatorios(n, tuple(a["razon_vecinos"]), rng)}
    out = {}
    for fam, obj in FAMILIAS.items():
        err, j = error_relativo(R, obj)
        fila = {"objetivos": int(len(obj)), "pares": []}
        for umbral in (0.005, 0.01):
            fila[f"obs_{umbral}"] = int(np.sum(err < umbral))
        for i in np.argsort(err):
            fila["pares"].append({"par": ETIQ_PAR[i], "r": float(R[i]), "objetivo": float(obj[j[i]]),
                                  "error_pct": float(100 * err[i])})
        fila["nulos"] = {}
        for nulo, T in nulos.items():
            Ti, Te = _pares_de(T)
            e, _ = error_relativo(Te / Ti, obj)
            fila["nulos"][nulo] = {f"{u}": {"media": float((e < u).sum(1).mean()),
                                            "p": float(np.mean((e < u).sum(1) >= fila[f"obs_{u}"])),
                                            "hist": np.bincount((e < u).sum(1), minlength=12)[:12].tolist()}
                                   for u in (0.005, 0.01)}
        idx = rng.integers(0, len(Rk), (n, 28))
        e, _ = error_relativo(Rk[idx], obj)
        fila["nulos"]["C Kepler"] = {f"{u}": {"media": float((e < u).sum(1).mean()),
                                              "p": float(np.mean((e < u).sum(1) >= fila[f"obs_{u}"])),
                                              "hist": np.bincount((e < u).sum(1), minlength=12)[:12].tolist()}
                                     for u in (0.005, 0.01)}
        out[fam] = fila
    return out


def kepler_resonancias(cfg: dict) -> dict:
    Ti, Te = kepler_pares(ruta_datos(cfg, "kepler_csv"), solo_vecinos=True)
    r = Te / Ti
    res = {}
    for p, q in [(4, 3), (3, 2), (5, 3), (2, 1), (13, 8)]:
        d = r / (p / q) - 1
        res[f"{p}:{q}"] = {"justo_adentro_-2%_0": int(np.sum((d > -0.02) & (d < 0))),
                           "justo_afuera_0_+2%": int(np.sum((d >= 0) & (d < 0.02)))}
    return {"razones_vecinos": r.tolist(), "conteos": res, "pares_vecinos": int(len(r))}


def correr(cfg: dict, carpeta: Path, log=print) -> dict:
    carpeta.mkdir(parents=True, exist_ok=True)
    log("· especificación principal…"); R = {"principal": principal(cfg)}
    log("· percentil de cada par…");    R["por_par"] = por_par(cfg)
    log("· curva de especificación…"); R["curva"] = curva_especificacion(cfg)
    log("· φ, π y Fibonacci…");        R["constantes"] = constantes(cfg)
    log("· resonancias en Kepler…");   R["kepler"] = kepler_resonancias(cfg)
    with open(carpeta / "resultados.json", "w", encoding="utf-8") as f:
        json.dump(R, f, ensure_ascii=False, indent=1)
    return R
