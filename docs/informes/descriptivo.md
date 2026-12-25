# Descriptivo de crías, adultos y hembras nidificantes

Generado por `src/telemetria/descriptivo.py`. **No se edita a mano.**

Solo descripción: recuentos, medianas, percentiles (P25–P75), cuotas y mapas. **No hay modelos, contrastes ni p-valores**: estos grupos no entran en el modelo de selección (`docs/informes/modelo.md`, solo juveniles) porque son pocos animales o, en las crías, porque no hay selección que estimar (ver 1).

Escenario principal **P5t_sp**, con P5 y P5t al lado. Fuera de los juveniles P5t_sp y P5t son idénticos (solo se quitan días parados de Kika, que es juvenil; comprobado al cargar). P5 recorta cada animal en el fin de seguimiento (suelta + `track_duration` del DwC-A publicado) + 3 días.

Cómo leer las tablas:
- Clorofila (variante a: L3, media de 9 días en 5 km), profundidad y distancia a costa salen de `docs/informes/exploratorio.md` y **solo existen para los animal-días dentro de la zona de estudio** (Mediterráneo occidental). Los días fuera de la zona cuentan aparte.
- Profundidad: sin dato en las presencias que caen en celdas de tierra de la malla de ~460 m (animales muy costeros); la mediana es la de los valores válidos.
- Desplazamiento diario: distancia entre animal-días de días consecutivos, con **todos** los días del escenario (dentro y fuera de la zona).
- «Animales > 10 % de los días»: los que suman más del 10 % de los animal-días en la zona del grupo.
- Mediana (P25–P75) en todas las columnas de variables.

## Resumen por grupo

| Grupo | Escenario | Animales | Animal-días en la zona | Fuera de la zona | Chl (a), mg m⁻³ | Profundidad, m | Distancia a costa, km | Desplazamiento diario, km | Animales > 10 % de los días |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| Crías | **P5t_sp** | 17 | 1.455 | 665 | 0,107 (0,077–0,200) | 1.317 (523–2.551) | 46,0 (23,0–73,3) | 19,1 (10,9–30,4) | Denia 17 %, Vinaros 15 % |
|  | P5 | 17 | 1.455 | 654 | 0,107 (0,077–0,200) | 1.317 (523–2.551) | 46,0 (23,0–73,3) | 19,1 (10,9–30,4) | Denia 17 %, Vinaros 15 % |
|  | P5t | 17 | 1.455 | 665 | 0,107 (0,077–0,200) | 1.317 (523–2.551) | 46,0 (23,0–73,3) | 19,1 (10,9–30,4) | Denia 17 %, Vinaros 15 % |
| Adultos (todos) | **P5t_sp** | 6 | 326 | 0 | 0,082 (0,062–0,186) | 1.497 (396–2.741) | 51,3 (19,3–79,0) | 21,7 (10,2–40,7) | Yaiza 32 %, Ana 27 %, Luna 24 % |
|  | P5 | 6 | 265 | 0 | 0,075 (0,060–0,171) | 1.050 (128–2.623) | 45,3 (13,5–65,1) | 21,6 (9,9–39,6) | Luna 29 %, Ana 29 %, Yaiza 22 %, Murcia 11 % |
|  | P5t | 6 | 326 | 0 | 0,082 (0,062–0,186) | 1.497 (396–2.741) | 51,3 (19,3–79,0) | 21,7 (10,2–40,7) | Yaiza 32 %, Ana 27 %, Luna 24 % |
| Adultos sin Yaiza | **P5t_sp** | 5 | 222 | 0 | 0,085 (0,060–0,187) | 796 (109–2.384) | 43,6 (12,1–61,6) | 16,6 (8,1–33,1) | Ana 39 %, Luna 35 %, Murcia 14 % |
|  | P5 | 5 | 208 | 0 | 0,087 (0,060–0,194) | 749 (102–2.168) | 42,6 (11,6–58,8) | 16,5 (8,2–33,1) | Luna 37 %, Ana 37 %, Murcia 14 % |
|  | P5t | 5 | 222 | 0 | 0,085 (0,060–0,187) | 796 (109–2.384) | 43,6 (12,1–61,6) | 16,6 (8,1–33,1) | Ana 39 %, Luna 35 %, Murcia 14 % |
| Adultos sin nidificantes | **P5t_sp** | 2 | 108 | 0 | 0,181 (0,125–0,325) | 540 (64–1.154) | 21,1 (6,5–47,2) | 21,4 (10,9–35,4) | Luna 72 %, Murcia 28 % |
|  | P5 | 2 | 107 | 0 | 0,180 (0,123–0,324) | 543 (65–1.157) | 21,2 (6,5–47,6) | 21,4 (10,9–35,4) | Luna 72 %, Murcia 28 % |
|  | P5t | 2 | 108 | 0 | 0,181 (0,125–0,325) | 540 (64–1.154) | 21,1 (6,5–47,2) | 21,4 (10,9–35,4) | Luna 72 %, Murcia 28 % |
| Hembras nidificantes | **P5t_sp** | 4 | 218 | 0 | 0,066 (0,059–0,089) | 2.657 (802–2.779) | 61,6 (40,6–98,1) | 21,7 (10,1–42,5) | Yaiza 48 %, Ana 40 % |
|  | P5 | 4 | 158 | 0 | 0,063 (0,058–0,074) | 2.324 (619–2.748) | 56,9 (36,5–93,9) | 21,6 (9,0–41,9) | Ana 48 %, Yaiza 36 % |
|  | P5t | 4 | 218 | 0 | 0,066 (0,059–0,089) | 2.657 (802–2.779) | 61,6 (40,6–98,1) | 21,7 (10,1–42,5) | Yaiza 48 %, Ana 40 % |
| Nidificantes sin Yaiza | **P5t_sp** | 3 | 114 | 0 | 0,061 (0,057–0,073) | 1.740 (449–2.717) | 54,1 (38,1–88,0) | 14,4 (6,9–26,5) | Ana 76 %, Mascleta 15 % |
|  | P5 | 3 | 101 | 0 | 0,060 (0,056–0,067) | 1.088 (359–2.574) | 53,2 (36,0–86,3) | 13,1 (6,9–26,2) | Ana 75 %, Mascleta 15 % |
|  | P5t | 3 | 114 | 0 | 0,061 (0,057–0,073) | 1.740 (449–2.717) | 54,1 (38,1–88,0) | 14,4 (6,9–26,5) | Ana 76 %, Mascleta 15 % |

Desplazamiento diario por grupo:

| Grupo | Escenario | Pares de días consecutivos | Mediana (P25–P75), km | P95, km | Máximo, km |
|---|---|---:|---:|---:|---:|
| Crías | P5t_sp | 1.713 | 19,1 (10,9–30,4) | 56,8 | 162,3 |
|  | P5 | 1.707 | 19,1 (10,9–30,4) | 56,9 | 162,3 |
|  | P5t | 1.713 | 19,1 (10,9–30,4) | 56,8 | 162,3 |
| Adultos (todos) | P5t_sp | 286 | 21,7 (10,2–40,7) | 69,1 | 102,5 |
|  | P5 | 242 | 21,6 (9,9–39,6) | 69,4 | 102,5 |
|  | P5t | 286 | 21,7 (10,2–40,7) | 69,1 | 102,5 |
| Hembras nidificantes | P5t_sp | 182 | 21,7 (10,1–42,5) | 69,4 | 102,5 |
|  | P5 | 138 | 21,6 (9,0–41,9) | 72,3 | 102,5 |
|  | P5t | 182 | 21,7 (10,1–42,5) | 69,4 | 102,5 |

## 1. Crías

> **Esto no es selección de hábitat.** Las crías se sueltan desde el centro de recuperación y van a la deriva: dónde están depende sobre todo de la corriente y del punto y la fecha de suelta. Comparar sus presencias con el fondo describe **dónde las llevó la corriente**, no qué eligieron. Por eso no entran en el modelo.

- 17 animales; 1.455 animal-días en la zona y 665 fuera de ella (7 animales salen de la zona; esos días van de lon 10,8 a 29,2 y lat 32,2 a 38,3, el 57 % al este de lon 15). Las tablas de variables solo cubren los días en la zona.
- Sueltas: 2 puntos distintos según el DwC-A publicado; fechas de suelta del 2016-06-16 al 2017-10-19.

Presencias frente a fondo (mismo día, radio P95 del desplazamiento diario de las crías):

| Escenario | Conjunto | n | Chl (a), mg m⁻³ | Profundidad, m | Distancia a costa, km | ≤ 10 km de costa | ≤ 200 m de profundidad |
|---|---|---:|---:|---:|---:|---:|---:|
| **P5t_sp** | presencias | 1.455 | 0,107 (0,077–0,200) | 1.317 (523–2.551) | 46,0 (23,0–73,3) | 9,4 % | 15,1 % |
| **P5t_sp** | fondo (p95_n10) | 14.550 | 0,109 (0,077–0,200) | 1.362 (496–2.564) | 47,7 (24,9–74,3) | 9,3 % | 15,8 % |
| P5 | presencias | 1.455 | 0,107 (0,077–0,200) | 1.317 (523–2.551) | 46,0 (23,0–73,3) | 9,4 % | 15,1 % |
| P5 | fondo (p95_n10) | 14.550 | 0,110 (0,077–0,200) | 1.365 (506–2.565) | 47,6 (25,0–74,1) | 9,4 % | 15,1 % |
| P5t | presencias | 1.455 | 0,107 (0,077–0,200) | 1.317 (523–2.551) | 46,0 (23,0–73,3) | 9,4 % | 15,1 % |
| P5t | fondo (p95_n10) | 14.550 | 0,109 (0,077–0,200) | 1.362 (496–2.564) | 47,7 (24,9–74,3) | 9,3 % | 15,8 % |

Las presencias y el fondo se parecen mucho: la mediana de clorofila de las presencias es 0,98 veces la del fondo, y la distancia a costa 46,0 frente a 47,7 km. Es lo esperable si el animal va con el agua que lo rodea.

Por animal (P5t_sp; «fondo» = sus propios puntos de fondo):

| Animal | Días P5t_sp | Días P5 | Días P5t | Fuera de la zona | Cuota del grupo | Periodo (todos los días) | Chl (a) | Chl (a) fondo | Profundidad, m | Costa, km | Costa fondo, km | Desplaz. diario, km |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|
| Denia | 247 | 247 | 247 | 0 | 17,0 % | 2017-10-20 a 2018-07-17 | 0,127 (0,070–0,199) | 0,127 (0,073–0,198) | 2.153 (1.037–2.836) | 59,5 (21,6–92,8) | 56,1 (24,1–96,1) | 19,5 (11,1–30,7) |
| Vinaros | 218 | 218 | 218 | 21 | 15,0 % | 2017-10-19 a 2018-07-15 | 0,173 (0,098–0,274) | 0,183 (0,099–0,281) | 954 (218–1.766) | 40,6 (24,1–65,7) | 42,4 (22,5–65,3) | 17,6 (9,7–27,1) |
| SantaPola | 119 | 119 | 119 | 120 | 8,2 % | 2017-10-20 a 2018-07-24 | 0,147 (0,099–0,222) | 0,145 (0,094–0,214) | 2.061 (414–2.768) | 58,0 (25,5–83,6) | 56,2 (26,7–82,6) | 20,4 (11,2–31,5) |
| Castello | 89 | 89 | 89 | 95 | 6,1 % | 2017-10-21 a 2018-08-03 | 0,169 (0,107–0,198) | 0,157 (0,097–0,209) | 1.968 (1.072–2.749) | 57,6 (38,5–95,2) | 64,2 (38,8–97,0) | 17,9 (9,8–24,7) |
| Bonita | 84 | 84 | 84 | 0 | 5,8 % | 2016-10-03 a 2017-01-28 | 0,272 (0,129–0,365) | 0,274 (0,145–0,388) | 1.072 (806–1.851) | 42,4 (29,7–58,6) | 43,8 (25,3–61,9) | 18,9 (14,3–31,0) |
| Rabiosa | 72 | 72 | 72 | 0 | 4,9 % | 2016-06-16 a 2016-09-03 | 0,086 (0,069–0,104) | 0,086 (0,070–0,112) | 731 (325–1.095) | 21,4 (10,7–32,3) | 28,9 (14,3–47,7) | 24,9 (14,8–32,3) |
| Vendetta | 72 | 72 | 72 | 0 | 4,9 % | 2016-10-02 a 2017-01-14 | 0,077 (0,069–0,090) | 0,078 (0,068–0,092) | 2.373 (1.246–2.740) | 75,6 (53,1–91,6) | 75,3 (47,9–96,8) | 15,9 (9,5–23,6) |
| Benicarlo | 68 | 68 | 68 | 16 | 4,7 % | 2017-10-19 a 2018-03-20 | 0,159 (0,089–0,245) | 0,150 (0,094–0,242) | 1.400 (422–2.732) | 66,7 (53,0–86,7) | 64,9 (42,5–90,3) | 22,0 (14,1–36,1) |
| Gandia | 68 | 68 | 68 | 171 | 4,7 % | 2017-10-19 a 2018-08-03 | 0,099 (0,084–0,137) | 0,104 (0,084–0,133) | 1.635 (816–2.661) | 48,7 (36,3–79,9) | 52,6 (30,1–82,3) | 19,0 (10,3–30,1) |
| Serena | 68 | 68 | 68 | 0 | 4,7 % | 2016-06-16 a 2016-09-21 | 0,077 (0,065–0,087) | 0,079 (0,068–0,091) | 869 (568–1.447) | 38,6 (18,2–55,2) | 41,7 (22,4–57,0) | 14,8 (9,9–29,6) |
| Toby | 68 | 68 | 68 | 0 | 4,7 % | 2016-10-01 a 2017-01-12 | 0,094 (0,079–0,198) | 0,095 (0,078–0,165) | 733 (122–1.160) | 29,0 (16,1–54,1) | 36,6 (18,4–52,9) | 14,9 (8,1–20,5) |
| Cullera | 64 | 64 | 64 | 0 | 4,4 % | 2017-10-20 a 2017-12-27 | 0,102 (0,091–0,126) | 0,100 (0,086–0,129) | 817 (127–1.204) | 32,5 (15,2–45,0) | 33,3 (16,8–48,0) | 18,9 (10,7–25,2) |
| Cocedora | 61 | 61 | 61 | 0 | 4,2 % | 2016-06-18 a 2016-09-06 | 0,069 (0,064–0,080) | 0,072 (0,064–0,084) | 1.461 (815–2.606) | 32,8 (15,3–58,2) | 39,2 (19,6–61,2) | 20,4 (10,9–31,2) |
| Pichirichi | 57 | 57 | 57 | 0 | 3,9 % | 2016-06-17 a 2016-09-01 | 0,059 (0,055–0,064) | 0,060 (0,056–0,065) | 1.206 (517–1.598) | 44,0 (22,4–55,5) | 41,3 (26,6–64,8) | 23,6 (13,0–37,9) |
| Torrevieja | 47 | 47 | 47 | 162 | 3,2 % | 2017-10-24 a 2018-09-07 | 0,104 (0,079–0,139) | 0,103 (0,079–0,139) | 2.643 (219–2.839) | 55,3 (21,8–106,8) | 62,8 (30,1–104,6) | 18,6 (11,1–30,0) |
| Borriana | 31 | 31 | 31 | 80 | 2,1 % | 2017-10-25 a 2018-07-23 | 0,124 (0,091–0,269) | 0,120 (0,087–0,264) | 2.562 (504–2.746) | 64,1 (27,2–108,3) | 63,8 (34,9–99,1) | 36,1 (18,9–54,9) |
| Dora | 22 | 22 | 22 | 0 | 1,5 % | 2016-10-12 a 2017-01-21 | 0,163 (0,135–0,222) | 0,178 (0,131–0,284) | 557 (288–1.544) | 31,3 (18,2–51,0) | 33,4 (15,1–53,4) | 12,0 (3,1–28,3) |

![Trayectorias de las crías](figuras/descriptivo/mapa_crias.png)

## 2. Adultos

- **Luna, Ana, Yaiza suman el 79–83 % de los animal-días de adultos** (P5t_sp: 82,5 %; P5: 79,2 %; P5t: 82,5 %). Cualquier resumen del grupo es, sobre todo, el resumen de estos tres animales.
- **Sin las nidificantes solo quedan Luna y Murcia** (108 animal-días en P5t_sp): no da para describir un «adulto no nidificante» típico.
- Cuatro de los seis adultos son hembras que acaban de anidar: el grupo está muy sesgado hacia la fase posnidificación.

| Animal | Días P5t_sp | Días P5 | Días P5t | Fuera de la zona | Cuota del grupo | Periodo (todos los días) | Chl (a) | Profundidad, m | Costa, km | Desplaz. diario, km |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|
| Yaiza (nidificante) | 104 | 57 | 104 | 0 | 31,9 % | 2018-06-28 a 2019-01-03 | 0,075 (0,065–0,173) | 2.764 (2.513–2.807) | 73,3 (42,7–105,7) | 36,2 (17,6–55,5) |
| Ana (nidificante) | 87 | 76 | 87 | 0 | 26,7 % | 2018-07-09 a 2018-11-15 | 0,061 (0,058–0,068) | 1.730 (610–2.738) | 61,7 (46,6–93,9) | 15,0 (8,1–26,1) |
| Luna | 78 | 77 | 78 | 0 | 23,9 % | 2016-09-18 a 2016-12-06 | 0,166 (0,095–0,323) | 396 (48–810) | 19,3 (5,6–41,8) | 22,6 (11,3–36,1) |
| Murcia | 30 | 30 | 30 | 0 | 9,2 % | 2018-12-17 a 2019-01-15 | 0,191 (0,164–0,376) | 1.968 (128–2.470) | 39,8 (9,1–51,6) | 16,2 (7,4–29,0) |
| Mascleta (nidificante) | 17 | 15 | 17 | 0 | 5,2 % | 2016-07-11 a 2016-08-21 | 0,056 (0,049–0,057) | 2.356 (2.258–2.479) | 42,9 (33,3–68,7) | 19,6 (6,0–40,0) |
| Maria [posible internidificación o marca varada] (nidificante) | 10 | 10 | 10 | 0 | 3,1 % | 2018-07-01 a 2018-07-15 | 0,190 (0,151–0,196) | 8 (4–16) | 0,7 (0,6–1,3) | 0,5 (0,2–5,1) |

![Adultos por animal](figuras/descriptivo/mapa_adultos.png)

## 3. Hembras nidificantes

Animales: Ana, Maria, Mascleta, Yaiza (comprobado con la columna `hembra_nidificante`).

**Yaiza (duración sin aclarar con los autores).**
- El DwC-A da 87 días de seguimiento (suelta 2018-06-27, fin 2018-09-22), pero hay posiciones hasta el 2019-01-03: unos 190 días. Tras ese corte sigue moviéndose (mediana 22,7 km/día), así que no parece una marca parada.
- Animal-días de Yaiza: P5t_sp 104, P5 57, P5t 104. Pesa P5t_sp 48 %; P5 36 %; P5t 48 % de los días de las nidificantes.
- Por eso el resumen se da **con y sin Yaiza**:

| Grupo | Escenario | Animales | Animal-días en la zona | Fuera de la zona | Chl (a), mg m⁻³ | Profundidad, m | Distancia a costa, km | Desplazamiento diario, km | Animales > 10 % de los días |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| Hembras nidificantes | **P5t_sp** | 4 | 218 | 0 | 0,066 (0,059–0,089) | 2.657 (802–2.779) | 61,6 (40,6–98,1) | 21,7 (10,1–42,5) | Yaiza 48 %, Ana 40 % |
|  | P5 | 4 | 158 | 0 | 0,063 (0,058–0,074) | 2.324 (619–2.748) | 56,9 (36,5–93,9) | 21,6 (9,0–41,9) | Ana 48 %, Yaiza 36 % |
|  | P5t | 4 | 218 | 0 | 0,066 (0,059–0,089) | 2.657 (802–2.779) | 61,6 (40,6–98,1) | 21,7 (10,1–42,5) | Yaiza 48 %, Ana 40 % |
| Nidificantes sin Yaiza | **P5t_sp** | 3 | 114 | 0 | 0,061 (0,057–0,073) | 1.740 (449–2.717) | 54,1 (38,1–88,0) | 14,4 (6,9–26,5) | Ana 76 %, Mascleta 15 % |
|  | P5 | 3 | 101 | 0 | 0,060 (0,056–0,067) | 1.088 (359–2.574) | 53,2 (36,0–86,3) | 13,1 (6,9–26,2) | Ana 75 %, Mascleta 15 % |
|  | P5t | 3 | 114 | 0 | 0,061 (0,057–0,073) | 1.740 (449–2.717) | 54,1 (38,1–88,0) | 14,4 (6,9–26,5) | Ana 76 %, Mascleta 15 % |

Las dos filas incluyen a María, marcada entera como «posible internidificación o marca varada» (ver abajo).

Sin Yaiza la mediana de profundidad de las nidificantes pasa de 2.657 a 1.740 m en P5t_sp (de 2.324 a 1.088 m en P5): la imagen de «nidificantes en aguas profundas» la pone sobre todo un animal.

**María: posible internidificación o marca varada** (se marca entera, no se quita).
- Todo su seguimiento en la zona: 10 animal-días (2018-07-01 a 2018-07-15), mediana 0,7 km de costa, 8 m de profundidad y 0,5 km/día de desplazamiento. Es compatible con una hembra que se queda junto a la playa entre puestas (internidificación) o con una marca quieta en tierra o en la orilla; con los datos no se puede distinguir. **Pendiente de preguntar a los autores** (`docs/datos.md`).
- Dentro de eso, la regla de marca parada señala 5 animal-días seguidos (2018-07-11 a 2018-07-15) con todas las posiciones a ≤ 0,5 km de su mediana, a 0,6 km de la costa y 4 m de profundidad (clases 3: 4, 1: 1), justo antes del fin de seguimiento (2018-07-16), señalados en el mapa con un círculo.

Por animal:

| Animal | Días P5t_sp | Días P5 | Días P5t | Fuera de la zona | Cuota del grupo | Periodo (todos los días) | Chl (a) | Profundidad, m | Costa, km | Desplaz. diario, km |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|
| Yaiza (nidificante) | 104 | 57 | 104 | 0 | 47,7 % | 2018-06-28 a 2019-01-03 | 0,075 (0,065–0,173) | 2.764 (2.513–2.807) | 73,3 (42,7–105,7) | 36,2 (17,6–55,5) |
| Ana (nidificante) | 87 | 76 | 87 | 0 | 39,9 % | 2018-07-09 a 2018-11-15 | 0,061 (0,058–0,068) | 1.730 (610–2.738) | 61,7 (46,6–93,9) | 15,0 (8,1–26,1) |
| Mascleta (nidificante) | 17 | 15 | 17 | 0 | 7,8 % | 2016-07-11 a 2016-08-21 | 0,056 (0,049–0,057) | 2.356 (2.258–2.479) | 42,9 (33,3–68,7) | 19,6 (6,0–40,0) |
| Maria [posible internidificación o marca varada] (nidificante) | 10 | 10 | 10 | 0 | 4,6 % | 2018-07-01 a 2018-07-15 | 0,190 (0,151–0,196) | 8 (4–16) | 0,7 (0,6–1,3) | 0,5 (0,2–5,1) |

![Hembras nidificantes](figuras/descriptivo/mapa_nidificantes.png)

## 4. Datos y reproducibilidad

- Tablas por animal en `DATOS_DIR/processed/descriptivo/` (`crias.csv`, `adultos.csv`, `nidificantes.csv`).
- Mapas: tierra = píxeles sin dato de la máscara del L4 de clorofila (`raw/chl_mascara_med_20230701.nc`, todo el Mediterráneo, ~1 km); isóbatas de EMODnet DTM 2024 (solo en la caja de la batimetría, lon −6,5 a 17). Paleta categórica de referencia (skill de visualización), color fijo por animal en los dos mapas de adultos.
- Colores con contraste bajo frente al fondo blanco: cada trayectoria lleva su nombre escrito y las tablas dan los mismos datos.
