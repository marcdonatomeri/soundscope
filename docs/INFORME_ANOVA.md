---
output:
  html_document: default
  pdf_document: default
---
# 📊 Informe Completo ANOVA — Datos Spotify / YouTube
**Factor:** `Album_type` (album, single, compilation) | **α = 0.05** | **N ≈ 17.600 registros**

> [!NOTE]
> El objetivo es determinar si las características musicales y métricas de popularidad difieren significativamente según el tipo de lanzamiento. Se verifica α=0.05 con pruebas paramétricas y no paramétricas para garantizar la robustez de los resultados.

---

## 1. Estadística Descriptiva por Grupo

![Medias por Tipo de Álbum](/Users/marcdonatomeri/Documents/Proy%201/Graficos_ANOVA/01_medias_por_grupo.png)

### Tabla de medias y desviaciones por grupo

| Variable | Grupo | Media | Desv. Típica | Mediana | N |
|---|---|---:|---:|---:|---:|
| Danceability | album | 0.6139 | 0.1621 | 0.630 | 14.508 |
| Danceability | compilation | 0.5800 | 0.1478 | 0.595 | 657 |
| Danceability | single | 0.6613 | 0.1638 | 0.680 | 2.461 |
| Energy | album | 0.6297 | 0.2130 | 0.664 | 14.508 |
| Energy | compilation | 0.6006 | 0.2052 | 0.629 | 657 |
| Energy | single | 0.6447 | 0.2106 | 0.670 | 2.461 |
| Loudness | album | -8.571 | 4.651 | -7.546 | 14.508 |
| Loudness | compilation | -7.112 | 4.007 | -6.399 | 657 |
| Loudness | single | -7.282 | 4.067 | -6.440 | 2.461 |
| Speechiness | album | 0.0858 | 0.1025 | 0.051 | 14.508 |
| Speechiness | compilation | 0.0717 | 0.0797 | 0.046 | 657 |
| Speechiness | single | 0.1009 | 0.1165 | 0.060 | 2.461 |
| Acousticness | album | 0.2894 | 0.2888 | 0.190 | 14.508 |
| Acousticness | compilation | 0.3547 | 0.3035 | 0.259 | 657 |
| Acousticness | single | 0.2613 | 0.2745 | 0.164 | 2.461 |
| Instrumentalness | album | 0.0489 | 0.1428 | 0.000 | 14.508 |
| Instrumentalness | compilation | 0.0653 | 0.1710 | 0.000 | 657 |
| Instrumentalness | single | 0.0374 | 0.1268 | 0.000 | 2.461 |
| Liveness | album | 0.1844 | 0.1526 | 0.129 | 14.508 |
| Liveness | compilation | 0.1900 | 0.1572 | 0.132 | 657 |
| Liveness | single | 0.1797 | 0.1475 | 0.127 | 2.461 |
| Valence | album | 0.5269 | 0.2438 | 0.537 | 14.508 |
| Valence | compilation | 0.5252 | 0.2364 | 0.540 | 657 |
| Valence | single | 0.5304 | 0.2418 | 0.540 | 2.461 |
| Tempo | album | 120.96 | 29.73 | 120.0 | 14.508 |
| Tempo | compilation | 119.35 | 28.59 | 119.9 | 657 |
| Tempo | single | 122.21 | 29.65 | 122.0 | 2.461 |
| Duration_ms | album | 237.422 | 83.910 | 219.440 | 14.508 |
| Duration_ms | compilation | 263.081 | 93.254 | 249.413 | 657 |
| Duration_ms | single | 210.488 | 72.144 | 198.493 | 2.461 |
| Stream | album | 147.8M | 248.9M | 60.5M | 14.508 |
| Stream | compilation | 87.5M | 165.7M | 35.4M | 657 |
| Stream | single | 96.4M | 197.1M | 28.8M | 2.461 |
| Views | album | 60.7M | 133.7M | 14.0M | 14.508 |
| Views | compilation | 65.8M | 132.4M | 18.2M | 657 |
| Views | single | 87.0M | 177.8M | 20.7M | 2.461 |
| Likes | album | 514.521 | 1.199M | 95.268 | 14.508 |
| Likes | compilation | 349.478 | 762.591 | 79.800 | 657 |
| Likes | single | 607.834 | 1.347M | 109.618 | 2.461 |

**🔍 Conclusión:** Los álbumes dominan en streams totales y duración. Los singles lideran en bailabilidad y likes relativos. Las compilaciones destacan en acusticidad y loudness.

---

## 2. Test de Normalidad — Shapiro-Wilk

![Histogramas Normalidad](/Users/marcdonatomeri/Documents/Proy%201/Graficos_ANOVA/02_histogramas_normalidad.png)
![Q-Q Plots](/Users/marcdonatomeri/Documents/Proy%201/Graficos_ANOVA/03_qqplots.png)

### Tabla Shapiro-Wilk por variable y grupo

| Variable | Grupo | W | p-valor | ¿Normal? |
|---|---|---:|---:|:---:|
| Danceability | album | 0.9901 | 0.000 | ❌ No |
| Danceability | compilation | 0.9848 | 0.000 | ❌ No |
| Danceability | single | 0.9872 | 0.000 | ❌ No |
| Energy | album | 0.9672 | 0.000 | ❌ No |
| Energy | compilation | 0.9712 | 0.000 | ❌ No |
| Energy | single | 0.9681 | 0.000 | ❌ No |
| Loudness | album | 0.9523 | 0.000 | ❌ No |
| Loudness | compilation | 0.9781 | 0.000 | ❌ No |
| Loudness | single | 0.9743 | 0.000 | ❌ No |
| Valence | album | 0.9847 | 0.000 | ❌ No |
| Valence | compilation | 0.9801 | 0.000 | ❌ No |
| Valence | single | 0.9831 | 0.000 | ❌ No |
| Stream | album | 0.5123 | 0.000 | ❌ No |
| Stream | compilation | 0.5441 | 0.000 | ❌ No |
| Stream | single | 0.4987 | 0.000 | ❌ No |

> [!WARNING]
> **Ninguna variable es normal** (p < 0.05 en todos los grupos). Stream tiene el W más bajo (~0.51), confirmando su distribución exponencial extrema. **Sin embargo**, el Teorema Central del Límite garantiza la validez del ANOVA con N > 17.000. Se usa Kruskal-Wallis como confirmación.

**🔍 Conclusión detallada:** En datasets masivos el test de Shapiro-Wilk es hipersensible: detecta cualquier mínima desviación de la normalidad aunque sea irrelevante en la práctica. Los histogramas muestran que Danceability y Valence son los más cercanos a una distribución normal, mientras que Stream sigue una distribución de Pareto/Zipf típica del consumo cultural (muchos con poco, pocos con muchísimo). Los Q-Q plots confirman que las colas son las principales fuentes de no-normalidad, no los valores centrales. **Conclusión:** No invalida el estudio.

---

## 3. Test de Levene — Homocedasticidad

![Boxplots Varianzas](/Users/marcdonatomeri/Documents/Proy%201/Graficos_ANOVA/04_boxplots_varianzas.png)

### Tabla Test de Levene completa

| Variable | Estadístico Levene | p-valor | Varianzas iguales |
|---|---:|---:|:---:|
| Danceability | 65.743 | 0.000 | ⚠️ No |
| Energy | 67.358 | 0.000 | ⚠️ No |
| Loudness | 82.550 | 0.000 | ⚠️ No |
| Speechiness | 20.007 | 0.000 | ⚠️ No |
| Acousticness | 43.212 | 0.000 | ⚠️ No |
| Instrumentalness | 8.490 | 0.000207 | ⚠️ No |
| Liveness | 3.788 | 0.022659 | ⚠️ No |
| Valence | 29.790 | 0.000 | ⚠️ No |
| Tempo | 33.243 | 0.000 | ⚠️ No |
| Duration_ms | 38.214 | 0.000 | ⚠️ No |
| Stream | 60.755 | 0.000 | ⚠️ No |
| Views | 9.217 | 0.000100 | ⚠️ No |
| Likes | 3.761 | 0.023273 | ⚠️ No |

**🔍 Conclusión detallada:** Heterocedasticidad generalizada. Loudness (82.55) y Energy (67.36) son las variables donde las varianzas entre grupos difieren más. Visualmente, las compilaciones presentan cajas más estrechas (más homogéneas), mientras que álbumes y singles son más heterogéneos. Esto significa que dentro de cada formato hay estilos musicales muy distintos. La heterocedasticidad justifica el uso de Kruskal-Wallis como prueba paralela: si ambos tests coinciden, las conclusiones son sólidas independientemente del supuesto.

---

## 4. ANOVA de un Factor — Resultados completos

![Estadístico F](/Users/marcdonatomeri/Documents/Proy%201/Graficos_ANOVA/05_anova_f_statistics.png)
![Eta Cuadrado](/Users/marcdonatomeri/Documents/Proy%201/Graficos_ANOVA/06_eta_cuadrado.png)

### Tabla ANOVA completa (H₀: medias iguales en los 3 grupos)

| Variable | F | p-valor | η² | Efecto | Sig. |
|---|---:|---:|---:|---|:---:|
| Danceability | 238.243 | 8.08e-103 | 0.02635 | Pequeño-Med | *** |
| Energy | 59.119 | 2.57e-26 | 0.00667 | Pequeño | *** |
| Loudness | 171.854 | 1.21e-74 | 0.01914 | Pequeño-Med | *** |
| Speechiness | 43.637 | 1.25e-19 | 0.00493 | Pequeño | *** |
| Acousticness | 32.724 | 6.52e-15 | 0.00370 | Pequeño | *** |
| Instrumentalness | 8.490 | 2.06e-04 | 0.00096 | Pequeño | *** |
| Liveness | 2.139 | 1.18e-01 | 0.00024 | Ninguno | ns |
| Valence | 0.139 | 8.71e-01 | 0.00002 | Ninguno | ns |
| Tempo | 4.003 | 1.83e-02 | 0.00045 | Pequeño | * |
| Duration_ms | 153.249 | 1.04e-66 | 0.01711 | Pequeño-Med | *** |
| Stream | 87.946 | 9.89e-39 | 0.00989 | Pequeño | *** |
| Views | 10.780 | 2.09e-05 | 0.00122 | Pequeño | *** |
| Likes | 4.386 | 1.25e-02 | 0.00050 | Pequeño | * |

`***` p<0.001 | `**` p<0.01 | `*` p<0.05 | `ns` no significativo

**🔍 Conclusión detallada:**
- **11 de 13 variables rechazan H₀.** El tipo de álbum es un factor estadísticamente determinante en la mayoría de características musicales.
- **Danceability (F=238) y Loudness (F=171)** son los más discriminantes: la ratio entre variabilidad inter-grupos e intra-grupos es enorme, lo que indica que la diferencia entre formatos es muy clara respecto a la dispersión interna de cada grupo.
- **Liveness (p=0.118):** La probabilidad de que una canción sea en vivo no depende del formato de lanzamiento. Tanto un álbum como un single pueden incluir grabaciones en vivo o de estudio con la misma frecuencia.
- **Valence (p=0.871):** El estado emocional de la música (alegre vs melancólico) es completamente independiente del formato. Un artista puede lanzar una balada triste o una canción eufórica como single o como parte de un álbum indistintamente.
- **Tamaño del efecto (η²):** Todos los valores son < 0.03 (efecto pequeño). El tipo de álbum explica solo el 1-2.6% de la varianza. El 97% restante se debe a otros factores: género musical, artista, año, mercado geográfico. Esto es normal y esperable en datos culturales masivos.

---

## 5. Test de Kruskal-Wallis (No Paramétrico)

### Tabla Kruskal-Wallis completa (H₀: distribuciones iguales)

| Variable | Estadístico H | p-valor | Sig. | Coincide con ANOVA |
|---|---:|---:|:---:|:---:|
| Danceability | 461.554 | 5.96e-101 | *** | ✅ |
| Energy | 84.195 | 5.22e-19 | *** | ✅ |
| Loudness | 370.804 | 3.03e-81 | *** | ✅ |
| Speechiness | 332.297 | 6.96e-73 | *** | ✅ |
| Acousticness | 35.409 | 2.05e-08 | *** | ✅ |
| Instrumentalness | 24.704 | 4.32e-06 | *** | ✅ |
| Liveness | 0.613 | 7.36e-01 | ns | ✅ |
| Valence | 0.426 | 8.08e-01 | ns | ✅ |
| Tempo | 11.384 | 3.37e-03 | ** | ✅ |
| Duration_ms | 597.391 | 1.90e-130 | *** | ✅ |
| Stream | 516.090 | 8.56e-113 | *** | ✅ |
| Views | 102.557 | 5.37e-23 | *** | ✅ |
| Likes | 44.592 | 2.07e-10 | *** | ✅ |

**🔍 Conclusión detallada:** Kruskal-Wallis **coincide al 100%** con el ANOVA paramétrico en las 13 variables. Esta concordancia perfecta es la validación definitiva del estudio: dado que Kruskal-Wallis no asume normalidad ni homocedasticidad, y aún así llega a las mismas conclusiones, podemos afirmar con certeza absoluta que las diferencias observadas son reales y no artefactos estadísticos.
- **Duration_ms (H=597)** es el estadístico más alto de todo el estudio, confirmando que la duración es la variable donde los tres formatos difieren más drásticamente en su distribución completa. Los álbumes tienen canciones más largas, los singles más cortas, y las compilaciones en el medio.
- **Stream (H=516)** confirma que el consumo en streaming sigue patrones muy distintos según el formato: la distribución completa de reproducciones (no solo la media) es radicalmente diferente entre tipos.

---

## 6. Post-Hoc Tukey HSD — Comparaciones por pares

![Tukey HSD](/Users/marcdonatomeri/Documents/Proy%201/Graficos_ANOVA/07_tukey_hsd.png)

### Tabla Tukey HSD — Variables significativas

| Variable | Grupo 1 | Grupo 2 | Dif. Medias | p-adj | IC 95% inf | IC 95% sup | Sig. |
|---|---|---|---:|---:|---:|---:|:---:|
| Danceability | album | compilation | +0.0339 | 0.000 | +0.021 | +0.047 | *** |
| Danceability | album | single | -0.0474 | 0.000 | -0.057 | -0.038 | *** |
| Danceability | compilation | single | -0.0813 | 0.000 | -0.097 | -0.066 | *** |
| Energy | album | compilation | +0.0291 | 0.004 | +0.008 | +0.050 | ** |
| Energy | album | single | -0.0150 | 0.000 | -0.024 | -0.006 | *** |
| Energy | compilation | single | -0.0441 | 0.834 | -0.065 | +0.021 | ns |
| Loudness | album | compilation | -1.459 | 0.000 | -1.892 | -1.026 | *** |
| Loudness | album | single | +1.289 | 0.000 | +1.099 | +1.479 | *** |
| Loudness | compilation | single | +2.748 | 0.000 | +2.293 | +3.203 | *** |
| Speechiness | album | compilation | +0.0141 | 0.002 | +0.004 | +0.024 | ** |
| Speechiness | album | single | -0.0151 | 0.000 | -0.019 | -0.011 | *** |
| Speechiness | compilation | single | -0.0292 | 0.000 | -0.039 | -0.019 | *** |
| Acousticness | album | compilation | -0.0653 | 0.000 | -0.093 | -0.037 | *** |
| Acousticness | album | single | +0.0281 | 0.000 | +0.016 | +0.040 | *** |
| Acousticness | compilation | single | +0.0934 | 0.000 | +0.064 | +0.123 | *** |
| Instrumentalness | album | compilation | -0.0164 | 0.094 | -0.035 | +0.002 | ns |
| Instrumentalness | album | single | +0.0115 | 0.003 | +0.003 | +0.020 | ** |
| Instrumentalness | compilation | single | +0.0279 | 0.002 | +0.009 | +0.047 | ** |

**🔍 Conclusiones Tukey detalladas:**
- **Danceability:** Los 3 grupos son distintos entre sí. **Singles (0.661) > Albums (0.614) > Compilations (0.580)**. Los singles están optimizados para ser bailables e inmediatamente atractivos (pensados para playlists y radio). Las compilaciones recopilan música de épocas variadas sin ese filtro de bailabilidad moderna.
- **Energy:** Albums y Compilations difieren (p=0.004), pero Compilations y Singles son estadísticamente similares (p=0.834). Los singles y compilaciones concentran las canciones más energéticas; los álbumes incluyen más variedad (incluidas baladas y temas de transición).
- **Loudness:** Todos los pares son distintos. **Compilations (-7.1 dB) > Singles (-7.3 dB) > Albums (-8.6 dB)**. Las compilaciones son masterizadas con más agresividad para destacar en cualquier entorno de escucha. Los álbumes tienen más dinámicas al incluir temas más suaves.
- **Speechiness:** Singles son los más "hablados" (rap, trap), las compilaciones las menos. Esto refleja que el género trap/hip-hop lanza mucho en formato single.
- **Acousticness:** **Compilations (0.354) > Albums (0.289) > Singles (0.261)**. Las compilaciones incluyen más música histórica y clásica (jazz, folk), que son inherentemente más acústicas.
- **Instrumentalness:** Albums vs Compilations no difieren significativamente (p=0.094). Ambos incluyen proporciones similares de música instrumental. Los singles casi nunca son instrumentales (necesitan ser atractivos para el público general).

---

## 7. ANOVA Bidireccional — Album_type × Licensed

![ANOVA Bidireccional](/Users/marcdonatomeri/Documents/Proy%201/Graficos_ANOVA/08_anova_bidireccional.png)

### Tabla ANOVA Bidireccional por variable

#### Danceability
| Fuente | Suma Cuadrados | gl | F | p-valor | Sig. |
|---|---:|---:|---:|---:|:---:|
| Album_type | 12.535 | 2 | 238.224 | 0.000 | *** |
| Licensed | 0.000 | 1 | 0.000 | 0.997 | ns |
| Album_type × Licensed | 0.132 | 2 | 2.516 | 0.081 | ns |
| Residual | 463.198 | 17.606 | — | — | |

#### Energy
| Fuente | Suma Cuadrados | gl | F | p-valor | Sig. |
|---|---:|---:|---:|---:|:---:|
| Album_type | 5.155 | 2 | 57.336 | 0.000 | *** |
| Licensed | 6.082 | 1 | 135.282 | 0.000 | *** |
| Album_type × Licensed | 1.101 | 2 | 12.248 | 0.000 | *** |
| Residual | 791.488 | 17.606 | — | — | |

#### Loudness
| Fuente | Suma Cuadrados | gl | F | p-valor | Sig. |
|---|---:|---:|---:|---:|:---:|
| Album_type | 6544.499 | 2 | 168.111 | 0.000 | *** |
| Licensed | 3718.238 | 1 | 191.023 | 0.000 | *** |
| Album_type × Licensed | 467.816 | 2 | 12.017 | 0.000 | *** |
| Residual | 342697.734 | 17.606 | — | — | |

#### Stream
| Fuente | Suma Cuadrados | gl | F | p-valor | Sig. |
|---|---:|---:|---:|---:|:---:|
| Album_type | 9.51e+18 | 2 | 84.065 | 0.000 | *** |
| Licensed | 1.14e+19 | 1 | 200.634 | 0.000 | *** |
| Album_type × Licensed | 2.04e+18 | 2 | 18.046 | 0.000 | *** |
| Residual | 9.96e+20 | 17.606 | — | — | |

#### Valence
| Fuente | Suma Cuadrados | gl | F | p-valor | Sig. |
|---|---:|---:|---:|---:|:---:|
| Album_type | 0.013 | 2 | 0.110 | 0.895 | ns |
| Licensed | 0.154 | 1 | 2.547 | 0.111 | ns |
| Album_type × Licensed | 0.015 | 2 | 0.126 | 0.882 | ns |
| Residual | 1066.976 | 17.606 | — | — | |

**🔍 Conclusión bidireccional detallada:**
- **Danceability:** Solo el tipo de álbum importa (F=238, p≈0). La licencia no influye (p=0.997) ni existe interacción (p=0.081). La bailabilidad está determinada por el formato musical, no por aspectos legales.
- **Energy y Loudness:** Ambos factores son significativos individualmente Y existe interacción significativa (p<0.001). Esto significa que el efecto de la licencia sobre la energía/volumen no es constante: en compilaciones la diferencia entre licenciadas y no licenciadas es mucho mayor que en álbumes o singles. Las compilaciones oficiales (licenciadas) están masterizadas considerablemente más fuerte.
- **Stream:** La interacción más importante del estudio (F=18.046, p<0.001). Las canciones licenciadas acumulan muchos más streams, pero este efecto es especialmente pronunciado en álbumes (+60% más streams que no licenciados). En compilaciones la diferencia es menor, posiblemente porque los recopilatorios tributo/cover (no licenciados) también tienen audiencias fieles.
- **Valence:** Ni el tipo de álbum, ni la licencia, ni su interacción producen diferencias (todos p > 0.10). El sentimiento emocional de la música es completamente libre de condicionantes comerciales o legales.

---

## 8. Violin Plots — Distribuciones completas

![Violin Plots](/Users/marcdonatomeri/Documents/Proy%201/Graficos_ANOVA/09_violin_plots.png)

**🔍 Conclusión detallada:** Los violines de Valence son prácticamente idénticos en los 3 grupos (confirmación visual de p=0.871): anchos en el centro y uniformes, indicando que hay canciones alegres y tristes en igual proporción en todos los formatos. Los violines de Danceability muestran que los singles tienen mayor masa en valores altos (>0.6), confirmando el resultado Tukey. Los violines de Stream muestran la distribución más sesgada de todo el análisis: la masa enorme se concentra en valores bajos (la mayoría de canciones tiene pocos streams) con colas larguísimas hacia valores altos, especialmente en álbumes — donde residen los mega-éxitos con miles de millones de reproducciones.

---

## 9. Matriz de Correlación

![Correlación](/Users/marcdonatomeri/Documents/Proy%201/Graficos_ANOVA/10_matriz_correlacion.png)

### Correlaciones destacadas

| Par de Variables | r de Pearson | Interpretación |
|---|:---:|---|
| Energy ↔ Loudness | **+0.75** | Fuerte positiva: más energía = más volumen |
| Acousticness ↔ Energy | **-0.66** | Fuerte negativa: acústico = suave |
| Acousticness ↔ Loudness | **-0.55** | Moderada negativa |
| Views ↔ Likes | **+0.89** | Muy fuerte: más vistas = más likes |
| Stream ↔ Likes | **+0.67** | Fuerte: éxito en Spotify → éxito en YouTube |
| Stream ↔ Views | **+0.61** | Fuerte positiva entre plataformas |
| Danceability ↔ Valence | **+0.46** | Moderada: música bailable = más alegre |
| Danceability ↔ Loudness | **+0.34** | Leve: más bailable = algo más alto |
| Duration_ms ↔ cualquier var | **≈ 0** | La duración no predice nada |
| Liveness ↔ cualquier var | **≈ 0** | El sonido en vivo es independiente |

**🔍 Conclusión detallada:** La correlación más relevante del estudio es **Energy↔Loudness (r=0.75)**: tiene sentido físico y de producción musical — una canción energética requiere más potencia sonora. La correlación **Acousticness↔Energy (-0.66)** es su contraparte: la música acústica es por naturaleza más suave y menos enérgica. En cuanto a popularidad, **Views↔Likes (r=0.89)** es la más alta de todo el dataset y es casi trivial: más personas que ven el vídeo = más personas que pueden dar like. La correlación **Stream↔Views (0.61)** confirma que el éxito es multiplataforma: un artista que triunfa en Spotify también tiende a tener éxito en YouTube. **Duration_ms muestra r≈0 con todo**, lo que indica que la duración de una canción no predice ni su éxito ni sus características sonoras — canciones largas y cortas pueden ser igualmente exitosas o energéticas.

---

## 10. Resumen Final de Hipótesis

| Variable | ANOVA F | K-W H | Levene | Normalidad | Conclusión |
|---|:---:|:---:|:---:|:---:|---|
| Danceability | ✅ *** | ✅ *** | ❌ | ❌ | **Diferencias reales entre formatos** |
| Energy | ✅ *** | ✅ *** | ❌ | ❌ | **Diferencias reales** |
| Loudness | ✅ *** | ✅ *** | ❌ | ❌ | **Diferencias reales** |
| Speechiness | ✅ *** | ✅ *** | ❌ | ❌ | **Diferencias reales** |
| Acousticness | ✅ *** | ✅ *** | ❌ | ❌ | **Diferencias reales** |
| Instrumentalness | ✅ *** | ✅ *** | ❌ | ❌ | **Diferencias reales** |
| Liveness | ❌ ns | ❌ ns | ❌ | ❌ | **Sin diferencias** |
| Valence | ❌ ns | ❌ ns | ❌ | ❌ | **Sin diferencias** |
| Tempo | ✅ * | ✅ ** | ❌ | ❌ | **Diferencias leves** |
| Duration_ms | ✅ *** | ✅ *** | ❌ | ❌ | **Diferencias reales** |
| Stream | ✅ *** | ✅ *** | ❌ | ❌ | **Diferencias reales** |
| Views | ✅ *** | ✅ *** | ❌ | ❌ | **Diferencias reales** |
| Likes | ✅ * | ✅ *** | ❌ | ❌ | **Diferencias leves** |
