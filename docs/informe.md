# Rosas planetarias: ¿es excepcional Venus?

**Informe metodológico y de resultados** · versión 1.0 · 6 de diciembre de 2026

Todas las cifras de este informe salen de `python -m rosas analizar` con la configuración por defecto (`config/default.yaml`, semilla 42, 200 000 simulaciones por modelo nulo y 40 000 por cada punto de la curva de especificación). Los números exactos están en [`docs/galeria/resultados.json`](galeria/resultados.json); la tabla de los 28 cocientes se regenera con `python -m rosas ratios`.

---

## 1. La pregunta

Si unes con una línea a Venus y a la Tierra cada pocos días durante ocho años, aparece una flor de cinco pétalos casi perfecta. Es una de las imágenes emblemáticas de la "geometría sagrada", y suele presentarse como prueba de un orden armónico (áureo, incluso) en el Sistema Solar.

La pregunta de este proyecto tiene dos partes:

1. **Descriptiva.** ¿Qué figura traza cada uno de los 28 pares de planetas y qué tan *cerrada* queda?
2. **Inferencial.** ¿Es la rosa de Venus tan cerrada que resulte improbable por azar, o es lo que cabe esperar *de algún par* en *cualquier* sistema de ocho planetas, una vez que escogimos ese par precisamente porque era bonito?

La segunda parte es la que importa: el problema no es si la rosa es bella (lo es), sino si su belleza es evidencia de algo.

## 2. Datos

| Fuente | Qué se usa |
|---|---|
| JPL, *Approximate Positions of the Planets*, Tabla 1 (Standish) | Elementos keplerianos medios (a, e, I, L, ϖ, Ω) y sus tasas por siglo, válidos 1800–2050. Periodo sidéreo = 360° × 36 525 d / tasa de L. |
| NASA Exoplanet Archive, tabla KOI acumulada | Periodos orbitales de 1 095 planetas **confirmados** en 432 sistemas con dos o más planetas (`datos/kepler_confirmados_multiplanetas.csv`). Dan 993 pares internos de un mismo sistema, de los cuales 663 son vecinos. |

Las posiciones se calculan resolviendo la ecuación de Kepler con 12 iteraciones de Newton (precisión de máquina para estas excentricidades) y se proyectan al plano de la eclíptica. Una prueba automática verifica que el modelo reproduce la conjunción inferior de Venus del 24 de octubre de 2026 con error menor de dos días.

## 3. La métrica: el índice de cierre

Sea T_i el periodo del planeta interior, T_e el del exterior y r = T_e / T_i > 1.

Entre dos conjunciones consecutivas (un periodo sinódico S) el planeta exterior avanza

  **x = 1 / (r − 1)** vueltas.

Tras k periodos sinódicos ha avanzado k·x vueltas. Si k·x está muy cerca de un entero q, las conjunciones regresan casi al mismo sitio: la figura se cierra con **k pétalos** en un ciclo de q vueltas del exterior y p = q + k del interior, es decir, r ≈ p/q.

El desajuste por ciclo es una rotación de la figura entera, la **deriva** δ = 360° · (k·x − q). Como los pétalos están separados 360°/k, la fracción de pétalo que se pierde en cada ciclo es el **índice de cierre**

  **c = k · |k·x − q|**  (0 = cierre perfecto; 0.5 = la figura gira medio pétalo y se emborrona).

Al primer orden, c ≈ q² · |r − p/q|. Es exactamente la *calidad diofántica* de la aproximación racional p/q: el criterio visual ("¿se cierra la flor?") y el aritmético ("¿qué tan bien aproxima una fracción sencilla al cociente?") resultan ser el mismo.

**Especificación principal (fijada antes de correr los nulos):**

- entre 3 y 12 pétalos: con menos no hay "rosa", con más la figura es ilegible a simple vista;
- (k, q) primitivo, mcd(k, q) = 1, para no contar la misma figura repetida;
- q ≥ 1;
- para cada par, c es el **mejor** cierre dentro de ese presupuesto.

Bajo esta especificación, **13 de los 28 pares no tienen ningún cierre de 3 a 12 pétalos**: son los pares muy desiguales (Mercurio con los gigantes, Tierra–Urano, Urano–Neptuno…), donde el planeta exterior apenas se mueve durante 12 periodos sinódicos y q queda en cero, o donde el único q disponible no es primitivo.

## 4. Resultados descriptivos: los 28 pares

### 4.1 Ranking de cierre

| # | Par | r = T_e/T_i | Ciclo p:q | Pétalos | c | Giro por ciclo | Duración del ciclo |
|---|---|---|---|---|---|---|---|
| 1 | **Venus–Tierra** | 1.6255 | 13:8 | 5 | **0.033** | −2.4° | 8.0 años |
| 2 | Júpiter–Saturno | 2.4824 | 5:2 | 3 | 0.071 | +8.5° | 59.6 años |
| 3 | Júpiter–Urano | 7.0826 | 7:1 | 6 | 0.081 | −4.9° | 82.9 años |
| 4 | Tierra–Júpiter | 11.862 | 12:1 | 11 | 0.139 | +4.6° | 12.0 años |
| 5 | Mercurio–Tierra | 4.1521 | 4:1 | 3 | 0.145 | −17.4° | 0.95 años |
| 6 | Mercurio–Marte | 7.8093 | 8:1 | 7 | 0.196 | +10.1° | 1.9 años |
| 7 | Mercurio–Venus | 2.5543 | 5:2 | 3 | 0.210 | −25.2° | 1.2 años |
| 8 | Marte–Júpiter | 6.3071 | 6:1 | 5 | 0.289 | −20.8° | 11.2 años |
| 9 | Tierra–Marte | 1.8808 | 15:8 | 7 | 0.370 | −19.0° | 14.9 años |
| 10 | Saturno–Neptuno | 5.5960 | 11:2 | 9 | 0.376 | −15.0° | 323 años |
| 11 | Saturno–Urano | 2.8531 | 17:6 | 11 | 0.703 | −23.0° | 499 años |
| 12 | Júpiter–Neptuno | 13.892 | 13:1 | 12 | 0.830 | −24.9° | 153 años |
| 13 | Venus–Marte | 3.0573 | 4:1 | 3 | 1.375 | +165° | 2.7 años |
| 14 | Marte–Saturno | 15.657 | 13:1 | 12 | 2.175 | −65.3° | 24.1 años |
| 15 | Venus–Júpiter | 19.283 | 13:1 | 12 | 4.124 | −124° | 7.8 años |
| — | 13 pares restantes | | | | sin cierre de 3–12 pétalos | | |

Venus–Tierra es, sin discusión, **el par que mejor cierra del Sistema Solar**. La figura gira solo 2.4° cada 8 años; tarda unos 120 años en girar medio pétalo. Y no depende de cómo se mida: es el número 1 de 28 en 33 de las 36 combinaciones de métrica y presupuesto de pétalos de la curva de especificación (las tres excepciones usan la deriva por vuelta con hasta 20 pétalos, donde un ciclo largo de Mercurio–Venus lo supera por poco: 0.29° contra 0.30° por vuelta).

Hay dos observaciones que conviene retener:

- **La costura de Júpiter–Saturno.** El famoso "gran trígono" de Kepler (5:2, tres pétalos) es el segundo mejor cierre, pero gira 8.5° por ciclo: en las imágenes de varios ciclos se ve una costura, no un triángulo limpio.
- **Venus–Marte gira 165° por ciclo.** Su "mejor" aproximación de 3 pétalos es casi la peor posible: un ejemplo de cómo un cociente cercano a un entero (r ≈ 3.06) no garantiza una figura cerrada si 1/(r − 1) no lo está.

### 4.2 Fracciones continuas

La fracción continua de r dice cuáles son las mejores aproximaciones racionales posibles y qué tan buenas son. Un término grande después de un convergente significa que ese convergente es excepcionalmente bueno.

| Par | Fracción continua de r | Convergentes |
|---|---|---|
| Venus–Tierra | [1; 1, 1, 1, 2, **29**] | 2/1 · 3/2 · 5/3 · **13/8** |
| Júpiter–Saturno | [2; 2, **13**, 1, 2, 1] | **5/2** · 67/27 · 72/29 |
| Júpiter–Urano | [7; **12**, 8, 1, 4, 25] | 85/12 · 687/97 |
| Tierra–Marte | [1; 1, 7, 2, 1, 1] | 2/1 · 15/8 · 32/17 |

En Venus–Tierra, el 29 que sigue a 13/8 es lo que hace que la rosa cierre tan bien. Los primeros términos (1, 1, 1) son los de φ, y por eso los convergentes 2/1, 3/2, 5/3 y 13/8 son cocientes de Fibonacci. Pero el término 2 rompe el patrón áureo justo antes del 29: la rosa cierra **porque** el cociente se aparta de φ.

## 5. ¿Es excepcional? Modelos nulos

### 5.1 Los tres nulos

| Nulo | Qué representa | Cómo se genera |
|---|---|---|
| **A (σ = 5 % y 10 %)** | "Un Sistema Solar casi igual" | Cada periodo real multiplicado por exp(N(0, σ)). Conserva la arquitectura y pregunta si el cierre es frágil. |
| **B** | "Un sistema de 8 planetas cualquiera" | Primer periodo entre 60 y 120 días; cocientes entre vecinos log-uniformes en [1.5, 6.5], el rango que abarca el Sistema Solar. |
| **C (Kepler)** | "Pares reales de otros sistemas" | Muestreo con reemplazo de los 993 pares de sistemas confirmados de Kepler. Como sus periodos son mucho más cortos, aquí solo se usan métricas sin escala. |

### 5.2 Las tres pruebas

El punto central es que **no elegimos Venus–Tierra a ciegas**: lo elegimos porque ya sabíamos que era bonito. Una prueba honesta tiene que preguntar qué tan probable es encontrar *alguna* rosa así de buena entre todas las que podríamos haber mirado.

| Prueba | Pregunta | p (A 5 %) | p (A 10 %) | p (B) | p (Kepler) |
|---|---|---|---|---|---|
| **Par único** | Si hubiéramos fijado Venus–Tierra de antemano, ¿qué tan raro es su c? | 0.069 | 0.066 | 0.076 | 0.054 |
| **Mejor de 7** | ¿Qué tan raro es que el mejor de los 7 pares *con la Tierra* sea así de bueno? | 0.271 | 0.253 | 0.241 | 0.324 |
| **Mejor de 28** | ¿Qué tan raro es que el mejor de *los 28 pares* sea así de bueno? | **0.620** | **0.625** | **0.601** | **0.791** |

Leídas juntas:

- Incluso **sin ninguna corrección**, Venus–Tierra está en el 7 % de cola: notable, pero no por debajo del umbral convencional del 5 %.
- Con la corrección mínima honesta (mirar los 28 pares), **un sistema al azar produce una rosa igual o mejor en 6 de cada 10 casos**. Con pares reales de Kepler, en 8 de cada 10.
- En Kepler, 54 de 993 pares (5.4 %) cierran igual o mejor que Venus–Tierra.

![Mejor de 28](galeria/mejor-de-28.png)

### 5.3 ¿Hay "demasiados" cierres buenos?

Otra forma de buscar orden es contar cuántos pares cierran muy bien (c < 0.1). El Sistema Solar tiene **3** (Venus–Tierra, Júpiter–Saturno y Júpiter–Urano).

| Nulo | Media de pares con c < 0.1 | P(≥ 3) |
|---|---|---|
| A σ = 5 % | 2.79 | 0.55 |
| A σ = 10 % | 2.83 | 0.56 |
| B | 2.67 | 0.51 |
| Kepler (28 pares) | 5.07 | 0.90 |

El Sistema Solar tiene exactamente los cierres que cabe esperar. Los sistemas de Kepler, más compactos y con cocientes cercanos a 1.5–2, tienen *más*.

### 5.4 Percentil de cada par

Bajo el nulo A (σ = 5 %), el percentil de cada par dentro de su propia distribución perturbada es: Venus–Tierra 7.0 %, Júpiter–Urano 18.4 %, Júpiter–Saturno 19.7 %, Tierra–Júpiter 27.2 %. El resto se reparte entre el 39 % y el 94 % (Saturno–Neptuno está en el 94 %, es decir, cierra *peor* que casi todas sus variantes). Es la distribución que se espera si no hay un principio que empuje los cocientes hacia fracciones simples.

![Ranking por par](galeria/ranking-por-par.png)

## 6. Curva de especificación

Una sola especificación puede ser una elección afortunada. La **curva de especificación** (Simonsohn, Simmons y Nelson, 2020) repite el análisis bajo todas las combinaciones razonables:

- 3 métricas: c (fracción de pétalo), deriva absoluta |δ|, deriva por vuelta del exterior 360·|d|/q;
- 3 mínimos de pétalos: k ≥ 1, 2, 3;
- 4 máximos de pétalos: k ≤ 6, 8, 12, 20;
- 4 nulos × 3 pruebas.

Son **432 especificaciones**.

| Prueba | p mínima | p mediana | p máxima |
|---|---|---|---|
| Par único | 0.007 | 0.072 | 0.367 |
| Mejor de 7 | 0.029 | 0.261 | 0.754 |
| Mejor de 28 | **0.091** | **0.673** | 0.996 |

En la prueba de par único, 38 de las 144 especificaciones dan p < 0.05, repartidas entre las tres métricas y los cuatro nulos. Es lo que encontraría quien buscara, entre muchas formas de medir, la que hace lucir a Venus, y además olvidara que eligió el par después de verlo. **En ninguna de las 144 especificaciones de la prueba "mejor de 28" la p baja del 9 %.**

![Curva de especificación](galeria/curva-de-especificacion.png)

## 7. Fibonacci, φ y π

Alex preguntó si algún cociente se acerca a Fibonacci, φ o π. Se comparan los 28 cocientes r con tres familias de "números especiales" (81 en total), midiendo el error relativo en escala logarítmica:

| Familia | Valores | Coincidencias < 0.5 % | Coincidencias < 1 % | p (A / B / Kepler) a 1 % |
|---|---|---|---|---|
| φⁿ, n = 1…14 | 14 | 1: Venus–Tierra ≈ φ (0.46 %) | 2: + Mercurio–Saturno ≈ φ¹⁰ (0.59 %) | 0.41 / 0.27 / 0.32 |
| kπ/2 (k = 1…20), π², π³ | 22 | 2: Marte–Saturno ≈ 5π (0.33 %), Marte–Júpiter ≈ 2π (0.38 %) | 3: + Mercurio–Marte ≈ 5π/2 (0.57 %) | 0.25 / 0.36 / 0.20 |
| Fibonacci F_a/F_b, F ≤ 89 | 45 | 2: Venus–Tierra ≈ 13/8 (0.03 %), Marte–Urano ≈ 89/2 (0.38 %) | 4: + Júpiter–Saturno ≈ 5/2 (0.71 %), Tierra–Saturno ≈ 89/3 (0.74 %) | 0.60 / 0.37 / 0.75 |

La columna de p dice con qué frecuencia un sistema nulo tiene **al menos tantas** coincidencias como el Sistema Solar. Todas están entre 0.20 y 0.75: **el Sistema Solar tiene las coincidencias que tendría cualquier sistema** cuando se buscan 81 números en 28 cocientes que van de 1.6 a 684.

Tres matices:

1. **Venus–Tierra ≈ 13/8 y la rosa de cinco pétalos son el mismo hecho**, no dos coincidencias. 13 y 8 son números de Fibonacci porque los primeros términos de la fracción continua son unos.
2. **Venus–Tierra ≈ φ (0.46 %)** es real, pero su significado es el contrario del que suele dársele. φ es, por el teorema de Hurwitz (1891), el número *peor aproximable* por fracciones: su fracción continua es [1; 1, 1, 1, …] y nunca aparece un término grande. Si el cociente fuera exactamente φ, el mejor cierre de 3 a 12 pétalos sería de 3 pétalos con c = 0.44 y la figura giraría 52° cada 7.9 años: **nunca se vería cerrada**. La rosa de Venus es bella *porque no es áurea*.
3. **π no tiene un papel físico aquí.** Los periodos se miden en unidades arbitrarias y los cocientes son números puros. π aparece en las fórmulas orbitales como factor de normalización de ángulos, no como proporción entre periodos. Las coincidencias con kπ/2 son numerología con 22 objetivos.

![Números especiales](galeria/numeros-especiales.png)

## 8. Lo que sí es real: resonancias en Kepler

Para no concluir que "todo es azar", conviene ver qué aspecto tiene un efecto físico real. En los sistemas de Kepler, las resonancias de movimiento medio dejan una firma conocida: un **exceso de pares justo afuera** de 3:2 y 2:1 y un déficit justo adentro (Lissauer et al., 2011; Fabrycky et al., 2014).

Entre los 663 pares vecinos del archivo:

| Razón | Justo adentro (−2 % a 0) | Justo afuera (0 a +2 %) |
|---|---|---|
| 4:3 | 1 | 10 |
| **3:2** | 10 | **29** |
| 5:3 | 8 | 17 |
| **2:1** | 2 | **17** |
| 13:8 | 13 | 11 |

La asimetría en 3:2 y 2:1 es la huella de la dinámica (migración en el disco, disipación de marea). **En 13:8 no hay ninguna asimetría.** Si la razón de Venus fuera un atractor dinámico, cabría esperar que se notara en cientos de sistemas.

![Resonancias en Kepler](galeria/kepler-resonancias.png)

## 9. Conclusión

1. **La rosa Venus–Tierra es la figura que mejor cierra del Sistema Solar** bajo cualquier métrica razonable (33 de 36). Eso no es sesgo: es un hecho.
2. **Su excepcionalidad, en cambio, sí es sesgo de selección.** Una vez que se reconoce que la escogimos después de mirar los 28 pares, un sistema planetario cualquiera produce una rosa igual o mejor en el 60–79 % de los casos.
3. **Fibonacci, φ y π aparecen con la frecuencia que dicta el azar.** La conexión entre Venus y φ existe en los primeros dígitos, pero el cierre depende precisamente de dónde se rompe esa conexión.
4. **La dinámica sí deja huellas** (3:2 y 2:1 en Kepler), y 13:8 no está entre ellas.

## 10. Limitaciones

- **Elementos medios.** La Tabla 1 de JPL vale entre 1800 y 2050. Las fichas de muchos siglos (p. ej. 40 ciclos de Venus, 320 años) extrapolan con las tasas lineales; la deriva secular real de los periodos es pequeña, pero no se modelan perturbaciones planetarias.
- **Proyección plana.** Se dibuja en el plano de la eclíptica e ignora las inclinaciones. Para la métrica de cierre no importa: solo depende de los periodos.
- **c es cinemático, no dinámico.** Mide conmensurabilidad de periodos, no si existe una resonancia física. Bazsó et al. (2010) estudian la cuasi-resonancia 13:8 de Venus y la Tierra y su efecto en la estabilidad del Sistema Solar interior.
- **Los nulos son supuestos.** El nulo B no impone estabilidad dinámica (separaciones de Hill); el rango [1.5, 6.5] es una elección. Kepler está sesgado hacia sistemas compactos y periodos cortos (geometría de tránsito). La consistencia entre A, B y C, tan distintos entre sí, es lo que da robustez.
- **La corrección es conservadora a favor de Venus.** "Mejor de 28" solo corrige por los pares de planetas. Quien busca geometría en el cielo también puede mirar lunas, asteroides, otras figuras y otras métricas (el "jardín de senderos que se bifurcan" de Gelman y Loken). La p honesta es probablemente aún mayor.
- **Belleza ≠ cierre.** El índice no mide estética. Una figura de 7 pétalos que gira lentamente puede ser más hermosa que una de 3 que cierra perfecto. Esta parte no es cuantificable aquí, y eso también es un resultado.

## 11. Reproducibilidad

```bash
pip install -r requirements.txt
python -m rosas analizar                       # nulos, curva, figuras y resultados.json
python -m rosas analizar --simulaciones 20000 --simulaciones-curva 4000   # versión rápida (segundos)
python -m rosas ratios                         # CSV con los 28 cocientes
python scripts/galeria.py                      # regenera docs/galeria
python -m pytest -q                            # 31 pruebas
```

Cualquier especificación se cambia en el YAML (`analisis.petalos`, `analisis.metrica`, `analisis.sigma`, `analisis.razon_vecinos`, `analisis.semilla`).

## Fuentes

- Standish, E. M. *Keplerian Elements for Approximate Positions of the Major Planets*. JPL Solar System Dynamics. <https://ssd.jpl.nasa.gov/planets/approx_pos.html>
- NASA Exoplanet Archive. *Kepler Objects of Interest, cumulative table*. <https://exoplanetarchive.ipac.caltech.edu/>
- Fabrycky, D. C. et al. (2014). Architecture of Kepler's multi-transiting systems. II. New investigations with twice as many candidates. *The Astrophysical Journal*, 790, 146. <https://ui.adsabs.harvard.edu/abs/2014ApJ...790..146F/abstract>
- Lissauer, J. J. et al. (2011). Architecture and dynamics of Kepler's candidate multiple transiting planet systems. *The Astrophysical Journal Supplement Series*, 197, 8.
- Bazsó, Á., Eybl, V., Dvorak, R., Pilat-Lohinger, E. y Lhotka, C. (2010). An overview of the 13:8 mean motion resonance between Venus and Earth. *Celestial Mechanics and Dynamical Astronomy*, 107, 63–76. <https://arxiv.org/abs/0911.2357>
- Molchanov, A. M. (1968). The resonant structure of the Solar System. *Icarus*, 8, 203–215. Y sus críticas: Backus, G. E. (1969), *Icarus*, 11, 88–92; Hénon, M. (1969), *Icarus*, 11, 93–94. Un precedente directo de este debate: encontrar fracciones simples entre periodos es fácil si se permiten suficientes enteros.
- Hurwitz, A. (1891). Ueber die angenäherte Darstellung der Irrationalzahlen durch rationale Brüche. *Mathematische Annalen*, 39, 279–284.
- Simonsohn, U., Simmons, J. P. y Nelson, L. D. (2020). Specification curve analysis. *Nature Human Behaviour*, 4, 1208–1214.
- Gelman, A. y Loken, E. (2013). *The garden of forking paths*. Manuscrito, Columbia University.
- Guy, R. K. (1988). The strong law of small numbers. *The American Mathematical Monthly*, 95(8), 697–712.
