"""Regenera las imágenes livianas de docs/galeria/ que usa el README.

    python scripts/galeria.py

Las fichas se guardan en JPG (fondo oscuro con degradados: pesa ~10 veces menos
que PNG); las gráficas del análisis, en PNG.
"""
import json
import shutil
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from PIL import Image  # noqa: E402

from rosas.config import cargar  # noqa: E402
from rosas import figuras as F  # noqa: E402
from rosas.animacion import animar  # noqa: E402
from rosas.analisis import correr  # noqa: E402

DESTINO = RAIZ / "docs" / "galeria"
DESTINO.mkdir(parents=True, exist_ok=True)
tmp = Path(tempfile.mkdtemp())


def a_jpg(png: Path, nombre: str, ancho: int = 1200):
    im = Image.open(png).convert("RGB")
    im = im.resize((ancho, int(ancho * im.size[1] / im.size[0])), Image.LANCZOS)
    im.save(DESTINO / f"{nombre}.jpg", quality=88, optimize=True, progressive=True)
    print("  ✓", DESTINO / f"{nombre}.jpg")


fichas = [
    ("venus", "tierra", {}, "venus-tierra_rosa"),
    ("venus", "tierra", {"modo": "relativa"}, "venus-tierra_vista-desde-la-tierra"),
    ("venus", "tierra", {"modo": "conjunciones", "ciclos": 40}, "venus-tierra_estrella-40-ciclos"),
    ("jupiter", "saturno", {}, "jupiter-saturno_trigono"),
    ("tierra", "marte", {"modo": "relativa"}, "tierra-marte_bucles-de-marte"),
    ("venus", "tierra", {"ciclos": 3}, "venus-tierra_pergamino"),
]
for a, b, dib, nombre in fichas:
    cambios = {"dibujo": dib, "salida": {"dpi": 150, "formatos": ["png"], "px": 1800}}
    if nombre.endswith("pergamino"):
        cambios["dibujo"] = {**dib, "tema": "pergamino"}
    cfg = cargar(**cambios)
    (png,) = F.ficha_par(cfg, a, b, tmp / nombre)
    a_jpg(png, nombre)

cfg = cargar(tabla={"px_por_celda": 300, "dpi": 120})
(png,) = F.tabla_de_rosas(cfg, tmp / "tabla")
a_jpg(png, "tabla-de-rosas", 1600)

cfg = cargar(salida={"dpi": 110, "formatos": ["png"]})
R = correr(cfg, tmp / "analisis", log=lambda s: print(" ", s))
for f, datos, nombre in [(F.mejor_de_28, R["principal"], "mejor-de-28"), (F.ranking, R["por_par"], "ranking-por-par"),
                         (F.curva, R["curva"], "curva-de-especificacion"), (F.numeros_especiales, R["constantes"], "numeros-especiales"),
                         (F.kepler_resonancias, R["kepler"], "kepler-resonancias")]:
    (png,) = f(cfg, datos, tmp / nombre)
    shutil.copy(png, DESTINO / f"{nombre}.png"); print("  ✓", DESTINO / f"{nombre}.png")
with open(DESTINO / "resultados.json", "w", encoding="utf-8") as fh:
    json.dump({k: v for k, v in R.items() if k != "kepler"}, fh, ensure_ascii=False, indent=1)

# GIF liviano: MP4 primero y luego ffmpeg con paleta optimizada (~10 veces menos peso que Pillow)
cfg = cargar(animacion={"formato": "mp4", "segundos": 7, "fps": 24, "lado_px": 720, "pausa_final": 1.5})
mp4 = animar(cfg, "venus", "tierra", tmp / "anim")
gif = DESTINO / "venus-tierra_animacion.gif"
if shutil.which("ffmpeg") and mp4.suffix == ".mp4":
    import subprocess
    filtro = "fps=12,scale=420:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96[p];[b][p]paletteuse=dither=bayer:bayer_scale=4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(mp4), "-vf", filtro, str(gif)], check=True)
else:
    shutil.copy(mp4, gif)
print("  ✓", gif)
