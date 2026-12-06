# Geometría sagrada · Rosas planetarias

**¿El universo hace geometría o la hacemos nosotros?**

Cuando unes con una línea a Venus y a la Tierra cada pocos días durante 8 años, aparece una flor de cinco pétalos. Es una de las imágenes favoritas de la "geometría sagrada". Este proyecto la dibuja con órbitas reales para los **28 pares de planetas**, mide **qué tan cerrada** queda cada figura y se pregunta, con números y modelos nulos, si Venus es tan excepcional como se dice o si es **sesgo de selección**.

<p align="center">
  <img src="docs/galeria/venus-tierra_rosa.jpg" width="49%" alt="Rosa Venus–Tierra: 8 años de líneas entre los dos planetas, con la estrella de cinco puntas de sus conjunciones">
  <img src="docs/galeria/venus-tierra_animacion.gif" width="49%" alt="Animación de la rosa Venus–Tierra">
</p>

## La respuesta corta

| | |
|---|---|
| **Venus–Tierra es el par que mejor cierra del Sistema Solar** | Ciclo 13:8, cinco pétalos, la figura gira solo 2.4° cada 8 años (índice de cierre c = 0.033). Es el número 1 de 28 en 33 de 36 combinaciones de métrica. |
| **…pero no es excepcional** | Elegimos ese par *después* de mirar los 28. Corrigiendo por eso, un sistema planetario al azar produce una rosa igual de cerrada en **60–62 %** de los casos (79 % con pares reales de Kepler). En las 144 especificaciones de la prueba «mejor de 28» de la curva de especificación, p ≥ 9 %. |
| **φ, π y Fibonacci aparecen… como aparecen en cualquier sistema** | Venus–Tierra ≈ 13/8, Marte–Júpiter ≈ 2π (0.38 %), Marte–Saturno ≈ 5π (0.33 %). Con 81 números «especiales» en juego, el azar da tantas coincidencias como el Sistema Solar. |
| **La rosa es bella porque *no* es áurea** | φ es el número peor aproximable por fracciones. Si el cociente fuera exactamente φ, la figura giraría casi medio pétalo por ciclo y nunca se vería cerrada (c ≈ 0.44). |

El informe completo, con la metodología y las limitaciones, está en [`docs/informe.md`](docs/informe.md).

## Galería

| | | |
|---|---|---|
| ![Venus vista desde la Tierra](docs/galeria/venus-tierra_vista-desde-la-tierra.jpg) | ![Estrella de conjunciones Venus–Tierra durante 320 años](docs/galeria/venus-tierra_estrella-40-ciclos.jpg) | ![Júpiter–Saturno: el gran trígono](docs/galeria/jupiter-saturno_trigono.jpg) |
| **Venus vista desde la Tierra.** Los cinco bucles retrógrados del ciclo de 8 años que registraron los mayas. | **40 ciclos (320 años) de conjunciones.** El pentagrama gira 2.4° cada 8 años y dibuja una estrella con un hueco. | **Júpiter–Saturno.** El «gran trígono» de Kepler. La costura visible es la deriva de 8.5° por ciclo. |
| ![Marte visto desde la Tierra](docs/galeria/tierra-marte_bucles-de-marte.jpg) | ![Tema pergamino](docs/galeria/venus-tierra_pergamino.jpg) | ![Tabla de rosas de los 28 pares](docs/galeria/tabla-de-rosas.jpg) |
| **Marte visto desde la Tierra.** Siete bucles en 15 años, que no cierran (c = 0.37). | **Tema `pergamino`**, para imprimir. Tres ciclos de Venus–Tierra. | **Tabla de rosas.** Las 28 figuras y sus números en una sola matriz. |

### El análisis

| | |
|---|---|
| ![Mejor de 28](docs/galeria/mejor-de-28.png) | ![Curva de especificación](docs/galeria/curva-de-especificacion.png) |
| ![Ranking por par](docs/galeria/ranking-por-par.png) | ![Números especiales](docs/galeria/numeros-especiales.png) |

![Resonancias en Kepler](docs/galeria/kepler-resonancias.png)

## Instalación

Requiere Python 3.10 o superior. Si usas Anaconda ya tienes casi todo.

```bash
git clone https://github.com/Alex-Vazquez73/geometria_sagrada.git
cd geometria_sagrada
pip install -r requirements.txt
# o, para tener el comando `rosas` en la terminal:
pip install -e .
```

Para exportar MP4 necesitas [ffmpeg](https://ffmpeg.org/) (`brew install ffmpeg` en Mac). Sin él, las animaciones se guardan como GIF.

## Uso

```bash
python -m rosas planetas                                   # periodos de los 8 planetas
python -m rosas dibujar venus tierra                       # la ficha clásica (PNG 300 dpi)
python -m rosas dibujar venus tierra --ciclos 4 --tema pergamino --formatos png pdf
python -m rosas dibujar tierra marte --modo relativa       # Marte visto desde la Tierra
python -m rosas dibujar venus tierra --modo conjunciones --ciclos 40 --formatos svg
python -m rosas animar jupiter saturno --formato gif --segundos 8
python -m rosas tabla                                      # la tabla de rosas de los 28 pares
python -m rosas ratios                                     # CSV de los 28 cocientes + números especiales
python -m rosas analizar                                   # modelos nulos, curva de especificación, figuras
python -m rosas todo --config config/mi_config.yaml        # todo lo anterior, según tu YAML
```

Todo se guarda en `salidas/`. Cualquier comando acepta `--help`.

### Configuración

Copia [`config/default.yaml`](config/default.yaml), cambia lo que quieras y pásalo con `--config`. Lo más útil:

| Opción | Valores | Qué hace |
|---|---|---|
| `dibujo.modo` | `lineas`, `relativa`, `punto_medio`, `conjunciones` | Qué figura se traza |
| `dibujo.ciclos` / `dibujo.anios` | número | Cuánto tiempo se dibuja (más ciclos = se ve el giro) |
| `dibujo.dias_por_linea` | número | Densidad de líneas |
| `dibujo.render` | `densidad`, `vector` | PNG luminoso (acumulación tipo *datashader*) o líneas nítidas para SVG/PDF |
| `dibujo.tema` | `nocturno`, `pergamino`, `aurora` | Paleta y fondo |
| `modelo_orbital` | `kepler`, `circular` | Elipses reales (JPL) o círculos ideales |
| `salida.formatos`, `salida.dpi`, `salida.px` | | Formato y resolución |
| `animacion.*` | `formato`, `segundos`, `fps`, `lado_px` | Animación |
| `analisis.petalos`, `analisis.metrica` | `[3, 12]`, `c` | La especificación principal del análisis |
| `analisis.simulaciones` | número | Tamaño de los modelos nulos |

## Cómo está hecho

```
rosas/
├── efemerides.py   elementos orbitales de JPL + ecuación de Kepler
├── cierre.py       índice de cierre, fracciones continuas, métricas vectorizadas
├── constantes.py   familias φⁿ, kπ/2 y cocientes de Fibonacci
├── nulo.py         modelos nulos A (perturbado), B (aleatorio), C (Kepler)
├── analisis.py     pruebas, curva de especificación, coincidencias, resonancias
├── graficos.py     los 4 modos de dibujo y el render por densidad / vectorial
├── figuras.py      fichas, tabla de rosas y gráficas del análisis
├── animacion.py    MP4/GIF
├── ratios.py       tabla de los 28 cocientes
├── informe.py      resumen automático en Markdown
├── temas.py        paletas
├── config.py       YAML + línea de comandos
└── cli.py          python -m rosas …
datos/kepler_confirmados_multiplanetas.csv   periodos de 1 095 planetas confirmados en 432 sistemas
scripts/galeria.py                           regenera docs/galeria
tests/                                       pytest
```

El código está comentado en español y explica la matemática de cada paso.

```bash
python -m pytest -q
```

## Fuentes

- Elementos orbitales: JPL Solar System Dynamics, [*Approximate Positions of the Planets*](https://ssd.jpl.nasa.gov/planets/approx_pos.html), Tabla 1 (válida 1800–2050).
- Exoplanetas: tabla KOI acumulada de Kepler, planetas confirmados, [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/).
- Las demás referencias están en [`docs/informe.md`](docs/informe.md#fuentes).

## Licencia

[MIT](LICENSE). Puedes usar, modificar y redistribuir el código citando la fuente.
