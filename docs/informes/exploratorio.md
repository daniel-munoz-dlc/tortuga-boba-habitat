# Paso exploratorio: presencias frente a fondo (clorofila, costa y batimetría)

Generado por `src/clorofila/exploratorio.py`. **Sin modelos**: solo recuentos, cuantiles, correlaciones de Spearman descriptivas y figuras. No se dan p-valores: los animal-días de un mismo animal no son independientes y los puntos de fondo comparten fecha y entorno con su presencia, así que un p-valor ingenuo engañaría. Lo que depende de una decisión propia va marcado como **supuesto del autor, sin referencia**.

Entran **P5t_sp** (escenario **principal** desde el 2026-10-15: P5t sin los 23 días parados de Kika según la regla principal del punto 5), **P5** y **P5t** (sensibilidad; VLIZ sin POP-UP, solo animal-días en la zona, como en `docs/informes/clorofila.md`) y el conjunto de fondo principal **`p95_n10`** (P95 del desplazamiento diario, 10 puntos por animal-día). Las variables nuevas se calculan también para los demás conjuntos de fondo y se guardan, pero no se analizan aquí.

## 1. Variables nuevas

- **Batimetría**: EMODnet Digital Bathymetry (DTM 2024), DOI 10.12770/cf51df64-56f9-4a99-b1aa-36b8d7b743a1, servicio WCS de EMODnet (`https://ows.emodnet-bathymetry.eu/wcs`, cobertura `emodnet__mean`), descargada el 2026-10-15. Malla nativa 1/16' (~115 m) **remuestreada por el servidor** a 1/4' (~460 m, `scaleFactor=0.25`) con la interpolación por defecto del servidor (no comprobada). Caja lon -6.5 a 17.0, lat 34.5 a 44.0, en `DATOS_DIR/raw/batimetria/` (69 MB). Malla de 2.280 × 5.640 celdas; 0 sin dato.
- **Profundidad (m)**: −elevación de la celda que contiene la posición (positiva hacia abajo). Si la celda es tierra (cota ≥ 0) o no tiene dato, queda NaN.
- **Distancia a costa (km)**: ortodrómica entre la posición y el centro de la celda de costa más cercana. **Supuesto del autor, sin referencia**: costa = celdas de tierra (cota ≥ 0 o sin dato) con al menos un vecino de mar (4-conectividad) en la misma malla (39.757 celdas). Error de discretización ≤ ~0,3 km. No se usa la máscara de la clorofila porque corta el Atlántico en ~−5,4° y las presencias llegan a −5,44°: habría una costa falsa en el estrecho.
- Ambas se toman en la **posición** del animal-día o del punto de fondo, no en el píxel de clorofila (que puede ser un vecino a ≤ 2 km).
- Clorofila: variantes (a)–(d) de `docs/informes/clorofila.md`, sin cambios. En las figuras va en log10; las medianas y cuartiles de las tablas, en mg m⁻³ (el log no cambia el orden).
- No hay pasos aleatorios en este script; el fondo es el de `clorofila.py` (semilla `20261008`).

Posiciones en celdas de tierra según la malla (profundidad NaN):

| Escenario | Conjunto | Puntos | En tierra / sin dato | % | Dist. mín. (km) | Dist. máx. (km) |
|---|---:|---:|---:|---:|---:|---:|
| P5t_sp | presencias | 2.405 | 17 | 0,71 % | 0,05 | 178,4 |
| P5t_sp | fondo | 24.050 | 47 | 0,20 % | 0,04 | 192,2 |
| P5 | presencias | 2.316 | 16 | 0,69 % | 0,05 | 178,4 |
| P5 | fondo | 23.160 | 50 | 0,22 % | 0,02 | 190,7 |
| P5t | presencias | 2.428 | 26 | 1,07 % | 0,05 | 178,4 |
| P5t | fondo | 24.280 | 47 | 0,19 % | 0,04 | 192,2 |

![Mapa de presencias](figuras/exploratorio/mapa_presencias.png)

## 2. Presencias frente a fondo

### P5t_sp

Columnas de la izquierda: presencias; de la derecha: fondo `p95_n10`. n = puntos del grupo; NaN = proporción sin dato en esa variable. En las figuras de densidad, las colas se recortan al P0,5–P99,5 de cada columna y lo de fuera se acumula en los intervalos de los extremos (de ahí algunos picos en los bordes).

| Grupo | Variable | n pres. | Mediana | P25 | P75 | NaN | n fondo | Mediana | P25 | P75 | NaN |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| crías | chl (a) | 1.455 | 0,107 | 0,077 | 0,200 | 0,2 % | 14.550 | 0,109 | 0,077 | 0,200 | 0,2 % |
| crías | chl (b) | 1.455 | 0,095 | 0,070 | 0,181 | 49,0 % | 14.550 | 0,095 | 0,070 | 0,179 | 48,8 % |
| crías | chl (c) | 1.455 | 0,100 | 0,073 | 0,178 | 0,0 % | 14.550 | 0,103 | 0,074 | 0,182 | 0,0 % |
| crías | chl (d) | 1.455 | 0,107 | 0,077 | 0,199 | 0,1 % | 14.550 | 0,109 | 0,078 | 0,195 | 0,3 % |
| crías | distancia a costa (km) | 1.455 | 46,0 | 23,0 | 73,3 | 0,0 % | 14.550 | 47,7 | 24,9 | 74,3 | 0,0 % |
| crías | profundidad (m) | 1.455 | 1.317 | 523 | 2.551 | 0,3 % | 14.550 | 1.362 | 496 | 2.564 | 0,2 % |
| juveniles | chl (a) | 624 | 0,156 | 0,069 | 0,267 | 0,0 % | 6.240 | 0,149 | 0,071 | 0,250 | 0,0 % |
| juveniles | chl (b) | 624 | 0,130 | 0,059 | 0,245 | 51,9 % | 6.240 | 0,124 | 0,061 | 0,234 | 49,9 % |
| juveniles | chl (c) | 624 | 0,135 | 0,069 | 0,236 | 0,0 % | 6.240 | 0,127 | 0,069 | 0,213 | 0,0 % |
| juveniles | chl (d) | 624 | 0,162 | 0,072 | 0,240 | 1,0 % | 6.240 | 0,148 | 0,071 | 0,233 | 0,1 % |
| juveniles | distancia a costa (km) | 624 | 60,3 | 25,5 | 88,4 | 0,0 % | 6.240 | 57,8 | 29,9 | 88,5 | 0,0 % |
| juveniles | profundidad (m) | 624 | 2.577 | 1.212 | 2.760 | 1,1 % | 6.240 | 2.532 | 1.146 | 2.764 | 0,2 % |
| adultos | chl (a) | 326 | 0,082 | 0,062 | 0,186 | 0,0 % | 3.260 | 0,077 | 0,061 | 0,173 | 0,3 % |
| adultos | chl (b) | 326 | 0,068 | 0,059 | 0,146 | 47,9 % | 3.260 | 0,072 | 0,058 | 0,152 | 46,6 % |
| adultos | chl (c) | 326 | 0,081 | 0,062 | 0,170 | 0,0 % | 3.260 | 0,078 | 0,061 | 0,154 | 0,0 % |
| adultos | chl (d) | 326 | 0,075 | 0,061 | 0,209 | 3,1 % | 3.260 | 0,075 | 0,061 | 0,199 | 0,2 % |
| adultos | distancia a costa (km) | 326 | 51,3 | 19,3 | 79,0 | 0,0 % | 3.260 | 51,5 | 27,2 | 78,9 | 0,0 % |
| adultos | profundidad (m) | 326 | 1.497 | 396 | 2.741 | 1,5 % | 3.260 | 1.621 | 528 | 2.723 | 0,2 % |
| …de ellos, hembras nidificantes | chl (a) | 218 | 0,066 | 0,059 | 0,089 | 0,0 % | 2.180 | 0,068 | 0,058 | 0,087 | 0,5 % |
| …de ellos, hembras nidificantes | chl (b) | 218 | 0,063 | 0,057 | 0,075 | 46,3 % | 2.180 | 0,065 | 0,056 | 0,081 | 45,9 % |
| …de ellos, hembras nidificantes | chl (c) | 218 | 0,069 | 0,060 | 0,086 | 0,0 % | 2.180 | 0,068 | 0,058 | 0,087 | 0,0 % |
| …de ellos, hembras nidificantes | chl (d) | 218 | 0,065 | 0,059 | 0,078 | 3,2 % | 2.180 | 0,066 | 0,059 | 0,080 | 0,2 % |
| …de ellos, hembras nidificantes | distancia a costa (km) | 218 | 61,6 | 40,6 | 98,1 | 0,0 % | 2.180 | 63,4 | 35,9 | 93,2 | 0,0 % |
| …de ellos, hembras nidificantes | profundidad (m) | 218 | 2.657 | 802 | 2.779 | 1,4 % | 2.180 | 2.544 | 942 | 2.779 | 0,1 % |
| **Todos** | chl (a) | 2.405 | 0,115 | 0,073 | 0,213 | 0,1 % | 24.050 | 0,112 | 0,073 | 0,209 | 0,2 % |
| **Todos** | chl (b) | 2.405 | 0,095 | 0,066 | 0,189 | 49,6 % | 24.050 | 0,096 | 0,067 | 0,192 | 48,8 % |
| **Todos** | chl (c) | 2.405 | 0,106 | 0,071 | 0,193 | 0,0 % | 24.050 | 0,105 | 0,071 | 0,187 | 0,0 % |
| **Todos** | chl (d) | 2.405 | 0,109 | 0,073 | 0,216 | 0,7 % | 24.050 | 0,110 | 0,073 | 0,211 | 0,3 % |
| **Todos** | distancia a costa (km) | 2.405 | 50,3 | 22,7 | 78,0 | 0,0 % | 24.050 | 50,5 | 26,4 | 78,7 | 0,0 % |
| **Todos** | profundidad (m) | 2.405 | 1.636 | 561 | 2.709 | 0,7 % | 24.050 | 1.680 | 594 | 2.695 | 0,2 % |

![Densidades de clorofila P5t_sp](figuras/exploratorio/densidades_chl_P5t_sp.png)

![Densidades de costa y profundidad P5t_sp](figuras/exploratorio/densidades_costa_prof_P5t_sp.png)

### P5

Columnas de la izquierda: presencias; de la derecha: fondo `p95_n10`. n = puntos del grupo; NaN = proporción sin dato en esa variable. En las figuras de densidad, las colas se recortan al P0,5–P99,5 de cada columna y lo de fuera se acumula en los intervalos de los extremos (de ahí algunos picos en los bordes).

| Grupo | Variable | n pres. | Mediana | P25 | P75 | NaN | n fondo | Mediana | P25 | P75 | NaN |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| crías | chl (a) | 1.455 | 0,107 | 0,077 | 0,200 | 0,2 % | 14.550 | 0,110 | 0,077 | 0,200 | 0,1 % |
| crías | chl (b) | 1.455 | 0,095 | 0,070 | 0,181 | 49,0 % | 14.550 | 0,095 | 0,070 | 0,180 | 49,7 % |
| crías | chl (c) | 1.455 | 0,100 | 0,073 | 0,178 | 0,0 % | 14.550 | 0,102 | 0,074 | 0,183 | 0,0 % |
| crías | chl (d) | 1.455 | 0,107 | 0,077 | 0,199 | 0,1 % | 14.550 | 0,110 | 0,078 | 0,196 | 0,3 % |
| crías | distancia a costa (km) | 1.455 | 46,0 | 23,0 | 73,3 | 0,0 % | 14.550 | 47,6 | 25,0 | 74,1 | 0,0 % |
| crías | profundidad (m) | 1.455 | 1.317 | 523 | 2.551 | 0,3 % | 14.550 | 1.365 | 506 | 2.565 | 0,2 % |
| juveniles | chl (a) | 596 | 0,149 | 0,067 | 0,253 | 0,0 % | 5.960 | 0,139 | 0,068 | 0,233 | 0,0 % |
| juveniles | chl (b) | 596 | 0,126 | 0,058 | 0,230 | 51,3 % | 5.960 | 0,115 | 0,059 | 0,206 | 49,0 % |
| juveniles | chl (c) | 596 | 0,130 | 0,068 | 0,226 | 0,0 % | 5.960 | 0,123 | 0,067 | 0,200 | 0,0 % |
| juveniles | chl (d) | 596 | 0,152 | 0,071 | 0,229 | 0,7 % | 5.960 | 0,138 | 0,070 | 0,223 | 0,2 % |
| juveniles | distancia a costa (km) | 596 | 61,9 | 26,3 | 88,5 | 0,0 % | 5.960 | 59,6 | 30,9 | 89,7 | 0,0 % |
| juveniles | profundidad (m) | 596 | 2.570 | 1.245 | 2.759 | 1,2 % | 5.960 | 2.524 | 1.155 | 2.763 | 0,3 % |
| adultos | chl (a) | 265 | 0,075 | 0,060 | 0,171 | 0,0 % | 2.650 | 0,074 | 0,060 | 0,145 | 0,1 % |
| adultos | chl (b) | 265 | 0,066 | 0,058 | 0,127 | 46,0 % | 2.650 | 0,071 | 0,058 | 0,135 | 45,1 % |
| adultos | chl (c) | 265 | 0,080 | 0,061 | 0,164 | 0,0 % | 2.650 | 0,076 | 0,060 | 0,131 | 0,0 % |
| adultos | chl (d) | 265 | 0,071 | 0,060 | 0,185 | 3,8 % | 2.650 | 0,071 | 0,060 | 0,161 | 0,3 % |
| adultos | distancia a costa (km) | 265 | 45,3 | 13,5 | 65,1 | 0,0 % | 2.650 | 48,1 | 25,5 | 72,9 | 0,0 % |
| adultos | profundidad (m) | 265 | 1.050 | 128 | 2.623 | 1,5 % | 2.650 | 1.278 | 407 | 2.632 | 0,2 % |
| …de ellos, hembras nidificantes | chl (a) | 158 | 0,063 | 0,058 | 0,074 | 0,0 % | 1.580 | 0,064 | 0,057 | 0,075 | 0,2 % |
| …de ellos, hembras nidificantes | chl (b) | 158 | 0,061 | 0,055 | 0,067 | 42,4 % | 1.580 | 0,062 | 0,054 | 0,074 | 43,4 % |
| …de ellos, hembras nidificantes | chl (c) | 158 | 0,065 | 0,057 | 0,079 | 0,0 % | 1.580 | 0,065 | 0,057 | 0,078 | 0,0 % |
| …de ellos, hembras nidificantes | chl (d) | 158 | 0,061 | 0,058 | 0,068 | 4,4 % | 1.580 | 0,062 | 0,057 | 0,071 | 0,3 % |
| …de ellos, hembras nidificantes | distancia a costa (km) | 158 | 56,9 | 36,5 | 93,9 | 0,0 % | 1.580 | 60,8 | 34,2 | 87,6 | 0,0 % |
| …de ellos, hembras nidificantes | profundidad (m) | 158 | 2.324 | 619 | 2.748 | 1,3 % | 1.580 | 2.191 | 726 | 2.743 | 0,3 % |
| **Todos** | chl (a) | 2.316 | 0,114 | 0,073 | 0,207 | 0,1 % | 23.160 | 0,111 | 0,073 | 0,204 | 0,1 % |
| **Todos** | chl (b) | 2.316 | 0,094 | 0,066 | 0,183 | 49,3 % | 23.160 | 0,095 | 0,066 | 0,184 | 49,0 % |
| **Todos** | chl (c) | 2.316 | 0,105 | 0,070 | 0,188 | 0,0 % | 23.160 | 0,103 | 0,071 | 0,184 | 0,0 % |
| **Todos** | chl (d) | 2.316 | 0,108 | 0,073 | 0,213 | 0,7 % | 23.160 | 0,109 | 0,073 | 0,206 | 0,2 % |
| **Todos** | distancia a costa (km) | 2.316 | 49,5 | 22,4 | 77,2 | 0,0 % | 23.160 | 50,3 | 26,4 | 78,1 | 0,0 % |
| **Todos** | profundidad (m) | 2.316 | 1.576 | 535 | 2.694 | 0,7 % | 23.160 | 1.631 | 586 | 2.684 | 0,2 % |

![Densidades de clorofila P5](figuras/exploratorio/densidades_chl_P5.png)

![Densidades de costa y profundidad P5](figuras/exploratorio/densidades_costa_prof_P5.png)

### P5t

Columnas de la izquierda: presencias; de la derecha: fondo `p95_n10`. n = puntos del grupo; NaN = proporción sin dato en esa variable. En las figuras de densidad, las colas se recortan al P0,5–P99,5 de cada columna y lo de fuera se acumula en los intervalos de los extremos (de ahí algunos picos en los bordes).

| Grupo | Variable | n pres. | Mediana | P25 | P75 | NaN | n fondo | Mediana | P25 | P75 | NaN |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| crías | chl (a) | 1.455 | 0,107 | 0,077 | 0,200 | 0,2 % | 14.550 | 0,109 | 0,077 | 0,200 | 0,2 % |
| crías | chl (b) | 1.455 | 0,095 | 0,070 | 0,181 | 49,0 % | 14.550 | 0,095 | 0,070 | 0,179 | 48,8 % |
| crías | chl (c) | 1.455 | 0,100 | 0,073 | 0,178 | 0,0 % | 14.550 | 0,103 | 0,074 | 0,182 | 0,0 % |
| crías | chl (d) | 1.455 | 0,107 | 0,077 | 0,199 | 0,1 % | 14.550 | 0,109 | 0,078 | 0,195 | 0,3 % |
| crías | distancia a costa (km) | 1.455 | 46,0 | 23,0 | 73,3 | 0,0 % | 14.550 | 47,7 | 24,9 | 74,3 | 0,0 % |
| crías | profundidad (m) | 1.455 | 1.317 | 523 | 2.551 | 0,3 % | 14.550 | 1.362 | 496 | 2.564 | 0,2 % |
| juveniles | chl (a) | 647 | 0,158 | 0,071 | 0,283 | 0,0 % | 6.470 | 0,153 | 0,073 | 0,262 | 0,0 % |
| juveniles | chl (b) | 647 | 0,135 | 0,061 | 0,272 | 51,8 % | 6.470 | 0,132 | 0,063 | 0,250 | 49,0 % |
| juveniles | chl (c) | 647 | 0,138 | 0,072 | 0,252 | 0,0 % | 6.470 | 0,131 | 0,071 | 0,223 | 0,0 % |
| juveniles | chl (d) | 647 | 0,169 | 0,073 | 0,251 | 0,9 % | 6.470 | 0,157 | 0,073 | 0,242 | 0,1 % |
| juveniles | distancia a costa (km) | 647 | 57,4 | 21,7 | 87,0 | 0,0 % | 6.470 | 55,4 | 28,3 | 87,5 | 0,0 % |
| juveniles | profundidad (m) | 647 | 2.559 | 954 | 2.756 | 2,5 % | 6.470 | 2.485 | 927 | 2.757 | 0,2 % |
| adultos | chl (a) | 326 | 0,082 | 0,062 | 0,186 | 0,0 % | 3.260 | 0,077 | 0,061 | 0,173 | 0,3 % |
| adultos | chl (b) | 326 | 0,068 | 0,059 | 0,146 | 47,9 % | 3.260 | 0,072 | 0,058 | 0,152 | 46,6 % |
| adultos | chl (c) | 326 | 0,081 | 0,062 | 0,170 | 0,0 % | 3.260 | 0,078 | 0,061 | 0,154 | 0,0 % |
| adultos | chl (d) | 326 | 0,075 | 0,061 | 0,209 | 3,1 % | 3.260 | 0,075 | 0,061 | 0,199 | 0,2 % |
| adultos | distancia a costa (km) | 326 | 51,3 | 19,3 | 79,0 | 0,0 % | 3.260 | 51,5 | 27,2 | 78,9 | 0,0 % |
| adultos | profundidad (m) | 326 | 1.497 | 396 | 2.741 | 1,5 % | 3.260 | 1.621 | 528 | 2.723 | 0,2 % |
| …de ellos, hembras nidificantes | chl (a) | 218 | 0,066 | 0,059 | 0,089 | 0,0 % | 2.180 | 0,068 | 0,058 | 0,087 | 0,5 % |
| …de ellos, hembras nidificantes | chl (b) | 218 | 0,063 | 0,057 | 0,075 | 46,3 % | 2.180 | 0,065 | 0,056 | 0,081 | 45,9 % |
| …de ellos, hembras nidificantes | chl (c) | 218 | 0,069 | 0,060 | 0,086 | 0,0 % | 2.180 | 0,068 | 0,058 | 0,087 | 0,0 % |
| …de ellos, hembras nidificantes | chl (d) | 218 | 0,065 | 0,059 | 0,078 | 3,2 % | 2.180 | 0,066 | 0,059 | 0,080 | 0,2 % |
| …de ellos, hembras nidificantes | distancia a costa (km) | 218 | 61,6 | 40,6 | 98,1 | 0,0 % | 2.180 | 63,4 | 35,9 | 93,2 | 0,0 % |
| …de ellos, hembras nidificantes | profundidad (m) | 218 | 2.657 | 802 | 2.779 | 1,4 % | 2.180 | 2.544 | 942 | 2.779 | 0,1 % |
| **Todos** | chl (a) | 2.428 | 0,117 | 0,073 | 0,217 | 0,1 % | 24.280 | 0,113 | 0,073 | 0,213 | 0,2 % |
| **Todos** | chl (b) | 2.428 | 0,096 | 0,066 | 0,194 | 49,6 % | 24.280 | 0,097 | 0,067 | 0,196 | 48,6 % |
| **Todos** | chl (c) | 2.428 | 0,107 | 0,071 | 0,197 | 0,0 % | 24.280 | 0,106 | 0,071 | 0,190 | 0,0 % |
| **Todos** | chl (d) | 2.428 | 0,111 | 0,073 | 0,221 | 0,7 % | 24.280 | 0,112 | 0,073 | 0,213 | 0,3 % |
| **Todos** | distancia a costa (km) | 2.428 | 49,6 | 22,1 | 77,7 | 0,0 % | 24.280 | 50,0 | 26,0 | 78,4 | 0,0 % |
| **Todos** | profundidad (m) | 2.428 | 1.619 | 534 | 2.708 | 1,1 % | 24.280 | 1.654 | 573 | 2.692 | 0,2 % |

![Densidades de clorofila P5t](figuras/exploratorio/densidades_chl_P5t.png)

![Densidades de costa y profundidad P5t](figuras/exploratorio/densidades_costa_prof_P5t.png)

Proporción de puntos sobre la plataforma (profundidad ≤ 200 m, entre los que tienen profundidad; **supuesto del autor, sin referencia**: umbral convencional) y a ≤ 10 km de la costa:

| Escenario | Grupo | Pres. ≤ 200 m | Pres. ≤ 10 km | Fondo ≤ 200 m | Fondo ≤ 10 km |
|---|---:|---:|---:|---:|---:|
| P5t_sp | crías | 15,1 % | 9,4 % | 15,8 % | 9,3 % |
| P5t_sp | juveniles | 16,7 % | 15,2 % | 11,5 % | 7,7 % |
| P5t_sp | adultos | 23,1 % | 18,1 % | 15,8 % | 9,0 % |
| P5t_sp | …de ellos, hembras nidificantes | 13,5 % | 9,2 % | 11,6 % | 6,4 % |
| P5t_sp | **Todos** | 16,6 % | 12,1 % | 14,7 % | 8,9 % |
| P5 | crías | 15,1 % | 9,4 % | 15,1 % | 9,4 % |
| P5 | juveniles | 16,3 % | 14,6 % | 11,4 % | 7,1 % |
| P5 | adultos | 27,2 % | 20,8 % | 19,3 % | 9,2 % |
| P5 | …de ellos, hembras nidificantes | 17,3 % | 10,8 % | 15,5 % | 6,2 % |
| P5 | **Todos** | 16,8 % | 12,0 % | 14,7 % | 8,8 % |
| P5t | crías | 15,1 % | 9,4 % | 15,8 % | 9,3 % |
| P5t | juveniles | 18,5 % | 18,2 % | 12,1 % | 8,3 % |
| P5t | adultos | 23,1 % | 18,1 % | 15,8 % | 9,0 % |
| P5t | …de ellos, hembras nidificantes | 13,5 % | 9,2 % | 11,6 % | 6,4 % |
| P5t | **Todos** | 17,1 % | 12,9 % | 14,8 % | 9,0 % |

### Correlación de Spearman entre clorofila, costa y profundidad

ρ por pares completos, **dentro** de presencias y **dentro** del fondo, sin p-valores (ver arriba). La n es la de los puntos con (a), costa y profundidad a la vez; con (b) es aprox. la mitad (nubes).

#### P5t_sp

| Grupo | Conjunto | n (a, costa, prof.) | chl (a)–costa | chl (b)–costa | chl (c)–costa | chl (d)–costa | chl (a)–prof. | chl (b)–prof. | chl (c)–prof. | chl (d)–prof. | costa–prof. |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| crías | presencias | 1.447 | 0,15 | 0,18 | 0,13 | 0,14 | 0,07 | 0,07 | 0,03 | 0,06 | 0,74 |
| juveniles | presencias | 617 | -0,43 | -0,48 | -0,42 | -0,48 | -0,18 | -0,23 | -0,18 | -0,21 | 0,77 |
| adultos | presencias | 321 | -0,36 | -0,27 | -0,27 | -0,35 | -0,25 | -0,13 | -0,16 | -0,24 | 0,85 |
| …de ellos, hembras nidificantes | presencias | 215 | -0,07 | 0,03 | 0,02 | -0,03 | 0,16 | 0,31 | 0,24 | 0,21 | 0,76 |
| **Todos** | presencias | 2.385 | -0,10 | -0,08 | -0,09 | -0,12 | -0,05 | -0,06 | -0,06 | -0,07 | 0,78 |
| crías | fondo | 14.492 | 0,09 | 0,10 | 0,07 | 0,08 | 0,03 | 0,02 | 0,01 | 0,02 | 0,74 |
| juveniles | fondo | 6.229 | -0,37 | -0,39 | -0,35 | -0,40 | -0,14 | -0,17 | -0,12 | -0,16 | 0,76 |
| adultos | fondo | 3.243 | -0,25 | -0,26 | -0,20 | -0,26 | -0,15 | -0,15 | -0,11 | -0,18 | 0,80 |
| …de ellos, hembras nidificantes | fondo | 2.167 | -0,05 | -0,12 | 0,02 | -0,04 | 0,15 | 0,09 | 0,21 | 0,15 | 0,76 |
| **Todos** | fondo | 23.964 | -0,09 | -0,09 | -0,08 | -0,10 | -0,04 | -0,05 | -0,04 | -0,05 | 0,76 |

![Clorofila frente a costa y profundidad P5t_sp](figuras/exploratorio/chl_costa_prof_P5t_sp.png)

#### P5

| Grupo | Conjunto | n (a, costa, prof.) | chl (a)–costa | chl (b)–costa | chl (c)–costa | chl (d)–costa | chl (a)–prof. | chl (b)–prof. | chl (c)–prof. | chl (d)–prof. | costa–prof. |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| crías | presencias | 1.447 | 0,15 | 0,18 | 0,13 | 0,14 | 0,07 | 0,07 | 0,03 | 0,06 | 0,74 |
| juveniles | presencias | 589 | -0,43 | -0,48 | -0,42 | -0,49 | -0,20 | -0,26 | -0,19 | -0,23 | 0,77 |
| adultos | presencias | 261 | -0,51 | -0,38 | -0,39 | -0,48 | -0,43 | -0,24 | -0,30 | -0,41 | 0,85 |
| …de ellos, hembras nidificantes | presencias | 156 | -0,30 | -0,16 | -0,14 | -0,22 | -0,12 | 0,16 | 0,03 | -0,09 | 0,77 |
| **Todos** | presencias | 2.297 | -0,10 | -0,08 | -0,10 | -0,11 | -0,06 | -0,07 | -0,07 | -0,08 | 0,78 |
| crías | fondo | 14.504 | 0,09 | 0,11 | 0,07 | 0,09 | 0,03 | 0,03 | -0,00 | 0,02 | 0,74 |
| juveniles | fondo | 5.943 | -0,37 | -0,35 | -0,34 | -0,38 | -0,15 | -0,16 | -0,13 | -0,15 | 0,75 |
| adultos | fondo | 2.641 | -0,36 | -0,32 | -0,31 | -0,37 | -0,31 | -0,30 | -0,27 | -0,34 | 0,80 |
| …de ellos, hembras nidificantes | fondo | 1.572 | -0,25 | -0,22 | -0,15 | -0,27 | -0,15 | -0,18 | -0,06 | -0,22 | 0,77 |
| **Todos** | fondo | 23.088 | -0,08 | -0,08 | -0,08 | -0,09 | -0,05 | -0,05 | -0,06 | -0,06 | 0,76 |

![Clorofila frente a costa y profundidad P5](figuras/exploratorio/chl_costa_prof_P5.png)

#### P5t

| Grupo | Conjunto | n (a, costa, prof.) | chl (a)–costa | chl (b)–costa | chl (c)–costa | chl (d)–costa | chl (a)–prof. | chl (b)–prof. | chl (c)–prof. | chl (d)–prof. | costa–prof. |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| crías | presencias | 1.447 | 0,15 | 0,18 | 0,13 | 0,14 | 0,07 | 0,07 | 0,03 | 0,06 | 0,74 |
| juveniles | presencias | 631 | -0,48 | -0,53 | -0,47 | -0,54 | -0,23 | -0,29 | -0,22 | -0,26 | 0,78 |
| adultos | presencias | 321 | -0,36 | -0,27 | -0,27 | -0,35 | -0,25 | -0,13 | -0,16 | -0,24 | 0,85 |
| …de ellos, hembras nidificantes | presencias | 215 | -0,07 | 0,03 | 0,02 | -0,03 | 0,16 | 0,31 | 0,24 | 0,21 | 0,76 |
| **Todos** | presencias | 2.399 | -0,12 | -0,10 | -0,12 | -0,14 | -0,07 | -0,08 | -0,07 | -0,09 | 0,79 |
| crías | fondo | 14.492 | 0,09 | 0,10 | 0,07 | 0,08 | 0,03 | 0,02 | 0,01 | 0,02 | 0,74 |
| juveniles | fondo | 6.459 | -0,40 | -0,43 | -0,38 | -0,44 | -0,19 | -0,24 | -0,18 | -0,22 | 0,77 |
| adultos | fondo | 3.243 | -0,25 | -0,26 | -0,20 | -0,26 | -0,15 | -0,15 | -0,11 | -0,18 | 0,80 |
| …de ellos, hembras nidificantes | fondo | 2.167 | -0,05 | -0,12 | 0,02 | -0,04 | 0,15 | 0,09 | 0,21 | 0,15 | 0,76 |
| **Todos** | fondo | 24.194 | -0,10 | -0,11 | -0,10 | -0,12 | -0,05 | -0,07 | -0,06 | -0,07 | 0,77 |

![Clorofila frente a costa y profundidad P5t](figuras/exploratorio/chl_costa_prof_P5t.png)

## 3. Animal-días por animal

Animal-días en la zona. Cuota = días del animal / días de su grupo en ese escenario. En **negrita**, > 10% de su grupo (umbral fijado en la petición). Las hembras nidificantes llevan además su cuota dentro de las nidificantes. Ojo: con menos de 10 animales en un grupo, la cuota media ya es > 10 % (adultos 6 → 16,7 %; nidificantes 4 → 25 %), así que ahí el umbral no discrimina.

| Animal | Grupo | Nidificante | Días P5t_sp | Días P5 | Días P5t | Cuota P5t_sp | Cuota P5 | Cuota P5t | Cuota entre nidificantes (P5t_sp / P5 / P5t) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `Denia_PTT_160302` | crías |  | 247 | 247 | 247 | **17,0 %** | **17,0 %** | **17,0 %** |  |
| `Vinaros_PTT_34231` | crías |  | 218 | 218 | 218 | **15,0 %** | **15,0 %** | **15,0 %** |  |
| `SantaPola_PTT_163095` | crías |  | 119 | 119 | 119 | 8,2 % | 8,2 % | 8,2 % |  |
| `Castello_PTT_44324` | crías |  | 89 | 89 | 89 | 6,1 % | 6,1 % | 6,1 % |  |
| `Bonita_PTT_163090` | crías |  | 84 | 84 | 84 | 5,8 % | 5,8 % | 5,8 % |  |
| `Rabiosa_PTT_160302` | crías |  | 72 | 72 | 72 | 4,9 % | 4,9 % | 4,9 % |  |
| `Vendetta_PTT_163089` | crías |  | 72 | 72 | 72 | 4,9 % | 4,9 % | 4,9 % |  |
| `Benicarlo_PTT_34232` | crías |  | 68 | 68 | 68 | 4,7 % | 4,7 % | 4,7 % |  |
| `Gandia_PTT_44325` | crías |  | 68 | 68 | 68 | 4,7 % | 4,7 % | 4,7 % |  |
| `Serena_PTT_160305` | crías |  | 68 | 68 | 68 | 4,7 % | 4,7 % | 4,7 % |  |
| `Toby_PTT_163092` | crías |  | 68 | 68 | 68 | 4,7 % | 4,7 % | 4,7 % |  |
| `Cullera_PTT_34233` | crías |  | 64 | 64 | 64 | 4,4 % | 4,4 % | 4,4 % |  |
| `Cocedora_PTT_160301` | crías |  | 61 | 61 | 61 | 4,2 % | 4,2 % | 4,2 % |  |
| `Pichirichi_PTT_160304` | crías |  | 57 | 57 | 57 | 3,9 % | 3,9 % | 3,9 % |  |
| `Torrevieja_PTT_44326` | crías |  | 47 | 47 | 47 | 3,2 % | 3,2 % | 3,2 % |  |
| `Borriana_PTT_163093` | crías |  | 31 | 31 | 31 | 2,1 % | 2,1 % | 2,1 % |  |
| `Dora_PTT_163091` | crías |  | 22 | 22 | 22 | 1,5 % | 1,5 % | 1,5 % |  |
| `Seis_PTT_163910` | juveniles |  | 113 | 113 | 113 | **18,1 %** | **19,0 %** | **17,5 %** |  |
| `Cuqui_SPOT_64583` | juveniles |  | 91 | 91 | 91 | **14,6 %** | **15,3 %** | **14,1 %** |  |
| `Luisa_SPOT_64584` | juveniles |  | 86 | 86 | 86 | **13,8 %** | **14,4 %** | **13,3 %** |  |
| `Theworld_SPOT_60611` | juveniles |  | 75 | 75 | 75 | **12,0 %** | **12,6 %** | **11,6 %** |  |
| `Ali_SPOT_60624` | juveniles |  | 72 | 72 | 72 | **11,5 %** | **12,1 %** | **11,1 %** |  |
| `Vistamar_SPOT_45950` | juveniles |  | 48 | 27 | 48 | 7,7 % | 4,5 % | 7,4 % |  |
| `NuevaVicenta_SPOT_45951` | juveniles |  | 34 | 34 | 34 | 5,4 % | 5,7 % | 5,3 % |  |
| `Nueve_PTT_163909` | juveniles |  | 30 | 30 | 30 | 4,8 % | 5,0 % | 4,6 % |  |
| `Kika_SPOT_66604` | juveniles |  | 28 | 25 | 51 | 4,5 % | 4,2 % | 7,9 % |  |
| `Princess_SPOT_45952` | juveniles |  | 24 | 20 | 24 | 3,8 % | 3,4 % | 3,7 % |  |
| `Wonder_SPOT_36539` | juveniles |  | 23 | 23 | 23 | 3,7 % | 3,9 % | 3,6 % |  |
| `Yaiza_SPOT_33052` | adultos | sí | 104 | 57 | 104 | **31,9 %** | **21,5 %** | **31,9 %** | 47,7 % / 36,1 % / 47,7 % |
| `Ana_SPOT_36422` | adultos | sí | 87 | 76 | 87 | **26,7 %** | **28,7 %** | **26,7 %** | 39,9 % / 48,1 % / 39,9 % |
| `Luna_SPLASH_164928` | adultos |  | 78 | 77 | 78 | **23,9 %** | **29,1 %** | **23,9 %** |  |
| `Murcia_SPOT_66605` | adultos |  | 30 | 30 | 30 | 9,2 % | **11,3 %** | 9,2 % |  |
| `Mascleta_PTT_160303` | adultos | sí | 17 | 15 | 17 | 5,2 % | 5,7 % | 5,2 % | 7,8 % / 9,5 % / 7,8 % |
| `Maria_SPOT_60623` | adultos | sí | 10 | 10 | 10 | 3,1 % | 3,8 % | 3,1 % | 4,6 % / 6,3 % / 4,6 % |

Animales que superan el 10 % de los días de su grupo:

- P5t_sp, crías (17 animales): `Denia_PTT_160302` 17,0 %, `Vinaros_PTT_34231` 15,0 %; entre los 2 suman 32,0 % de los días del grupo.
- P5t_sp, juveniles (11 animales): `Seis_PTT_163910` 18,1 %, `Cuqui_SPOT_64583` 14,6 %, `Luisa_SPOT_64584` 13,8 %, `Theworld_SPOT_60611` 12,0 %, `Ali_SPOT_60624` 11,5 %; entre los 5 suman 70,0 % de los días del grupo.
- P5t_sp, adultos (6 animales): `Yaiza_SPOT_33052` 31,9 %, `Ana_SPOT_36422` 26,7 %, `Luna_SPLASH_164928` 23,9 %; entre los 3 suman 82,5 % de los días del grupo.
- P5, crías (17 animales): `Denia_PTT_160302` 17,0 %, `Vinaros_PTT_34231` 15,0 %; entre los 2 suman 32,0 % de los días del grupo.
- P5, juveniles (11 animales): `Seis_PTT_163910` 19,0 %, `Cuqui_SPOT_64583` 15,3 %, `Luisa_SPOT_64584` 14,4 %, `Theworld_SPOT_60611` 12,6 %, `Ali_SPOT_60624` 12,1 %; entre los 5 suman 73,3 % de los días del grupo.
- P5, adultos (6 animales): `Yaiza_SPOT_33052` 21,5 %, `Ana_SPOT_36422` 28,7 %, `Luna_SPLASH_164928` 29,1 %, `Murcia_SPOT_66605` 11,3 %; entre los 4 suman 90,6 % de los días del grupo.
- P5t, crías (17 animales): `Denia_PTT_160302` 17,0 %, `Vinaros_PTT_34231` 15,0 %; entre los 2 suman 32,0 % de los días del grupo.
- P5t, juveniles (11 animales): `Seis_PTT_163910` 17,5 %, `Cuqui_SPOT_64583` 14,1 %, `Luisa_SPOT_64584` 13,3 %, `Theworld_SPOT_60611` 11,6 %, `Ali_SPOT_60624` 11,1 %; entre los 5 suman 67,5 % de los días del grupo.
- P5t, adultos (6 animales): `Yaiza_SPOT_33052` 31,9 %, `Ana_SPOT_36422` 26,7 %, `Luna_SPLASH_164928` 23,9 %; entre los 3 suman 82,5 % de los días del grupo.

## 4. Sensibilidad: animales con duración de seguimiento discrepante

Los cuatro de la nota (163350, 163354, 163348 y Yaiza/33052), buscados por número de marca en las presencias de este análisis:

- 163350: **no está** (es POP-UP, ya excluida)
- 163354: **no está** (es POP-UP, ya excluida)
- 163348: **no está** (es POP-UP, ya excluida)
- Yaiza/33052: `Yaiza_SPOT_33052`

Animal-días que se quitan: P5t_sp 104 presencias y 1.040 puntos de fondo; P5 57 presencias y 570 puntos de fondo; P5t 104 presencias y 1.040 puntos de fondo.

Mismas tablas del punto 2, solo las filas que cambian (el resto es idéntico): con → sin.

| Esc. | Grupo | Variable | n pres. | Mediana pres. | P25 pres. | P75 pres. | NaN pres. | Mediana fondo | P25 fondo | P75 fondo |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| P5t_sp | adultos | chl (a) | 326 → 222 | 0,082 → 0,085 | 0,062 → 0,060 | 0,186 → 0,187 | 0,0 → 0,0 % | 0,077 → 0,079 | 0,061 → 0,061 | 0,173 → 0,182 |
| P5t_sp | adultos | chl (b) | 326 → 222 | 0,068 → 0,066 | 0,059 → 0,057 | 0,146 → 0,161 | 47,9 → 46,8 % | 0,072 → 0,073 | 0,058 → 0,058 | 0,152 → 0,158 |
| P5t_sp | adultos | chl (c) | 326 → 222 | 0,081 → 0,084 | 0,062 → 0,060 | 0,170 → 0,185 | 0,0 → 0,0 % | 0,078 → 0,080 | 0,061 → 0,061 | 0,154 → 0,165 |
| P5t_sp | adultos | chl (d) | 326 → 222 | 0,075 → 0,078 | 0,061 → 0,061 | 0,209 → 0,232 | 3,1 → 4,1 % | 0,075 → 0,077 | 0,061 → 0,062 | 0,199 → 0,229 |
| P5t_sp | adultos | distancia a costa (km) | 326 → 222 | 51,3 → 43,6 | 19,3 → 12,1 | 79,0 → 61,6 | 0,0 → 0,0 % | 51,5 → 44,8 | 27,2 → 22,7 | 78,9 → 67,5 |
| P5t_sp | adultos | profundidad (m) | 326 → 222 | 1.497 → 796 | 396 → 109 | 2.741 → 2.384 | 1,5 → 0,9 % | 1.621 → 967 | 528 → 298 | 2.723 → 2.317 |
| P5t_sp | …de ellos, hembras nidificantes | chl (a) | 218 → 114 | 0,066 → 0,061 | 0,059 → 0,057 | 0,089 → 0,073 | 0,0 → 0,0 % | 0,068 → 0,064 | 0,058 → 0,056 | 0,087 → 0,076 |
| P5t_sp | …de ellos, hembras nidificantes | chl (b) | 218 → 114 | 0,063 → 0,058 | 0,057 → 0,053 | 0,075 → 0,066 | 46,3 → 43,0 % | 0,065 → 0,061 | 0,056 → 0,054 | 0,081 → 0,072 |
| P5t_sp | …de ellos, hembras nidificantes | chl (c) | 218 → 114 | 0,069 → 0,062 | 0,060 → 0,055 | 0,086 → 0,077 | 0,0 → 0,0 % | 0,068 → 0,065 | 0,058 → 0,056 | 0,087 → 0,077 |
| P5t_sp | …de ellos, hembras nidificantes | chl (d) | 218 → 114 | 0,065 → 0,061 | 0,059 → 0,057 | 0,078 → 0,069 | 3,2 → 5,3 % | 0,066 → 0,064 | 0,059 → 0,058 | 0,080 → 0,073 |
| P5t_sp | …de ellos, hembras nidificantes | distancia a costa (km) | 218 → 114 | 61,6 → 54,1 | 40,6 → 38,1 | 98,1 → 88,0 | 0,0 → 0,0 % | 63,4 → 58,4 | 35,9 → 31,8 | 93,2 → 83,2 |
| P5t_sp | …de ellos, hembras nidificantes | profundidad (m) | 218 → 114 | 2.657 → 1.740 | 802 → 449 | 2.779 → 2.717 | 1,4 → 0,0 % | 2.544 → 1.714 | 942 → 557 | 2.779 → 2.693 |
| P5t_sp | **Todos** | chl (a) | 2.405 → 2.301 | 0,115 → 0,118 | 0,073 → 0,074 | 0,213 → 0,215 | 0,1 → 0,1 % | 0,112 → 0,114 | 0,073 → 0,074 | 0,209 → 0,212 |
| P5t_sp | **Todos** | chl (b) | 2.405 → 2.301 | 0,095 → 0,098 | 0,066 → 0,066 | 0,189 → 0,193 | 49,6 → 49,6 % | 0,096 → 0,098 | 0,067 → 0,067 | 0,192 → 0,194 |
| P5t_sp | **Todos** | chl (c) | 2.405 → 2.301 | 0,106 → 0,108 | 0,071 → 0,071 | 0,193 → 0,195 | 0,0 → 0,0 % | 0,105 → 0,107 | 0,071 → 0,071 | 0,187 → 0,190 |
| P5t_sp | **Todos** | chl (d) | 2.405 → 2.301 | 0,109 → 0,112 | 0,073 → 0,074 | 0,216 → 0,220 | 0,7 → 0,7 % | 0,110 → 0,113 | 0,073 → 0,074 | 0,211 → 0,212 |
| P5t_sp | **Todos** | distancia a costa (km) | 2.405 → 2.301 | 50,3 → 49,0 | 22,7 → 22,2 | 78,0 → 76,4 | 0,0 → 0,0 % | 50,5 → 49,7 | 26,4 → 25,9 | 78,7 → 77,6 |
| P5t_sp | **Todos** | profundidad (m) | 2.405 → 2.301 | 1.636 → 1.565 | 561 → 529 | 2.709 → 2.690 | 0,7 → 0,6 % | 1.680 → 1.605 | 594 → 559 | 2.695 → 2.677 |
| P5 | adultos | chl (a) | 265 → 208 | 0,075 → 0,087 | 0,060 → 0,060 | 0,171 → 0,194 | 0,0 → 0,0 % | 0,074 → 0,079 | 0,060 → 0,061 | 0,145 → 0,189 |
| P5 | adultos | chl (b) | 265 → 208 | 0,066 → 0,066 | 0,058 → 0,056 | 0,127 → 0,165 | 46,0 → 47,1 % | 0,071 → 0,076 | 0,058 → 0,058 | 0,135 → 0,170 |
| P5 | adultos | chl (c) | 265 → 208 | 0,080 → 0,085 | 0,061 → 0,059 | 0,164 → 0,192 | 0,0 → 0,0 % | 0,076 → 0,080 | 0,060 → 0,061 | 0,131 → 0,170 |
| P5 | adultos | chl (d) | 265 → 208 | 0,071 → 0,077 | 0,060 → 0,061 | 0,185 → 0,237 | 3,8 → 4,3 % | 0,071 → 0,075 | 0,060 → 0,061 | 0,161 → 0,229 |
| P5 | adultos | distancia a costa (km) | 265 → 208 | 45,3 → 42,6 | 13,5 → 11,6 | 65,1 → 58,8 | 0,0 → 0,0 % | 48,1 → 42,7 | 25,5 → 23,1 | 72,9 → 65,8 |
| P5 | adultos | profundidad (m) | 265 → 208 | 1.050 → 749 | 128 → 102 | 2.623 → 2.168 | 1,5 → 1,0 % | 1.278 → 905 | 407 → 272 | 2.632 → 2.016 |
| P5 | …de ellos, hembras nidificantes | chl (a) | 158 → 101 | 0,063 → 0,060 | 0,058 → 0,056 | 0,074 → 0,067 | 0,0 → 0,0 % | 0,064 → 0,063 | 0,057 → 0,056 | 0,075 → 0,074 |
| P5 | …de ellos, hembras nidificantes | chl (b) | 158 → 101 | 0,061 → 0,058 | 0,055 → 0,053 | 0,067 → 0,064 | 42,4 → 42,6 % | 0,062 → 0,061 | 0,054 → 0,053 | 0,074 → 0,073 |
| P5 | …de ellos, hembras nidificantes | chl (c) | 158 → 101 | 0,065 → 0,060 | 0,057 → 0,055 | 0,079 → 0,076 | 0,0 → 0,0 % | 0,065 → 0,063 | 0,057 → 0,055 | 0,078 → 0,075 |
| P5 | …de ellos, hembras nidificantes | chl (d) | 158 → 101 | 0,061 → 0,061 | 0,058 → 0,056 | 0,068 → 0,067 | 4,4 → 5,9 % | 0,062 → 0,063 | 0,057 → 0,057 | 0,071 → 0,071 |
| P5 | …de ellos, hembras nidificantes | distancia a costa (km) | 158 → 101 | 56,9 → 53,2 | 36,5 → 36,0 | 93,9 → 86,3 | 0,0 → 0,0 % | 60,8 → 56,1 | 34,2 → 30,8 | 87,6 → 78,6 |
| P5 | …de ellos, hembras nidificantes | profundidad (m) | 158 → 101 | 2.324 → 1.088 | 619 → 359 | 2.748 → 2.574 | 1,3 → 0,0 % | 2.191 → 1.286 | 726 → 410 | 2.743 → 2.574 |
| P5 | **Todos** | chl (a) | 2.316 → 2.259 | 0,114 → 0,117 | 0,073 → 0,074 | 0,207 → 0,211 | 0,1 → 0,1 % | 0,111 → 0,113 | 0,073 → 0,074 | 0,204 → 0,208 |
| P5 | **Todos** | chl (b) | 2.316 → 2.259 | 0,094 → 0,098 | 0,066 → 0,066 | 0,183 → 0,190 | 49,3 → 49,4 % | 0,095 → 0,097 | 0,066 → 0,067 | 0,184 → 0,187 |
| P5 | **Todos** | chl (c) | 2.316 → 2.259 | 0,105 → 0,107 | 0,070 → 0,071 | 0,188 → 0,190 | 0,0 → 0,0 % | 0,103 → 0,105 | 0,071 → 0,071 | 0,184 → 0,188 |
| P5 | **Todos** | chl (d) | 2.316 → 2.259 | 0,108 → 0,111 | 0,073 → 0,074 | 0,213 → 0,215 | 0,7 → 0,7 % | 0,109 → 0,112 | 0,073 → 0,074 | 0,206 → 0,209 |
| P5 | **Todos** | distancia a costa (km) | 2.316 → 2.259 | 49,5 → 49,0 | 22,4 → 22,2 | 77,2 → 76,2 | 0,0 → 0,0 % | 50,3 → 49,8 | 26,4 → 26,1 | 78,1 → 77,3 |
| P5 | **Todos** | profundidad (m) | 2.316 → 2.259 | 1.576 → 1.542 | 535 → 528 | 2.694 → 2.682 | 0,7 → 0,6 % | 1.631 → 1.587 | 586 → 567 | 2.684 → 2.673 |
| P5t | adultos | chl (a) | 326 → 222 | 0,082 → 0,085 | 0,062 → 0,060 | 0,186 → 0,187 | 0,0 → 0,0 % | 0,077 → 0,079 | 0,061 → 0,061 | 0,173 → 0,182 |
| P5t | adultos | chl (b) | 326 → 222 | 0,068 → 0,066 | 0,059 → 0,057 | 0,146 → 0,161 | 47,9 → 46,8 % | 0,072 → 0,073 | 0,058 → 0,058 | 0,152 → 0,158 |
| P5t | adultos | chl (c) | 326 → 222 | 0,081 → 0,084 | 0,062 → 0,060 | 0,170 → 0,185 | 0,0 → 0,0 % | 0,078 → 0,080 | 0,061 → 0,061 | 0,154 → 0,165 |
| P5t | adultos | chl (d) | 326 → 222 | 0,075 → 0,078 | 0,061 → 0,061 | 0,209 → 0,232 | 3,1 → 4,1 % | 0,075 → 0,077 | 0,061 → 0,062 | 0,199 → 0,229 |
| P5t | adultos | distancia a costa (km) | 326 → 222 | 51,3 → 43,6 | 19,3 → 12,1 | 79,0 → 61,6 | 0,0 → 0,0 % | 51,5 → 44,8 | 27,2 → 22,7 | 78,9 → 67,5 |
| P5t | adultos | profundidad (m) | 326 → 222 | 1.497 → 796 | 396 → 109 | 2.741 → 2.384 | 1,5 → 0,9 % | 1.621 → 967 | 528 → 298 | 2.723 → 2.317 |
| P5t | …de ellos, hembras nidificantes | chl (a) | 218 → 114 | 0,066 → 0,061 | 0,059 → 0,057 | 0,089 → 0,073 | 0,0 → 0,0 % | 0,068 → 0,064 | 0,058 → 0,056 | 0,087 → 0,076 |
| P5t | …de ellos, hembras nidificantes | chl (b) | 218 → 114 | 0,063 → 0,058 | 0,057 → 0,053 | 0,075 → 0,066 | 46,3 → 43,0 % | 0,065 → 0,061 | 0,056 → 0,054 | 0,081 → 0,072 |
| P5t | …de ellos, hembras nidificantes | chl (c) | 218 → 114 | 0,069 → 0,062 | 0,060 → 0,055 | 0,086 → 0,077 | 0,0 → 0,0 % | 0,068 → 0,065 | 0,058 → 0,056 | 0,087 → 0,077 |
| P5t | …de ellos, hembras nidificantes | chl (d) | 218 → 114 | 0,065 → 0,061 | 0,059 → 0,057 | 0,078 → 0,069 | 3,2 → 5,3 % | 0,066 → 0,064 | 0,059 → 0,058 | 0,080 → 0,073 |
| P5t | …de ellos, hembras nidificantes | distancia a costa (km) | 218 → 114 | 61,6 → 54,1 | 40,6 → 38,1 | 98,1 → 88,0 | 0,0 → 0,0 % | 63,4 → 58,4 | 35,9 → 31,8 | 93,2 → 83,2 |
| P5t | …de ellos, hembras nidificantes | profundidad (m) | 218 → 114 | 2.657 → 1.740 | 802 → 449 | 2.779 → 2.717 | 1,4 → 0,0 % | 2.544 → 1.714 | 942 → 557 | 2.779 → 2.693 |
| P5t | **Todos** | chl (a) | 2.428 → 2.324 | 0,117 → 0,119 | 0,073 → 0,074 | 0,217 → 0,220 | 0,1 → 0,1 % | 0,113 → 0,115 | 0,073 → 0,074 | 0,213 → 0,216 |
| P5t | **Todos** | chl (b) | 2.428 → 2.324 | 0,096 → 0,099 | 0,066 → 0,066 | 0,194 → 0,197 | 49,6 → 49,6 % | 0,097 → 0,099 | 0,067 → 0,067 | 0,196 → 0,198 |
| P5t | **Todos** | chl (c) | 2.428 → 2.324 | 0,107 → 0,109 | 0,071 → 0,071 | 0,197 → 0,199 | 0,0 → 0,0 % | 0,106 → 0,108 | 0,071 → 0,072 | 0,190 → 0,193 |
| P5t | **Todos** | chl (d) | 2.428 → 2.324 | 0,111 → 0,114 | 0,073 → 0,074 | 0,221 → 0,223 | 0,7 → 0,7 % | 0,112 → 0,114 | 0,073 → 0,074 | 0,213 → 0,215 |
| P5t | **Todos** | distancia a costa (km) | 2.428 → 2.324 | 49,6 → 48,4 | 22,1 → 21,9 | 77,7 → 75,9 | 0,0 → 0,0 % | 50,0 → 49,3 | 26,0 → 25,5 | 78,4 → 77,3 |
| P5t | **Todos** | profundidad (m) | 2.428 → 2.324 | 1.619 → 1.553 | 534 → 516 | 2.708 → 2.688 | 1,1 → 1,0 % | 1.654 → 1.575 | 573 → 543 | 2.692 → 2.674 |

Spearman, filas que cambian (con → sin):

| Esc. | Grupo | Conjunto | chl (a)–costa | chl (b)–costa | chl (c)–costa | chl (d)–costa | chl (a)–prof. | chl (b)–prof. | chl (c)–prof. | chl (d)–prof. | costa–prof. |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| P5t_sp | adultos | presencias | -0,36 → -0,47 | -0,27 → -0,38 | -0,27 → -0,35 | -0,35 → -0,40 | -0,25 → -0,37 | -0,13 → -0,28 | -0,16 → -0,26 | -0,24 → -0,30 | 0,85 → 0,86 |
| P5t_sp | …de ellos, hembras nidificantes | presencias | -0,07 → -0,13 | 0,03 → 0,01 | 0,02 → 0,01 | -0,03 → 0,06 | 0,16 → -0,11 | 0,31 → 0,03 | 0,24 → 0,01 | 0,21 → 0,14 | 0,76 → 0,82 |
| P5t_sp | **Todos** | presencias | -0,10 → -0,09 | -0,08 → -0,07 | -0,09 → -0,09 | -0,12 → -0,10 | -0,05 → -0,04 | -0,06 → -0,05 | -0,06 → -0,05 | -0,07 → -0,05 | 0,78 → 0,78 |
| P5t_sp | adultos | fondo | -0,25 → -0,32 | -0,26 → -0,33 | -0,20 → -0,28 | -0,26 → -0,31 | -0,15 → -0,23 | -0,15 → -0,24 | -0,11 → -0,20 | -0,18 → -0,22 | 0,80 → 0,82 |
| P5t_sp | …de ellos, hembras nidificantes | fondo | -0,05 → -0,16 | -0,12 → -0,28 | 0,02 → -0,06 | -0,04 → -0,10 | 0,15 → -0,09 | 0,09 → -0,25 | 0,21 → -0,01 | 0,15 → -0,03 | 0,76 → 0,81 |
| P5t_sp | **Todos** | fondo | -0,09 → -0,08 | -0,09 → -0,08 | -0,08 → -0,08 | -0,10 → -0,09 | -0,04 → -0,03 | -0,05 → -0,04 | -0,04 → -0,04 | -0,05 → -0,04 | 0,76 → 0,76 |
| P5 | adultos | presencias | -0,51 → -0,48 | -0,38 → -0,41 | -0,39 → -0,37 | -0,48 → -0,42 | -0,43 → -0,38 | -0,24 → -0,28 | -0,30 → -0,26 | -0,41 → -0,31 | 0,85 → 0,86 |
| P5 | …de ellos, hembras nidificantes | presencias | -0,30 → -0,27 | -0,16 → -0,16 | -0,14 → -0,11 | -0,22 → -0,08 | -0,12 → -0,32 | 0,16 → -0,16 | 0,03 → -0,15 | -0,09 → -0,11 | 0,77 → 0,88 |
| P5 | **Todos** | presencias | -0,10 → -0,08 | -0,08 → -0,07 | -0,10 → -0,08 | -0,11 → -0,10 | -0,06 → -0,04 | -0,07 → -0,04 | -0,07 → -0,05 | -0,08 → -0,06 | 0,78 → 0,78 |
| P5 | adultos | fondo | -0,36 → -0,31 | -0,32 → -0,28 | -0,31 → -0,27 | -0,37 → -0,29 | -0,31 → -0,22 | -0,30 → -0,22 | -0,27 → -0,18 | -0,34 → -0,20 | 0,80 → 0,81 |
| P5 | …de ellos, hembras nidificantes | fondo | -0,25 → -0,27 | -0,22 → -0,24 | -0,15 → -0,16 | -0,27 → -0,22 | -0,15 → -0,29 | -0,18 → -0,33 | -0,06 → -0,17 | -0,22 → -0,25 | 0,77 → 0,82 |
| P5 | **Todos** | fondo | -0,08 → -0,07 | -0,08 → -0,06 | -0,08 → -0,07 | -0,09 → -0,07 | -0,05 → -0,03 | -0,05 → -0,03 | -0,06 → -0,04 | -0,06 → -0,04 | 0,76 → 0,76 |
| P5t | adultos | presencias | -0,36 → -0,47 | -0,27 → -0,38 | -0,27 → -0,35 | -0,35 → -0,40 | -0,25 → -0,37 | -0,13 → -0,28 | -0,16 → -0,26 | -0,24 → -0,30 | 0,85 → 0,86 |
| P5t | …de ellos, hembras nidificantes | presencias | -0,07 → -0,13 | 0,03 → 0,01 | 0,02 → 0,01 | -0,03 → 0,06 | 0,16 → -0,11 | 0,31 → 0,03 | 0,24 → 0,01 | 0,21 → 0,14 | 0,76 → 0,82 |
| P5t | **Todos** | presencias | -0,12 → -0,11 | -0,10 → -0,10 | -0,12 → -0,11 | -0,14 → -0,13 | -0,07 → -0,05 | -0,08 → -0,06 | -0,07 → -0,06 | -0,09 → -0,07 | 0,79 → 0,79 |
| P5t | adultos | fondo | -0,25 → -0,32 | -0,26 → -0,33 | -0,20 → -0,28 | -0,26 → -0,31 | -0,15 → -0,23 | -0,15 → -0,24 | -0,11 → -0,20 | -0,18 → -0,22 | 0,80 → 0,82 |
| P5t | …de ellos, hembras nidificantes | fondo | -0,05 → -0,16 | -0,12 → -0,28 | 0,02 → -0,06 | -0,04 → -0,10 | 0,15 → -0,09 | 0,09 → -0,25 | 0,21 → -0,01 | 0,15 → -0,03 | 0,76 → 0,81 |
| P5t | **Todos** | fondo | -0,10 → -0,09 | -0,11 → -0,10 | -0,10 → -0,09 | -0,12 → -0,11 | -0,05 → -0,04 | -0,07 → -0,06 | -0,06 → -0,05 | -0,07 → -0,06 | 0,77 → 0,77 |

Resumen automático: cambian 54 de 90 filas de cuantiles; máximo |Δρ| = 0,34; filas donde la diferencia de medianas presencias − fondo cambia de signo (contando solo diferencias ≥ 5 % de la mediana del fondo con y sin): P5 …de ellos, hembras nidificantes profundidad (m).

## 5. Marca parada

Se buscan en todos los animal-días de P5 y P5t (dentro y fuera de la zona). **Decisión del 2026-10-15**: los días parados de Kika en P5t según la regla principal se quitan para formar el escenario principal **P5t_sp** (23 animal-días; 23 de ellos en la zona). Los demás episodios (Maria incluida) quedan marcados, pero **no** se quitan.

- **Regla de la petición** (desplazamiento diario < 1 km durante ≥ 5 días seguidos): **no marca ningún día** en ningún animal ni escenario. No es que no haya marcas quietas: un desplazamiento diario de 1 km está por debajo del error Argos de casi todas las clases (Hoenner et al. 2012: 3 0,51 km, 2 0,67 km, 1 1,02 km, 0 4,15 km, A 10,19 km, B 9,24 km), así que una marca quieta «salta» varios km al día solo por el error. Kika, la más clara, salta de 1 a 8 km al día estando quieta.
- **Regla principal (supuesto del autor, sin referencia)**: 5 animal-días seguidos (que abarcan como mucho 6 días de calendario) con **todas** las posiciones a ≤ 5 km de su posición mediana. 5 km es del orden del error de la clase 0, la más frecuente. Se marcan todos los días de cualquier ventana que cumpla.
- Una tortuga viva que se queda en una zona pequeña (alimentación bentónica, o una nidificante entre puestas) también cumple la regla. Esto marca **candidatos**, no marcas paradas seguras.

Días marcados por animal (solo animales con algún día marcado):

| Regla | Escenario | Animales | Días | Animales (días) |
|---|---|---:|---:|---|
| principal (K=5, R=5 km) | P5 | 4 | 20 | `Castello_PTT_44324` 5, `Kika_SPOT_66604` 5, `Luna_SPLASH_164928` 5, `Maria_SPOT_60623` 5 |
| principal (K=5, R=5 km) | P5t | 4 | 38 | `Kika_SPOT_66604` 23, `Castello_PTT_44324` 5, `Luna_SPLASH_164928` 5, `Maria_SPOT_60623` 5 |
| K=5, R=10 km | P5 | 15 | 126 | `Vinaros_PTT_34231` 21, `Denia_PTT_160302` 20, `Kika_SPOT_66604` 14, `Ana_SPOT_36422` 11, `Gandia_PTT_44325` 7, `Luna_SPLASH_164928` 7, `Cuqui_SPOT_64583` 6, `Ali_SPOT_60624` 5, `Castello_PTT_44324` 5, `Murcia_SPOT_66605` 5, `Maria_SPOT_60623` 5, `NuevaVicenta_SPOT_45951` 5, `SantaPola_PTT_163095` 5, `Seis_PTT_163910` 5, `Vendetta_PTT_163089` 5 |
| K=5, R=10 km | P5t | 15 | 152 | `Kika_SPOT_66604` 40, `Vinaros_PTT_34231` 21, `Denia_PTT_160302` 20, `Ana_SPOT_36422` 11, `Gandia_PTT_44325` 7, `Luna_SPLASH_164928` 7, `Cuqui_SPOT_64583` 6, `Ali_SPOT_60624` 5, `Castello_PTT_44324` 5, `Murcia_SPOT_66605` 5, `Maria_SPOT_60623` 5, `NuevaVicenta_SPOT_45951` 5, `SantaPola_PTT_163095` 5, `Seis_PTT_163910` 5, `Vendetta_PTT_163089` 5 |
| K=7, R=10 km | P5 | 4 | 33 | `Kika_SPOT_66604` 12, `Denia_PTT_160302` 7, `Gandia_PTT_44325` 7, `Luna_SPLASH_164928` 7 |
| K=7, R=10 km | P5t | 4 | 54 | `Kika_SPOT_66604` 33, `Denia_PTT_160302` 7, `Gandia_PTT_44325` 7, `Luna_SPLASH_164928` 7 |
| K=10, R=10 km | P5 | 1 | 11 | `Kika_SPOT_66604` 11 |
| K=10, R=10 km | P5t | 1 | 32 | `Kika_SPOT_66604` 32 |
| petición (< 1 km diario × 5) | P5 | 0 | 0 | ninguno |
| petición (< 1 km diario × 5) | P5t | 0 | 0 | ninguno |

Episodios de la regla principal en P5t (rachas de días marcados):

| Animal | Grupo | Inicio | Fin | Días | Radio máx. (km) | Clases | Dist. costa mediana (km) | Prof. mediana (m) | Días en la zona | Fin de seguimiento | Días tras el corte de P5 |
|---|---|---|---|---:|---:|---|---:|---:|---:|---|---:|
| `Castello_PTT_44324` | crías | 2018-05-19 | 2018-05-25 | 5 | 4,4 | 1: 2, 0: 3 | 85,6 | 12 | 0 | 2018-07-10 | 0 |
| `Kika_SPOT_66604` | juveniles | 2018-12-01 | 2018-12-05 | 5 | 4,1 | 3: 2, 2: 1, 1: 1, 0: 1 | 0,9 | 15 | 5 | 2018-12-11 | 0 |
| `Kika_SPOT_66604` | juveniles | 2018-12-22 | 2018-12-27 | 5 | 1,8 | 2: 4, 1: 1 | 0,3 | 4 | 5 | 2018-12-11 | 5 |
| `Kika_SPOT_66604` | juveniles | 2018-12-31 | 2019-01-14 | 13 | 5,9 | 2: 2, 1: 3, 0: 4, A: 1, B: 3 | 0,8 | 56 | 13 | 2018-12-11 | 13 |
| `Luna_SPLASH_164928` | adultos | 2016-10-28 | 2016-11-01 | 5 | 4,9 | 3: 5 | 52,3 | 735 | 5 | 2016-12-02 | 0 |
| `Maria_SPOT_60623` | adultos | 2018-07-11 | 2018-07-15 | 5 | 0,5 | 3: 4, 1: 1 | 0,6 | 4 | 5 | 2018-07-16 | 0 |

Comparación con el fin de seguimiento (suelta + `track_duration`; corte de P5 = ese fin + 3 días), en P5t. Animales con días tras el corte o con días marcados por la regla principal. «Desp. tras el corte» = mediana del desplazamiento diario entre días consecutivos posteriores al corte; «clases 3/2/1» = proporción de esos días con clase buena.

| Animal | Grupo | Fin de seguimiento | Último día P5t | Días tras el corte | Días parados | …antes del fin | …tras el corte | Desp. tras el corte (km) | Clases 3/2/1 tras el corte |
|---|---|---|---|---:|---:|---:|---:|---:|---:|
| `Yaiza_SPOT_33052` | adultos | 2018-09-22 | 2019-01-03 | 46 | 0 | 0 | 0 | 22,7 (36 pares) | 70 % |
| `Kika_SPOT_66604` | juveniles | 2018-12-11 | 2019-01-14 | 25 | 23 | 5 | 18 | 2,9 (21 pares) | 52 % |
| `NuevaVicenta_SPOT_45951` | juveniles | 2018-02-14 | 2018-03-14 | 24 | 0 | 0 | 0 | 9,3 (23 pares) | 100 % |
| `Vistamar_SPOT_45950` | juveniles | 2018-02-14 | 2018-03-21 | 21 | 0 | 0 | 0 | 23,1 (14 pares) | 71 % |
| `Ana_SPOT_36422` | adultos | 2018-09-25 | 2018-11-15 | 11 | 0 | 0 | 0 | 11,7 (4 pares) | 55 % |
| `Borriana_PTT_163093` | crías | 2018-07-07 | 2018-07-23 | 7 | 0 | 0 | 0 | 30,9 (5 pares) | 14 % |
| `Castello_PTT_44324` | crías | 2018-07-10 | 2018-08-03 | 3 | 5 | 5 | 0 | — | 33 % |
| `Princess_SPOT_45952` | juveniles | 2018-01-31 | 2018-02-06 | 3 | 0 | 0 | 0 | 10,0 (3 pares) | 33 % |
| `Luna_SPLASH_164928` | adultos | 2016-12-02 | 2016-12-06 | 1 | 5 | 5 | 0 | — | 100 % |
| `Maria_SPOT_60623` | adultos | 2018-07-16 | 2018-07-15 | 0 | 5 | 5 | 0 | — | — |

Lectura (automática a partir de las tablas):

- **Kika**: 23 días marcados, 18 de ellos tras el corte de P5, pero la parada empieza **antes** del fin de seguimiento (2018-12-11): 5 días marcados antes. Todos sus episodios están junto a la costa mediterránea de Marruecos (distancia mediana a la costa 0,3–0,9 km; profundidad mediana 4–56 m). El corte de P5 quita la mayor parte de la parada, pero no toda: P5 conserva el principio.
- **Yaiza, NuevaVicenta, Vistamar, Ana**: tienen ≥ 10 días tras el corte y ninguno marcado como parado. Se siguen moviendo (desplazamiento diario mediano 22,7 km, 9,3 km, 23,1 km, 11,7 km) con bastantes clases buenas. Para ellos, el fin de seguimiento **no** coincide con que la marca deje de moverse: o la duración publicada es un recorte deliberado o es un error. Es lo que hay que preguntar a los autores del marcaje.
- Los demás episodios (Castello 5 días, Luna 5 días, Maria 5 días) son cortos, caen dentro del seguimiento y pueden ser estancias reales.

## 6. Presencias en celdas de tierra

Animal-días únicos (P5 ∪ P5t, en la zona) cuya celda de la batimetría es tierra (cota ≥ 0): **26** de 2.428. Son los de la tabla del punto 1 (16 en P5, 26 en P5t), sin contar dos veces los que están en los dos escenarios.

| Animal | Grupo | Fecha | Clase | Lat | Lon | Dist. costa (km) | Cota de la celda (m) | Escenarios |
|---|---|---|---|---:|---:|---:|---:|---|
| `Gandia_PTT_44325` | crías | 2017-12-04 | B | 39,9830 | 3,8440 | 1,10 | 20 | P5 y P5t y P5t_sp |
| `Kika_SPOT_66604` | juveniles | 2018-11-24 | 1 | 36,8521 | -2,0005 | 0,23 | 46 | P5 y P5t y P5t_sp |
| `Kika_SPOT_66604` | juveniles | 2018-12-02 | 3 | 35,2075 | -3,5042 | 0,23 | 3 | P5 y P5t |
| `Kika_SPOT_66604` | juveniles | 2018-12-06 | B | 35,2419 | -3,6277 | 0,67 | 121 | P5 y P5t y P5t_sp |
| `Kika_SPOT_66604` | juveniles | 2018-12-09 | 2 | 35,2612 | -3,6463 | 0,17 | 2 | P5 y P5t y P5t_sp |
| `Kika_SPOT_66604` | juveniles | 2018-12-11 | 1 | 35,2851 | -3,6830 | 0,16 | 27 | P5 y P5t y P5t_sp |
| `Kika_SPOT_66604` | juveniles | 2018-12-24 | 1 | 35,2497 | -3,9234 | 0,47 | 2 | P5t |
| `Kika_SPOT_66604` | juveniles | 2018-12-25 | 2 | 35,2389 | -3,9193 | 0,09 | 0 | P5t |
| `Kika_SPOT_66604` | juveniles | 2018-12-26 | 2 | 35,2323 | -3,9181 | 0,13 | 11 | P5t |
| `Kika_SPOT_66604` | juveniles | 2018-12-28 | A | 35,2256 | -4,0076 | 1,10 | 196 | P5t y P5t_sp |
| `Kika_SPOT_66604` | juveniles | 2019-01-01 | 0 | 35,2329 | -3,9641 | 1,28 | 225 | P5t |
| `Kika_SPOT_66604` | juveniles | 2019-01-04 | 0 | 35,2473 | -3,9557 | 0,43 | 57 | P5t |
| `Kika_SPOT_66604` | juveniles | 2019-01-08 | B | 35,2528 | -3,9397 | 0,84 | 76 | P5t |
| `Kika_SPOT_66604` | juveniles | 2019-01-09 | A | 35,2430 | -3,9331 | 1,25 | 77 | P5t |
| `Kika_SPOT_66604` | juveniles | 2019-01-14 | 2 | 35,2612 | -3,9291 | 0,42 | 84 | P5t |
| `Luna_SPLASH_164928` | adultos | 2016-11-13 | B | 35,3320 | -2,9810 | 1,54 | 215 | P5 y P5t y P5t_sp |
| `Murcia_SPOT_66605` | adultos | 2019-01-04 | 3 | 35,0746 | -2,0417 | 0,27 | 39 | P5 y P5t y P5t_sp |
| `Princess_SPOT_45952` | juveniles | 2017-12-15 | 1 | 38,8079 | 0,1661 | 0,95 | 178 | P5 y P5t y P5t_sp |
| `Princess_SPOT_45952` | juveniles | 2018-02-02 | 1 | 36,4396 | -5,1057 | 0,05 | 4 | P5 y P5t y P5t_sp |
| `Rabiosa_PTT_160302` | crías | 2016-08-11 | A | 36,7180 | -2,8570 | 1,08 | 59 | P5 y P5t y P5t_sp |
| `SantaPola_PTT_163095` | crías | 2018-02-15 | 0 | 37,2020 | 10,1790 | 0,95 | 75 | P5 y P5t y P5t_sp |
| `SantaPola_PTT_163095` | crías | 2018-02-24 | 2 | 37,0730 | 11,0180 | 0,07 | 9 | P5 y P5t y P5t_sp |
| `Vinaros_PTT_34231` | crías | 2017-11-02 | A | 38,9940 | -0,1660 | 0,95 | 8 | P5 y P5t y P5t_sp |
| `Yaiza_SPOT_33052` | adultos | 2018-07-06 | 3 | 36,5544 | 1,7151 | 0,21 | 11 | P5 y P5t y P5t_sp |
| `Yaiza_SPOT_33052` | adultos | 2018-07-07 | 3 | 36,5746 | 1,8953 | 0,23 | 3 | P5 y P5t y P5t_sp |
| `Yaiza_SPOT_33052` | adultos | 2018-12-06 | 3 | 37,0822 | 7,3937 | 0,11 | 6 | P5t y P5t_sp |

Por clase Argos:

| Clase | Error (km, Hoenner 2012) | En tierra | % de las de tierra | Todas | % de todas | % de la clase que cae en tierra |
|---|---:|---:|---:|---:|---:|---:|
| 3 | 0,51 | 5 | 19,2 % | 385 | 15,9 % | 1,3 % |
| 2 | 0,67 | 5 | 19,2 % | 184 | 7,6 % | 2,7 % |
| 1 | 1,02 | 5 | 19,2 % | 286 | 11,8 % | 1,7 % |
| 0 | 4,15 | 3 | 11,5 % | 818 | 33,7 % | 0,4 % |
| A | 10,19 | 4 | 15,4 % | 281 | 11,6 % | 1,4 % |
| B | 9,24 | 4 | 15,4 % | 448 | 18,5 % | 0,9 % |
| sin clase | — | 0 | 0,0 % | 26 | 1,1 % | 0,0 % |

**No se concentran en una clase mala**: el 58 % de las de tierra son de clase 3/2/1, frente al 35 % del total. Todas están a ≤ 1,5 km de la costa, y 14 de las 26 son de Kika en su parada pegada a la costa. Encaja más con posiciones costeras reales y una malla de ~460 m (más el error Argos, incluso el de clase 3) que con posiciones malas. La cota alta de algunas celdas (hasta 225 m) se explica por costas abruptas: una celda de ~460 m pegada a la costa ya puede estar a decenas o cientos de metros de altura. Como la profundidad queda NaN, estas presencias salen de cualquier modelo con profundidad; con distancia a costa se quedan.

## 7. Colinealidad: clorofila, profundidad y distancia a costa

Variables: log10 chl (variante a o c), **log10 profundidad** y distancia a costa (km). Se calculan sobre presencias + fondo `p95_n10` juntos, que es la matriz de diseño de un modelo usado-frente-a-disponible. Las filas sin profundidad (celdas de tierra) o sin clorofila quedan fuera. Sin p-valores.

- **Global**: correlación tal cual.
- **Intra**: tras restar la media de cada animal-día (presencia + sus 10 puntos de fondo). Es la variación que usa una logística condicional emparejada por animal-día, así que es la que importa para el diseño del punto 8.
- VIF = diagonal de la inversa de la matriz de correlación de Pearson. Con dos predictores, VIF = 1 / (1 − r²), igual para los dos. La columna de tres predictores da chl / prof. / costa.
- «adultos no nidificantes» son solo 2 animales (Luna y Murcia); «adultos (los 6)» incluye a las 4 nidificantes.

Celdas de correlación: r de Pearson (ρ de Spearman).

### P5t_sp

| Grupo | chl | n pres. / fondo | Animales | chl–prof. | chl–costa | prof.–costa | VIF chl+prof. | VIF chl+costa | VIF chl/prof./costa | Intra chl–prof. | Intra chl–costa | Intra prof.–costa | Intra VIF chl/prof./costa |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| juveniles | (a) | 617 / 6.229 | 11 | -0,34 (-0,14) | -0,36 (-0,37) | 0,61 (0,76) | 1,13 | 1,15 | 1,18 / 1,64 / 1,67 | -0,52 (-0,40) | -0,34 (-0,33) | 0,48 (0,55) | 1,39 / 1,60 / 1,31 |
| juveniles | (c) | 617 / 6.229 | 11 | -0,32 (-0,13) | -0,35 (-0,36) | 0,61 (0,76) | 1,11 | 1,14 | 1,16 / 1,63 / 1,67 | -0,48 (-0,35) | -0,31 (-0,30) | 0,48 (0,55) | 1,31 / 1,54 / 1,31 |
| adultos (los 6) | (a) | 321 / 3.243 | 6 | -0,23 (-0,16) | -0,21 (-0,26) | 0,70 (0,81) | 1,05 | 1,05 | 1,06 / 1,96 / 1,95 | -0,43 (-0,29) | -0,22 (-0,19) | 0,60 (0,65) | 1,24 / 1,85 / 1,58 |
| adultos (los 6) | (c) | 321 / 3.254 | 6 | -0,22 (-0,12) | -0,18 (-0,21) | 0,69 (0,81) | 1,05 | 1,03 | 1,05 / 1,97 / 1,93 | -0,40 (-0,26) | -0,18 (-0,16) | 0,60 (0,65) | 1,20 / 1,82 / 1,58 |
| adultos no nidificantes | (a) | 106 / 1.076 | 2 | 0,03 (0,08) | -0,04 (-0,04) | 0,73 (0,77) | 1,00 | 1,00 | 1,01 / 2,18 / 2,18 | -0,41 (-0,31) | -0,22 (-0,20) | 0,72 (0,77) | 1,21 / 2,41 / 2,12 |
| adultos no nidificantes | (c) | 106 / 1.076 | 2 | 0,00 (0,04) | -0,05 (-0,06) | 0,73 (0,77) | 1,00 | 1,00 | 1,01 / 2,17 / 2,18 | -0,37 (-0,28) | -0,21 (-0,20) | 0,72 (0,77) | 1,17 / 2,34 / 2,11 |
| hembras nidificantes | (a) | 215 / 2.167 | 4 | -0,12 (0,15) | 0,03 (-0,05) | 0,65 (0,76) | 1,01 | 1,00 | 1,04 / 1,80 / 1,78 | -0,49 (-0,28) | -0,26 (-0,19) | 0,56 (0,59) | 1,31 / 1,77 / 1,45 |
| hembras nidificantes | (c) | 215 / 2.178 | 4 | -0,10 (0,21) | 0,09 (0,02) | 0,65 (0,76) | 1,01 | 1,01 | 1,06 / 1,82 / 1,81 | -0,45 (-0,24) | -0,18 (-0,13) | 0,56 (0,59) | 1,26 / 1,77 / 1,46 |
| crías (referencia) | (a) | 1.447 / 14.492 | 17 | -0,08 (0,04) | 0,08 (0,10) | 0,63 (0,74) | 1,01 | 1,01 | 1,04 / 1,69 / 1,69 | -0,37 (-0,27) | -0,28 (-0,24) | 0,57 (0,62) | 1,17 / 1,60 / 1,50 |
| crías (referencia) | (c) | 1.450 / 14.520 | 17 | -0,10 (0,01) | 0,06 (0,08) | 0,63 (0,74) | 1,01 | 1,00 | 1,04 / 1,70 / 1,69 | -0,33 (-0,22) | -0,23 (-0,18) | 0,57 (0,62) | 1,13 / 1,59 / 1,49 |

### P5

| Grupo | chl | n pres. / fondo | Animales | chl–prof. | chl–costa | prof.–costa | VIF chl+prof. | VIF chl+costa | VIF chl/prof./costa | Intra chl–prof. | Intra chl–costa | Intra prof.–costa | Intra VIF chl/prof./costa |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| juveniles | (a) | 589 / 5.943 | 11 | -0,35 (-0,16) | -0,36 (-0,37) | 0,61 (0,75) | 1,14 | 1,15 | 1,19 / 1,64 / 1,66 | -0,51 (-0,42) | -0,37 (-0,37) | 0,48 (0,55) | 1,39 / 1,57 / 1,34 |
| juveniles | (c) | 589 / 5.943 | 11 | -0,32 (-0,14) | -0,34 (-0,34) | 0,61 (0,75) | 1,12 | 1,13 | 1,16 / 1,63 / 1,66 | -0,46 (-0,35) | -0,32 (-0,30) | 0,48 (0,55) | 1,29 / 1,51 / 1,33 |
| adultos (los 6) | (a) | 261 / 2.641 | 6 | -0,27 (-0,32) | -0,33 (-0,37) | 0,73 (0,81) | 1,08 | 1,12 | 1,13 / 2,13 / 2,22 | -0,41 (-0,32) | -0,20 (-0,21) | 0,66 (0,70) | 1,21 / 2,06 / 1,79 |
| adultos (los 6) | (c) | 261 / 2.644 | 6 | -0,26 (-0,27) | -0,31 (-0,32) | 0,73 (0,81) | 1,07 | 1,11 | 1,11 / 2,13 / 2,20 | -0,37 (-0,27) | -0,18 (-0,18) | 0,66 (0,70) | 1,17 / 2,00 / 1,78 |
| adultos no nidificantes | (a) | 105 / 1.069 | 2 | 0,04 (0,08) | -0,01 (0,00) | 0,74 (0,76) | 1,00 | 1,00 | 1,00 / 2,19 / 2,19 | -0,36 (-0,29) | -0,17 (-0,17) | 0,71 (0,75) | 1,17 / 2,29 / 2,05 |
| adultos no nidificantes | (c) | 105 / 1.069 | 2 | 0,01 (0,04) | -0,03 (-0,02) | 0,74 (0,76) | 1,00 | 1,00 | 1,00 / 2,19 / 2,19 | -0,31 (-0,24) | -0,16 (-0,16) | 0,71 (0,75) | 1,12 / 2,19 / 2,03 |
| hembras nidificantes | (a) | 156 / 1.572 | 4 | -0,46 (-0,15) | -0,30 (-0,25) | 0,71 (0,77) | 1,27 | 1,10 | 1,28 / 2,33 / 2,00 | -0,53 (-0,34) | -0,29 (-0,26) | 0,64 (0,68) | 1,40 / 2,17 / 1,70 |
| hembras nidificantes | (c) | 156 / 1.575 | 4 | -0,38 (-0,06) | -0,21 (-0,14) | 0,71 (0,77) | 1,17 | 1,05 | 1,18 / 2,24 / 2,01 | -0,50 (-0,30) | -0,25 (-0,20) | 0,64 (0,68) | 1,35 / 2,15 / 1,71 |
| crías (referencia) | (a) | 1.447 / 14.504 | 17 | -0,09 (0,03) | 0,09 (0,10) | 0,63 (0,74) | 1,01 | 1,01 | 1,04 / 1,70 / 1,70 | -0,36 (-0,25) | -0,26 (-0,23) | 0,57 (0,62) | 1,15 / 1,60 / 1,50 |
| crías (referencia) | (c) | 1.450 / 14.523 | 17 | -0,11 (0,00) | 0,06 (0,07) | 0,63 (0,74) | 1,01 | 1,00 | 1,04 / 1,71 / 1,70 | -0,32 (-0,21) | -0,23 (-0,18) | 0,57 (0,62) | 1,12 / 1,57 / 1,49 |

### P5t

| Grupo | chl | n pres. / fondo | Animales | chl–prof. | chl–costa | prof.–costa | VIF chl+prof. | VIF chl+costa | VIF chl/prof./costa | Intra chl–prof. | Intra chl–costa | Intra prof.–costa | Intra VIF chl/prof./costa |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| juveniles | (a) | 631 / 6.459 | 11 | -0,37 (-0,20) | -0,38 (-0,41) | 0,63 (0,77) | 1,16 | 1,17 | 1,22 / 1,70 / 1,72 | -0,53 (-0,42) | -0,35 (-0,34) | 0,48 (0,56) | 1,42 / 1,62 / 1,32 |
| juveniles | (c) | 631 / 6.459 | 11 | -0,35 (-0,18) | -0,37 (-0,39) | 0,63 (0,77) | 1,14 | 1,16 | 1,20 / 1,69 / 1,72 | -0,49 (-0,37) | -0,32 (-0,31) | 0,48 (0,56) | 1,32 / 1,55 / 1,31 |
| adultos (los 6) | (a) | 321 / 3.243 | 6 | -0,23 (-0,16) | -0,21 (-0,26) | 0,70 (0,81) | 1,05 | 1,05 | 1,06 / 1,96 / 1,95 | -0,43 (-0,29) | -0,22 (-0,19) | 0,60 (0,65) | 1,24 / 1,85 / 1,58 |
| adultos (los 6) | (c) | 321 / 3.254 | 6 | -0,22 (-0,12) | -0,18 (-0,21) | 0,69 (0,81) | 1,05 | 1,03 | 1,05 / 1,97 / 1,93 | -0,40 (-0,26) | -0,18 (-0,16) | 0,60 (0,65) | 1,20 / 1,82 / 1,58 |
| adultos no nidificantes | (a) | 106 / 1.076 | 2 | 0,03 (0,08) | -0,04 (-0,04) | 0,73 (0,77) | 1,00 | 1,00 | 1,01 / 2,18 / 2,18 | -0,41 (-0,31) | -0,22 (-0,20) | 0,72 (0,77) | 1,21 / 2,41 / 2,12 |
| adultos no nidificantes | (c) | 106 / 1.076 | 2 | 0,00 (0,04) | -0,05 (-0,06) | 0,73 (0,77) | 1,00 | 1,00 | 1,01 / 2,17 / 2,18 | -0,37 (-0,28) | -0,21 (-0,20) | 0,72 (0,77) | 1,17 / 2,34 / 2,11 |
| hembras nidificantes | (a) | 215 / 2.167 | 4 | -0,12 (0,15) | 0,03 (-0,05) | 0,65 (0,76) | 1,01 | 1,00 | 1,04 / 1,80 / 1,78 | -0,49 (-0,28) | -0,26 (-0,19) | 0,56 (0,59) | 1,31 / 1,77 / 1,45 |
| hembras nidificantes | (c) | 215 / 2.178 | 4 | -0,10 (0,21) | 0,09 (0,02) | 0,65 (0,76) | 1,01 | 1,01 | 1,06 / 1,82 / 1,81 | -0,45 (-0,24) | -0,18 (-0,13) | 0,56 (0,59) | 1,26 / 1,77 / 1,46 |
| crías (referencia) | (a) | 1.447 / 14.492 | 17 | -0,08 (0,04) | 0,08 (0,10) | 0,63 (0,74) | 1,01 | 1,01 | 1,04 / 1,69 / 1,69 | -0,37 (-0,27) | -0,28 (-0,24) | 0,57 (0,62) | 1,17 / 1,60 / 1,50 |
| crías (referencia) | (c) | 1.450 / 14.520 | 17 | -0,10 (0,01) | 0,06 (0,08) | 0,63 (0,74) | 1,01 | 1,00 | 1,04 / 1,70 / 1,69 | -0,33 (-0,22) | -0,23 (-0,18) | 0,57 (0,62) | 1,13 / 1,59 / 1,49 |

Lectura: el VIF más alto en juveniles, adultos y nidificantes es 2,33, lejos de los umbrales habituales (5 o 10). **No hay colinealidad que impida estimar.** Pero dentro de cada animal-día, clorofila y profundidad van a r ≈ -0,53 a -0,37: el coeficiente de la clorofila **cambiará** al meter la profundidad, y eso es justo la confusión que hay que controlar. Profundidad y costa van a r ≈ 0,61–0,73 (global): describen el mismo gradiente costa-mar abierto, y por eso conviene una u otra, no las dos. Las variantes (a) y (c) dan prácticamente lo mismo.

## 8. Propuesta de diseño del modelo (sin ajustar)

Es una **propuesta**: aquí no se ajusta nada y las decisiones quedan abiertas. Lo que no sale de los datos de este informe es **supuesto del autor**; la referencia metodológica que se cita no se ha abierto en esta sesión y va marcada **[verificar]**.

**Decisiones tomadas el 2026-10-15** (el resto de esta sección es la propuesta original, que se deja como estaba):

- Escenario principal **P5t_sp**; P5 y P5t, sensibilidad.
- Modelo principal **solo de juveniles**. Adultos y nidificantes, descriptivos; crías, descriptivas (deriva desde el centro de recuperación).
- Predictores: log10 chl (a) + log10 profundidad. Referencia: solo clorofila. Alternativa: distancia a costa en lugar de la profundidad.
- Herramienta: R con `glmmTMB` (método de Muff et al. 2020 **[verificar]**), con un clogit por animal combinado en dos pasos como contraste e intervalos por *bootstrap* de animales. Resultados en `docs/informes/modelo.md` (`src/modelo/`).
- Las sensibilidades quedan para después de revisar el modelo principal.

### Respuesta y estructura

- **Respuesta**: uso (1 = presencia, el animal-día; 0 = punto de fondo disponible), en el diseño emparejado de `clorofila.py`: cada presencia con sus 10 puntos de fondo de la misma fecha dentro de su zona alcanzable.
- **Modelo principal propuesto: logística condicional** con estrato = animal-día, que respeta el emparejamiento (compara cada presencia solo con lo que tenía disponible ese día). Para meter el animal: ajustarla como Poisson con un intercepto por estrato de varianza fija muy grande y **pendientes aleatorias por animal** para cada predictor (Muff, Signer y Fieberg 2020, *J Anim Ecol* **[verificar]**). Herramienta posible: `glmmTMB` en R; en Python no hay un equivalente directo (habría que ir a un modelo bayesiano, p. ej. PyMC). Hay que decidirlo.
- **Sobre «efecto aleatorio del animal»**: en este diseño, un **intercepto** aleatorio del animal no aporta nada, porque cada animal-día tiene siempre 1 presencia y 10 fondos y el intercepto lo absorbe el estrato. El animal entra por las **pendientes** aleatorias (cuánto varía la selección de cada animal). Una logística mixta corriente (intercepto aleatorio, sin estratos) se puede ajustar como comparación, pero tira el emparejamiento por fecha y zona.
- Predictores estandarizados (media 0, desviación 1) dentro de los datos de cada modelo, para comparar coeficientes.

### Predictores

- **Principal**: log10 chl (a) + log10 profundidad.
- **Alternativa**: log10 chl (a) + distancia a costa (en lugar de la profundidad, no a la vez: r 0,6–0,75; ver punto 7). Conserva las presencias en celdas de tierra.
- **Solo clorofila**, como referencia: la diferencia de su coeficiente con el del principal mide cuánto se llevaba la profundidad (la confusión). Es descriptivo, no un contraste.
- Sin interacciones ni términos cuadráticos en el principal (hay pocos animales). La profundidad es bimodal (plataforma frente a llanura abisal de ~2.700 m): conviene revisar los residuos por tramos de profundidad antes de fiarse de una relación lineal en log10.

### Estadios

- **Juveniles** (11 animales, 624 animal-días en P5t_sp): **modelo principal**.
- **Adultos**: son 6 animales (326 días), y 4 de ellos son las nidificantes. Si las nidificantes quedan descriptivas, al modelo de adultos le quedan **2 animales** (108 días: Luna y Murcia). Con 2 animales no se puede estimar una varianza entre animales: eso ya no es un modelo mixto. Opciones: (i) adultos con los 6 juntos como modelo **secundario**, con la nidificación como covariable o sin ella, y avisando de que Yaiza pesa mucho; (ii) adultos solo descriptivos, igual que las nidificantes. **Recomiendo (ii) o, como mucho, (i) marcado como exploratorio.**
- **Crías** (17 animales, 1.455 días): **descriptivas**. Son crías de un centro de recuperación, parece que van a la deriva y su usado ≈ disponible es casi exacto (punto 2). Opcional: ajustarlas igual como **control negativo**. Si el modelo «encuentra» selección fuerte en ellas, sospechar del diseño.
- **Hembras nidificantes**: **descriptivas** (4 animales, y su resultado depende de Yaiza; punto 4).

### Sensibilidades (cada una cambiando una sola cosa respecto al principal)

1. **P5 frente a P5t.** Y, como tercera opción, **P5t sin los días marcados como parada** (punto 5), porque el corte de P5 quita días en los que Yaiza, Vistamar, NuevaVicenta y Ana se movían y deja el principio de la parada de Kika.
2. **Sin Yaiza** (solo afecta a adultos y nidificantes; en juveniles no cambia nada).
3. **Radio p90 / p99** (`p90_n10`, `p99_n10`) y **puntos por animal-día n5 / n20** (`p95_n5`, `p95_n20`).
4. **Clorofila (a) frente a (c).** La (b) tiene la mitad de huecos por nubes y la (d) pierde presencias costeras (punto 2), así que no las propongo para el modelo.
5. **Profundidad frente a distancia a costa** (la alternativa de arriba).
6. **Solo clases 3/2/1**: el error de A/B (~10 km) es mucho mayor que el píxel de clorofila (~1 km) y la malla de profundidad (~460 m). Si el efecto crece al quitar las clases malas, el error de medida lo estaba diluyendo.
7. **Dejando fuera un animal cada vez** en juveniles: 5 de 11 juveniles reúnen el 70 % de los días (punto 3).

### Qué me parece frágil

1. **Pocos animales.** 11 juveniles para estimar la varianza de las pendientes, y 5 de ellos pesan casi tres cuartos. En adultos, 6 (o 2). Los intervalos de los efectos aleatorios van a ser anchos o inestables, y el modelo puede no converger con pendientes aleatorias para los dos predictores.
2. **Usado ≈ disponible a esta escala.** Con un radio de 57–69 km, las medianas de presencias y fondo casi coinciden (punto 2). Es de esperar que los efectos sean pequeños y que dependan del radio. p90/p99 solo explora un rango estrecho; si hay un efecto, puede estar a otra escala (más fina, o de zona entera).
3. **Confusión, no colinealidad.** Los VIF son bajos (< 2,5), pero clorofila y profundidad van a r ≈ −0,5 dentro de cada animal-día en juveniles y adultos. El coeficiente de la clorofila depende de si entra la profundidad, y la interpretación cambia: «clorofila a igual profundidad» no es lo mismo que «clorofila».
4. **Error de medida.** El error Argos (A/B ~10 km, 0 ~4 km) es mayor que la escala de las covariables. Lleva los coeficientes hacia cero, sobre todo cerca de la costa, donde clorofila y profundidad cambian rápido.
5. **Autocorrelación temporal dentro del animal.** Los días consecutivos de un animal no son independientes. Las pendientes aleatorias recogen las diferencias entre animales, no la autocorrelación dentro de cada uno. Los intervalos del modelo saldrán demasiado estrechos; propondría intervalos por *bootstrap* remuestreando animales enteros.
6. **El fin de seguimiento.** Ni P5 ni P5t están limpios: P5 quita trayectorias que parecen reales y P5t mete la parada de Kika. Hasta que lo confirmen los autores del marcaje, cualquier conclusión que dependa de P5 frente a P5t es débil.
7. **Diseño de origen.** Todo sale de un solo proyecto de marcado y las crías de un centro de recuperación. Lo que se concluya vale para estos animales, no para la población del Mediterráneo occidental.

## 9. Salidas

- `DATOS_DIR/processed/exploratorio/presencias_entorno.parquet`: presencias en la zona (P5t_sp, P5, P5t) con clorofila, `prof_m` y `dist_costa_km`.
- `DATOS_DIR/processed/exploratorio/fondo_entorno.parquet`: **todos** los conjuntos de fondo con las mismas columnas.
- `DATOS_DIR/processed/exploratorio/por_animal.csv`, `resumen.csv`, `spearman.csv` (y `_sin_discrepantes`).
- `DATOS_DIR/processed/exploratorio/animal_dias_parada.parquet`: todos los animal-días de P5 y P5t (dentro y fuera de la zona) con las marcas de parada de cada regla, `fin_hoja`, `corte_P5`, `tras_fin_hoja` y `tras_corte_P5`.
- `DATOS_DIR/processed/exploratorio/episodios_parada.csv`, `fin_seguimiento.csv`, `presencias_en_tierra.csv`, `colinealidad.csv`.
- `figures/exploratorio/`: figuras de este informe.
