"""
Todos los textos de la web, en español e inglés. Es la única fuente: `src.web.construir` genera las páginas con ellos.

- Cada clave tiene (español, inglés). El español aprobado está en docs/web/contenido/textos.md; las claves de NUEVOS no
  estaban allí y van marcadas en la tabla de revisión (docs/web/contenido/textos-es-en.md).
- Las cifras se escriben con el formato de cada idioma (0,47 / 0.47; 1.000 / 1,000). `tests/test_web_idiomas.py`
  comprueba que son las mismas.
- No se traducen los nombres de las tortugas, los títulos de los conjuntos de datos ni los créditos obligatorios (FIJOS).
"""

T = {
    # ---- metadatos
    "meta.titulo": ("¿Siguen las tortugas a la comida? Clorofila y satélite",
                    "Do turtles follow the food? Chlorophyll from space"),
    "meta.descripcion": (
        "Tortugas bobas juveniles y clorofila por satélite en el Mediterráneo occidental: tendencia positiva, pero incierta. Método, límites y fuentes.",
        "Juvenile loggerhead turtles and satellite chlorophyll in the western Mediterranean: a positive but uncertain trend. Methods, limitations and sources."),
    "meta.compartir": (
        "¿Usan las tortugas bobas juveniles las zonas con más clorofila? Datos de satélite, un modelo y un resultado incierto, explicado con sus límites.",
        "Do juvenile loggerhead turtles use areas with more chlorophyll? Satellite data, one model and an uncertain result, explained with its limitations."),
    # ---- navegación y controles
    "nav.saltar": ("Saltar al contenido", "Skip to content"),
    "nav.etiqueta": ("Principal", "Main"),
    "nav.articulo": ("Artículo", "Article"),
    "nav.resultado": ("Resultado", "Result"),
    "nav.metodo": ("Método", "Methods"),
    "nav.fuentes": ("Fuentes", "Sources"),
    "nav.visor": ("Visor de datos", "Data viewer"),
    "nav.corto": ("Tortugas y clorofila", "Turtles and chlorophyll"),
    "nav.menu": ("Menú", "Menu"),
    "nav.idioma": ("Idioma", "Language"),
    "mov.activar": ("Activar el movimiento", "Turn motion on"),
    "mov.pausar": ("Pausar el movimiento", "Pause motion"),
    # ---- portada
    "portada.titulo": ("¿Siguen las tortugas a la comida?", "Do turtles follow the food?"),
    "portada.corta": ("Puede que sí, pero aún no podemos asegurarlo.", "Perhaps, but we cannot be sure yet."),
    "portada.datos": (
        "11 tortugas bobas juveniles · clorofila por satélite · Mediterráneo occidental",
        "11 juvenile loggerhead turtles · satellite chlorophyll · western Mediterranean"),
    "portada.respuesta": (
        "Hay una tendencia positiva, pero incierta: el intervalo incluye «sin efecto». Eso no demuestra que no haya efecto.",
        "There is a positive trend, but it is uncertain: the interval includes “no effect”. That does not show that there is no effect."),
    "portada.subtitulo": ("La clorofila es un indicador de productividad del mar, no el alimento de la tortuga.",
                          "Chlorophyll is an indicator of ocean productivity, not the turtles’ food."),
    "portada.boton": ("Ver el resultado", "See the result"),
    "portada.autor": (
        "Daniel Muñoz de la Cámara, estudiante de último curso de Tecnologías de la Información Geoespacial. En este proyecto personal cruzo posiciones de 11 tortugas bobas juveniles con datos de satélite, usando Python y R.",
        "Daniel Muñoz de la Cámara, final-year student in Geospatial Information Technologies. In this personal project I combine positions from 11 juvenile loggerhead turtles with satellite data, using Python and R."),
    "portada.codigo": ("Código en https://github.com/daniel-munoz-dlc/tortuga-boba-habitat", "Code at https://github.com/daniel-munoz-dlc/tortuga-boba-habitat"),
    "portada.relieve": ("Relieve: EMODnet Bathymetry", "Relief: EMODnet Bathymetry"),
    "tortuga.alt": ("Modelo en 3D de una tortuga boba.", "3D model of a loggerhead turtle."),
    "tortuga.carga": ("Cargando la tortuga en 3D.", "Loading the 3D turtle."),
    "tortuga.error": ("No se ha podido cargar la tortuga en 3D. El resto de la página funciona igual.",
                      "The 3D turtle could not be loaded. The rest of the page works as normal."),
    # ---- resultado
    "res.titulo": ("Una tendencia positiva que no se puede confirmar", "A positive trend that cannot be confirmed"),
    "res.entrada": (
        "En 11 tortugas bobas juveniles, la estimación apunta a que usaron más las zonas con más clorofila que otras que tenían a su alcance ese mismo día. La estimación es imprecisa. Con estos datos no se puede confirmar esa preferencia, y tampoco descartarla.",
        "For 11 juvenile loggerhead turtles, the estimate suggests that they used areas with more chlorophyll more than others within their reach on the same day. The estimate is imprecise. These data can neither confirm that preference nor rule it out."),
    "res.pie": ("Efecto estimado de la clorofila. Intervalo de confianza del 95 %: [-0,04; 1,00].",
                "Estimated effect of chlorophyll. 95% confidence interval: [-0.04, 1.00]."),
    "res.unidad": (
        "Coeficiente del modelo (0 = sin efecto). No es una correlación ni una probabilidad.",
        "Model coefficient (0 = no effect). It is not a correlation or a probability."),
    "res.frase": (
        "El intervalo de confianza del 95 % del efecto medio va de -0,04 a 1,00 e incluye el cero, es decir, «sin efecto».",
        "The 95% confidence interval for the mean effect runs from -0.04 to 1.00 and includes zero, that is, “no effect”."),
    "res.sin": ("Sin efecto", "No effect"),
    "res.menos": ("menos uso", "less use"),
    "res.mas": ("más uso", "more use"),
    "res.leer": ("Cómo leer esta cifra", "How to read this number"),
    "res.significa": (
        "El 0,47 es el coeficiente del modelo, el número que resume cuánto cambia el uso de una zona cuando tiene más clorofila. Cero sería «sin efecto» y un valor positivo indica más uso donde hay más. Dicho de otra forma: al multiplicar la clorofila por 2,17, la intensidad relativa de uso se multiplica por 1,60, comparando sitios de igual profundidad y disponibles el mismo día. Esto no es la probabilidad de encontrar una tortuga.",
        "The value 0.47 is the model coefficient, the number that summarises how much the use of an area changes when it has more chlorophyll. Zero would mean “no effect”, and a positive value indicates more use where there is more chlorophyll. Put another way, when chlorophyll is multiplied by 2.17, the relative intensity of use is multiplied by 1.60, comparing sites of equal depth that were available on the same day. This is not the probability of finding a turtle."),
    "res.intervalo": (
        "El intervalo de confianza del 95 % muestra el margen de incertidumbre de la estimación. Aquí va de -0,04 a 1,00 e incluye el cero, es decir, «sin efecto». Por eso no se puede confirmar que haya preferencia. Tampoco se puede descartar, porque el intervalo también admite efectos positivos grandes.",
        "The 95% confidence interval shows the margin of uncertainty around the estimate. Here it runs from -0.04 to 1.00 and includes zero, that is, “no effect”. A preference therefore cannot be confirmed. Nor can it be ruled out, because the interval is also compatible with large positive effects."),
    "var.titulo": ("¿Cambia si cambio una decisión?", "What if I change one decision?"),
    "res.comprobaciones": (
        "Repetí el cálculo cambiando decisiones del análisis, y la asociación media es positiva en todas las variantes del modelo principal. El tamaño del efecto cambia, y que el intervalo incluya o no el cero depende de la decisión.",
        "I repeated the calculation with different analytical decisions, and the mean association is positive in every variant of the main model. The size of the effect changes, and whether the interval includes zero depends on the decision."),
    "graf.titulo": ("Efecto estimado de la clorofila", "Estimated effect of chlorophyll"),
    "graf.variante": ("Variante", "Variant"),
    "graf.grafico": ("Gráfico", "Chart"),
    "graf.valor": ("Valor", "Value"),
    "graf.principal": ("Modelo principal", "Main model"),
    "graf.corte": ("Corte más estricto del final del seguimiento", "Stricter cut-off for the end of tracking"),
    "graf.parada": ("Con los días en que la marca parece parada", "Including the days when the tag appears stationary"),
    "graf.pequena": ("Zona disponible más pequeña", "Smaller available area"),
    "graf.grande": ("Zona disponible más grande", "Larger available area"),
    "graf.p5": ("5 puntos disponibles por día", "5 available points per day"),
    "graf.p20": ("20 puntos disponibles por día", "20 available points per day"),
    "graf.huecos": ("Clorofila diaria con huecos rellenados", "Gap-filled daily chlorophyll"),
    "graf.costa": ("Distancia a la costa en lugar de profundidad", "Distance to coast instead of depth"),
    "graf.precisas": ("Solo las posiciones Argos más precisas", "Only the most accurate Argos positions"),
    "graf.tope": ("Máximo de 30 días por tortuga", "Maximum of 30 days per turtle"),
    "graf.eje": ("Coeficiente del modelo (a la derecha del cero, más uso con más clorofila)",
                 "Model coefficient (to the right of zero, more use with more chlorophyll)"),
    "graf.leyenda": (
        "El punto es la estimación. La línea es el intervalo de confianza del 95 %. Cada variante cambia una sola decisión del modelo principal. El intervalo incluye el cero en 8 de las 11 filas.",
        "The dot is the estimate. The line is the 95% confidence interval. Each variant changes a single decision in the main model. The interval includes zero in 8 of the 11 rows."),
    "graf.alt": (
        "Gráfico con la estimación del efecto de la clorofila en el modelo principal: 0,47, con un intervalo de confianza del 95 % entre -0,04 y 1,00. El intervalo cruza el cero, que significa sin efecto.",
        "Chart showing the estimated effect of chlorophyll in the main model: 0.47, with a 95% confidence interval from -0.04 to 1.00. The interval crosses zero, which means no effect."),
    "res.productos.titulo": ("¿Y con otros datos de clorofila?", "And with other chlorophyll data?"),
    "res.productos": (
        "Copernicus ofrece varios productos, es decir, distintas formas de elaborar la clorofila a partir del satélite. Probé varios, con dos formas de decidir cuándo termina el seguimiento de cada tortuga. El intervalo incluye el cero en 6 de 10 ajustes (cada ajuste es un cálculo del modelo).",
        "Copernicus offers several products, that is, different ways of deriving chlorophyll from satellite data. I tested several of them, with two ways of deciding when the tracking of each turtle ends. The interval includes zero in 6 of 10 fits (each fit is one run of the model)."),
    # ---- fondo
    "fondo.titulo": ("Puede que sí, pero aún no podemos asegurarlo", "Perhaps, but we cannot be sure yet"),
    "fondo.texto": ("La estimación es imprecisa. Con estos datos no se puede confirmar esa preferencia, y tampoco descartarla.",
                    "The estimate is imprecise. These data can neither confirm that preference nor rule it out."),
    "fondo.causa": ("El resultado describe qué sitios usaron. No dice por qué fueron allí.",
                    "The result describes which sites they used. It does not say why they went there."),
    "fondo.metodo": ("Ver el método y los límites", "Read the methods and limitations"),
    "fondo.alt": ("Fondo marino con arena, rocas, algas y una pradera de posidonia.",
                  "Seabed with sand, rocks, algae and a Posidonia seagrass meadow."),
    "fosa.alt": ("Borde del lecho marino que se abre a una fosa oscura entre dos paredes de roca.",
                 "Edge of the seabed opening onto a dark trench between two rock walls."),
    "entrada.boton": ("Leer en español", "Read in English"),
    "og.alt": (
        "Tortuga boba sobre un mapa del relieve marino del Mediterráneo occidental, con el título, la respuesta corta y los datos usados.",
        "Loggerhead turtle over a map of seabed relief in the western Mediterranean, with the title, the short answer and the data used."),
    # ---- mapa y visor (página siguiente)
    "mapa.titulo": ("Dónde estuvieron las tortugas", "Where the turtles were"),
    "mapa.entrada": (
        "El mapa reúne 624 posiciones diarias de 11 tortugas juveniles (jóvenes, todavía no adultas) en el Mediterráneo occidental, entre el 31 de agosto de 2016 y el 15 de enero de 2019. Cada tortuga cubre solo una parte de ese periodo. Las posiciones vienen de Argos, un sistema que localiza por satélite un emisor colocado en el animal.",
        "The map brings together 624 daily positions of 11 juvenile turtles (young, not yet adult) in the western Mediterranean, between 31 August 2016 and 15 January 2019. Each turtle covers only part of that period. The positions come from Argos, a system that uses satellites to locate a transmitter attached to the animal."),
    "mapa.punto": ("Posición diaria: una tortuga en un día.", "Daily position: one turtle on one day."),
    "mapa.fuera": ("Posición que no entra en el modelo (7).", "Position not included in the model (7)."),
    "mapa.chl": (
        "Clorofila-a media del periodo, en mg/m³. La clorofila-a es el pigmento que el satélite usa para estimar cuánto fitoplancton (algas microscópicas) hay.",
        "Mean chlorophyll-a over the period, in mg/m³. Chlorophyll-a is the pigment that satellites use to estimate how much phytoplankton (microscopic algae) there is."),
    "mapa.prof": ("Relieve y profundidad del fondo marino, en metros.", "Seabed relief and depth, in metres."),
    "mapa.siete": (
        "Hay 7 posiciones que caen en una celda de tierra de la batimetría (el mapa de profundidades), muy cerca de la costa. Sin un dato de profundidad, el modelo no puede usarlas. Son 5 de la tortuga Kika y 2 de Princess.",
        "There are 7 positions that fall on a land cell of the bathymetry (the depth map), very close to the coast. Without a depth value, the model cannot use them. Five are from the turtle Kika and two from Princess."),
    "mapa.aviso": (
        "Los puntos son posiciones diarias, no rutas. El color del fondo es la clorofila media de todo el periodo, no la que encontró cada tortuga.",
        "The dots are daily positions, not routes. The background colour is mean chlorophyll over the whole period, not what each turtle encountered."),
    "mapa.alt": (
        "Mapa del Mediterráneo occidental con el relieve del fondo marino, la clorofila media del periodo y 624 posiciones diarias de 11 tortugas bobas juveniles. Siete posiciones que no entran en el modelo están marcadas de otra forma.",
        "Map of the western Mediterranean showing seabed relief, mean chlorophyll over the period and 624 daily positions of 11 juvenile loggerhead turtles. Seven positions not included in the model are marked differently."),
    "mapa.carga": ("Cargando el mapa.", "Loading the map."),
    "mapa.error": ("No se ha podido cargar el mapa. Prueba a recargar la página.", "The map could not be loaded. Try reloading the page."),
    "mapa.lineal": ("Los puntos son posiciones diarias, no rutas.", "The dots are daily positions, not routes."),
    "mapa.sindato": ("Rayado: mar sin datos en esta vista", "Hatching: sea with no data in this view"),
    "tort.alt": (
        "Mapa del Mediterráneo occidental con el relieve del fondo marino y 624 posiciones diarias de 11 tortugas bobas juveniles. Siete posiciones que no entran en el modelo están marcadas de otra forma.",
        "Map of the western Mediterranean showing seabed relief and 624 daily positions of 11 juvenile loggerhead turtles. Seven positions not included in the model are marked differently."),
    "tort.once": ("Las 11 tortugas", "The 11 turtles"),
    "tort.ayuda": ("Elige una para ver solo sus posiciones.", "Choose one to see only its positions."),
    "tort.todas": ("Todas", "All"),
    "tort.dias": ("días", "days"),
    "tort.abrir": ("Ver día a día en el visor", "See it day by day in the viewer"),
    # ---- visor
    "visor.titulo": ("Visor de datos", "Data viewer"),
    "visor.meta.titulo": ("Visor de datos: 11 tortugas, día a día", "Data viewer: 11 turtles, day by day"),
    "visor.meta.descripcion": (
        "Elige una tortuga y un día y compara la clorofila y la profundidad de su posición con las de 10 puntos disponibles.",
        "Choose a turtle and a day and compare the chlorophyll and depth at its position with those at 10 available points."),
    "visor.entrada": ("Cada marca es la posición de una tortuga en un día. Toca una para ver sus datos.",
                      "Each mark is the position of one turtle on one day. Tap one to see its data."),
    "visor.invita": ("Explora las 624 posiciones", "Explore the 624 positions"),
    "visor.invita.texto": (
        "Cada color es una tortuga. Elige un día y compara el sitio donde estuvo con 10 puntos a los que podría haber ido.",
        "Each colour is a turtle. Choose a day and compare the place where it was with 10 points it could have gone to."),
    "visor.abrir": ("Abrir el visor", "Open the viewer"),
    "visor.panel": ("Tortugas y datos", "Turtles and data"),
    "visor.ocultar": ("Ocultar panel", "Hide panel"),
    "visor.mostrar": ("Mostrar panel", "Show panel"),
    "visor.leyenda": ("Leyenda", "Legend"),
    "visor.ordenador": ("Se explora mejor en un ordenador", "Easier to explore on a computer"),
    "visor.ordenador.cerrar": ("Cerrar el aviso", "Close this notice"),
    "visor.lista.ayuda": ("Marca las que quieras ver. Toca un nombre para destacar esa tortuga.",
                          "Tick the ones you want to see. Tap a name to highlight that turtle."),
    "visor.nombres": ("Los nombres son los del conjunto de datos original.",
                      "The names are those of the original dataset."),
    "visor.historia": ("Volver a la historia", "Back to the story"),
    "visor.todas": ("Mostrar todas", "Show all"),
    "visor.ninguna": ("Ocultar todas", "Hide all"),
    "visor.ver": ("Mostrar en el mapa", "Show on the map"),
    "visor.diaadia": ("Ver sus días uno a uno", "See its days one by one"),
    "visor.hueca": ("Marca hueca: posición que no entra en el modelo (7).", "Hollow mark: position not included in the model (7)."),
    "visor.volver": ("Todas las tortugas", "All turtles"),
    "visor.comparar": ("Comparar con sus 10 puntos disponibles", "Compare with its 10 available points"),
    "visor.cerrar": ("Cerrar la comparación", "Close the comparison"),
    "visor.acercar": ("Acercar", "Zoom in"),
    "visor.alejar": ("Alejar", "Zoom out"),
    "visor.encuadrar": ("Encuadrar", "Fit to view"),
    "visor.credito": ("Datos: VLIZ (ODbL), Copernicus Marine y EMODnet", "Data: VLIZ (ODbL), Copernicus Marine and EMODnet"),
    "visor.mapa.alt": ("Mapa del Mediterráneo occidental con las posiciones diarias de las 11 tortugas.",
                       "Map of the western Mediterranean with the daily positions of the 11 turtles."),
    "visor.teclado": (
        "Con el teclado: flechas para mover el mapa, más y menos para acercar y alejar. Los mismos datos están en el panel: elige una tortuga y recorre sus días.",
        "With the keyboard: arrows to move the map, plus and minus to zoom. The same data are in the panel: choose a turtle and go through its days."),
    "visor.dia": ("Día", "Day"),
    "visor.de": ("de", "of"),
    "visor.anterior": ("Día anterior", "Previous day"),
    "visor.siguiente": ("Día siguiente", "Next day"),
    "visor.usada": ("Posición usada", "Used position"),
    "visor.disponible": ("Punto disponible", "Available point"),
    "visor.puntos": ("Posición usada y sus 10 puntos disponibles, numerados de más a menos clorofila",
                     "Used position and its 10 available points, numbered from most to least chlorophyll"),
    "visor.toca": ("Toca un punto para ver sus datos.", "Tap a point to see its data."),
    "visor.chl": ("Clorofila", "Chlorophyll"),
    "visor.chl9": ("Clorofila-a media de 9 días, en mg/m³", "9-day mean chlorophyll-a, in mg/m³"),
    "visor.prof": ("Profundidad", "Depth"),
    "visor.metros": ("metros", "metres"),
    "visor.clase": ("Clase Argos", "Argos class"),
    "visor.clase.nota": (
        "La clase Argos indica la calidad de la localización: 3 es la mejor; le siguen 2, 1, 0, A y B.",
        "The Argos class indicates the quality of the location: 3 is the best, followed by 2, 1, 0, A and B."),
    "visor.radio": (
        "La clorofila de cada punto es la media en un radio de 5 km. Por eso puede haber valor aunque el punto caiga sobre el rayado.",
        "The chlorophyll at each point is the mean within a radius of 5 km, so there can be a value even where a point falls on the hatching."),
    "visor.fuera": ("Esta posición no entra en el modelo: cae en una celda de tierra y no tiene profundidad.",
                    "This position is not included in the model: it falls on a land cell and has no depth."),
    "visor.tabla": ("Ver los datos del día en una tabla", "See the day’s data in a table"),
    "visor.punto": ("Punto", "Point"),
    "visor.fondo": ("Fondo", "Background"),
    "visor.ficha": ("Ficha de la tortuga", "Turtle record"),
    "visor.sexo": ("Sexo", "Sex"),
    "visor.etapa": ("Etapa", "Life stage"),
    "visor.recto": ("Largo recto del caparazón", "Straight carapace length"),
    "visor.curvo": ("Largo curvo del caparazón", "Curved carapace length"),
    "visor.peso": ("Peso", "Weight"),
    "visor.origen": ("Origen", "Origin"),
    "visor.seguimiento": ("Seguimiento según VLIZ", "Tracking according to VLIZ"),
    "visor.estudio": ("Días en el estudio", "Days in the study"),
    "visor.sindato": ("sin dato", "no data"),
    "visor.sindatos": ("Sin datos aquí", "No data here"),
    "visor.ficha.nota": (
        "Medidas del archivo público de VLIZ. Los días en el estudio son los que quedan tras mis filtros, con una posición por día; por eso no coinciden siempre con los de VLIZ.",
        "Measurements from the public VLIZ archive. Days in the study are those left after my filters, with one position per day, so they do not always match those given by VLIZ."),
    "etapa.early juvenile": ("juvenil temprano", "early juvenile"),
    "etapa.late juvenile": ("juvenil tardío", "late juvenile"),
    "origen.recovered at rescue centre": ("recuperada en un centro de rescate", "recovered at a rescue centre"),
    "origen.driftnet bycatch": ("captura accidental en red de deriva", "driftnet bycatch"),
    "origen.trawler bycatch": ("captura accidental en arrastre", "trawler bycatch"),
    "origen.collected at nest": ("recogida en el nido", "collected at the nest"),
    "visor.aviso": ("Un día suelto no demuestra nada. La respuesta sale de comparar 617 días de 11 tortugas.",
                    "A single day proves nothing. The answer comes from comparing 617 days from 11 turtles."),
    "visor.enlace": ("Ver el resultado global", "See the overall result"),
    "visor.sinjs": ("El visor necesita JavaScript. Este mapa fijo reúne todas las posiciones.",
                    "The viewer needs JavaScript. This static map brings together all the positions."),
    # ---- método
    "met.titulo": ("Método", "Methods"),
    "met.1": (
        "Posiciones. Tomo una posición por tortuga y día. Antes descarto las que obligarían a la tortuga a moverse a más de 5 km/h. Es un máximo para detectar errores de posición: no supone que naden a una velocidad constante. Quito 23 días en los que la marca (el emisor) de una tortuga parece parada. El modelo usa 617 días de 11 tortugas.",
        "Positions. I take one position per turtle per day. Before that, I discard those that would require the turtle to move faster than 5 km/h. It is a maximum used to detect position errors: it does not assume that they swim at a constant speed. I remove 23 days on which one turtle’s tag (the transmitter) appears stationary. The model uses 617 days from 11 turtles."),
    "met.2": (
        "Lo disponible. Para cada día sorteo 10 puntos de mar, dentro de la zona de estudio, a unos 55 km o menos del sitio donde estaba la tortuga ese mismo día. Representan los sitios a los que podría haber ido. Son 6.159 puntos en total.",
        "What was available. For each day I draw 10 random points at sea, within the study area and about 55 km or less from the place where the turtle was that same day. They represent the places it could have gone to. There are 6,159 points in total."),
    "met.3": (
        "Clorofila. En cada punto calculo la media de 9 días (4 antes y 4 después) en un radio de 5 km. Uso el producto diario de Copernicus Marine con píxeles (celdas de la imagen) de cerca de 1 km y sin huecos rellenados con estimaciones. La ventana de 9 días y el radio de 5 km son decisiones mías; no comparé otras.",
        "Chlorophyll. At each point I calculate the 9-day mean (4 days before and 4 after) within a radius of 5 km. I use the daily Copernicus Marine product with pixels (image cells) of about 1 km and no gaps filled with estimates. The 9-day window and the 5 km radius are my own choices; I did not compare others."),
    "met.4": ("Profundidad. La añado con la batimetría de EMODnet, para comparar sitios a igual profundidad.",
              "Depth. I add it from the EMODnet bathymetry, so that sites are compared at equal depth."),
    "met.5": (
        "Modelo. Un modelo de selección de hábitat compara, para cada día, el sitio usado con los disponibles. El intervalo se calcula con bootstrap: repetir el cálculo 1.000 veces sorteando tortugas enteras.",
        "Model. A habitat selection model compares, for each day, the site used with those available. The interval is obtained by bootstrapping: repeating the calculation 1,000 times, resampling whole turtles."),
    "met.6": (
        "Comprobaciones. En las variantes del modelo, el coeficiente va de 0,24 a 0,54. Al quitar una tortuga cada vez, va de 0,35 a 0,63.",
        "Checks. Across the model variants, the coefficient ranges from 0.24 to 0.54. When one turtle is left out at a time, it ranges from 0.35 to 0.63."),
    "met.esquema": ("Esquema: un punto usado, 10 puntos disponibles y un círculo de unos 55 km",
                    "Diagram: one used point, 10 available points and a circle of about 55 km"),
    "met.radio": ("unos 55 km", "about 55 km"),
    "met.usado": ("usado", "used"),
    "met.disponibles": ("disponibles", "available"),
    # ---- límites
    "lim.titulo": ("Límites", "Limitations"),
    "lim.1": ("Son 11 tortugas. El intervalo puede incluso quedarse corto.",
              "There are 11 turtles. The interval may even be too narrow."),
    "lim.2": (
        "No son una muestra al azar y no representan a todas las tortugas bobas juveniles del Mediterráneo. Seis venían de centros de recuperación, tres de capturas accidentales de pesca y dos se recogieron en el nido y se criaron en cautividad.",
        "They are not a random sample and do not represent all juvenile loggerhead turtles in the Mediterranean. Six came from rescue centres, three from fishing bycatch, and two were collected at the nest and raised in captivity."),
    "lim.3": (
        "En un contraste secundario el efecto medio es prácticamente cero (-0,01). Uso solo los 298 días con dato en el píxel exacto y calculo primero cada tortuga por separado, para combinar después los resultados. En ese cálculo solo entran las 5 tortugas con 20 días o más. Sin ese mínimo de días sale 0,12, y con los mismos 298 días el modelo de un solo paso da 0,21. El resultado depende mucho de qué tortugas entran.",
        "In a secondary analysis the mean effect is practically zero (-0.01). I use only the 298 days with data in the exact pixel and estimate each turtle separately first, then combine the results. Only the 5 turtles with 20 days or more enter that calculation. Without that minimum number of days it gives 0.12, and with the same 298 days the one-step model gives 0.21. The result depends heavily on which turtles are included."),
    "lim.4": (
        "En el ajuste por tortuga del modelo principal, 4 de las 11 salen negativas. No todas se comportan igual, y cada estimación individual es muy imprecisa.",
        "In the per-turtle estimates of the main model, 4 of the 11 are negative. They do not all behave in the same way, and each individual estimate is very imprecise."),
    "lim.5": ("La clorofila y la cercanía a la costa van juntas. No se pueden separar del todo.",
              "Chlorophyll and proximity to the coast go together. They cannot be fully separated."),
    "lim.6": ("El resultado describe qué sitios usaron. No dice por qué fueron allí.",
              "The result describes which sites they used. It does not say why they went there."),
    "lim.7": ("No incluyo la temperatura del mar.", "I do not include sea temperature."),
    "lim.8": (
        "Argos se equivoca en la posición entre 0,5 y 10 km aproximadamente, y ese error tiende a hacer que el efecto parezca menor. Para corregirlo añadí más error a propósito, medí cuánto bajaba el efecto y calculé hacia atrás cuánto valdría sin error (método SIMEX): pasa de 0,47 a 0,48. Esa cifra es orientativa. El cálculo usa tamaños de error medidos en otra especie, la tortuga carey, y supone errores iguales en todas direcciones. El error real es más irregular y a veces mucho mayor, así que la corrección podría quedarse corta. Aun así, la diferencia es pequeña frente a la incertidumbre del intervalo.",
        "Argos positions are off by roughly 0.5 to 10 km, and that error tends to make the effect look smaller. To correct for it, I deliberately added more error, measured how much the effect decreased and extrapolated back to what it would be without error (the SIMEX method): it goes from 0.47 to 0.48. That figure is only indicative. The calculation uses error sizes measured in another species, the hawksbill turtle, and assumes errors that are equal in all directions. The real error is more irregular and sometimes much larger, so the correction could be too small. Even so, the difference is small compared with the uncertainty of the interval."),
    "lim.9": (
        "Lo disponible es un círculo de tamaño fijo alrededor del sitio donde estaba la tortuga ese mismo día, no del sitio donde estaba el día anterior. Compara cada posición con su entorno, no con todo lo que la tortuga podría haber recorrido. Otra definición podría dar otro tamaño del efecto.",
        "What was available is a circle of fixed size around the place where the turtle was that same day, not around where it was the day before. It compares each position with its surroundings, not with everywhere the turtle could have travelled. Another definition could give a different effect size."),
    "lim.10": ("Los 7 días en celdas de tierra, muy costeros, quedan fuera.",
               "The 7 days on land cells, all very close to the coast, are excluded."),
    "lim.11": ("Quedan 14 días dudosos al final de dos seguimientos, un 2 % del total.",
               "Fourteen doubtful days remain at the end of two tracks, 2% of the total."),
    "lim.12": (
        "Copernicus retiró el 24 de noviembre de 2026 las versiones de clorofila que usé. Ya no se pueden volver a descargar, y la versión actual da valores distintos.",
        "On 24 November 2026, Copernicus withdrew the chlorophyll versions I used. They can no longer be downloaded, and the current version gives different values."),
    "lim.13": (
        "El análisis no se registró de antemano: algunas decisiones se cerraron después de ver resultados preliminares. Por eso muestro las variantes.",
        "The analysis was not preregistered: some decisions were settled after seeing preliminary results. This is why I show the variants."),
    "lim.14": (
        "No hay ningún día de abril, mayo ni junio, y 321 de las 624 posiciones diarias (el 51 %) son de noviembre y diciembre. El resultado describe sobre todo el final del año.",
        "There are no days from April, May or June, and 321 of the 624 daily positions (51%) are from November and December. The result mainly describes the end of the year."),
    "lim.15": (
        "El día y el lugar de la suelta condicionan dónde estuvo cada tortuga al principio. De las 624 posiciones, 148 (el 24 %) son de las dos primeras semanas tras la suelta. No he comprobado cuánto cambia el resultado sin ellas.",
        "The day and place of release influence where each turtle was at first. Of the 624 positions, 148 (24%) are from the first two weeks after release. I have not checked how much the result changes without them."),
    # ---- siguientes pasos
    "sig.titulo": ("Siguientes pasos", "Next steps"),
    "sig.texto": (
        "Buscaré más seguimientos de tortugas juveniles con una licencia compatible. Fijaré por escrito las reglas del nuevo análisis antes de ver sus resultados. También probaré a incluir la temperatura del mar.",
        "I will look for more tracks of juvenile turtles with a compatible licence. I will set down the rules of the new analysis in writing before seeing its results. I will also try including sea temperature."),
    # ---- explicaciones sencillas, glosario y capas del visor (2026-12-24)
    "mas.detalle": (
        "Más detalle",
        "More detail"),
    "clo.titulo": (
        "Qué es la clorofila y por qué la miro",
        "What chlorophyll is and why I look at it"),
    "clo.que": (
        "La clorofila es el pigmento verde de las plantas. En el mar la tiene el fitoplancton, unas algas microscópicas que flotan en el agua. Un satélite puede estimar cuánta hay por el color del mar.",
        "Chlorophyll is the green pigment in plants. At sea it is found in phytoplankton, microscopic algae that drift in the water. A satellite can estimate how much there is from the colour of the sea."),
    "clo.pista": (
        "Las tortugas bobas no comen fitoplancton. Lo comen animales muy pequeños, que a su vez alimentan a otros más grandes. Algunos de esos animales sí son comida para la tortuga. Por eso uso la clorofila como una pista indirecta de dónde puede haber alimento.",
        "Loggerhead turtles do not eat phytoplankton. Very small animals eat it, and they in turn feed larger ones. Some of those animals are food for the turtle. That is why I use chlorophyll as an indirect clue to where there may be food."),
    "clo.solo": (
        "Es solo una pista: más clorofila no asegura más comida.",
        "It is only a clue: more chlorophyll does not guarantee more food."),
    "clo.cadena": (
        "Del fitoplancton a la tortuga",
        "From phytoplankton to the turtle"),
    "clo.c1": (
        "Fitoplancton",
        "Phytoplankton"),
    "clo.c1.nota": (
        "Lo que estima el satélite",
        "What the satellite estimates"),
    "clo.c2": (
        "Animales muy pequeños",
        "Very small animals"),
    "clo.c2.nota": (
        "Comen fitoplancton",
        "They eat phytoplankton"),
    "clo.c3": (
        "Presas de la tortuga",
        "The turtle’s prey"),
    "clo.c3.nota": (
        "Por ejemplo, tunicados, moluscos o crustáceos",
        "For example, tunicates, molluscs or crustaceans"),
    "clo.c4": (
        "Tortuga boba",
        "Loggerhead turtle"),
    "clo.c4.nota": (
        "Lo que siguen las marcas",
        "What the tags track"),
    "clo.lim": (
        "Límites de la clorofila como pista:",
        "Limitations of chlorophyll as a clue:"),
    "clo.l1": (
        "Solo la superficie. El satélite ve la capa de arriba del mar, no las algas que están a más profundidad.",
        "Only the surface. The satellite sees the top layer of the sea, not the algae that are deeper down."),
    "clo.l2": (
        "Nubes. Tapan el mar y dejan días sin dato. Por eso uso una media de varios días, que ya no es el valor de un momento concreto.",
        "Clouds. They hide the sea and leave days with no data. That is why I use a mean over several days, which is no longer the value at one precise moment."),
    "clo.l3": (
        "Costa. Cerca de la costa, los sedimentos y otras sustancias del agua pueden confundir la estimación.",
        "Coast. Near the coast, sediment and other substances in the water can confuse the estimate."),
    "clo.l4": (
        "Tiempo y corrientes. Las presas pueden aparecer más tarde o en otro sitio que las algas.",
        "Time and currents. Prey may appear later than the algae, or in a different place."),
    "clo.l5": (
        "Sin datos de presas. Este trabajo no mide la comida de las tortugas.",
        "No prey data. This work does not measure the turtles’ food."),
    "mapa.simple": (
        "Cada punto es el sitio donde estuvo una tortuga un día. Son 11 tortugas jóvenes que llevaban un emisor localizado por satélite.",
        "Each dot is the place where one turtle was on one day. They are 11 young turtles that carried a transmitter located by satellite."),
    "res.simple.titulo": (
        "Qué significa que incluya «sin efecto»",
        "What it means that it includes “no effect”"),
    "res.simple": (
        "El intervalo reúne los valores del efecto medio que encajan razonablemente con los datos. Aquí caben dos posibilidades: que, de media, la clorofila no influya y que influya bastante. Por eso la respuesta no es «sí» ni «no», sino «todavía no lo sabemos». Habla de la media de las 11 tortugas: cada una puede comportarse de otra manera.",
        "The interval brings together the values of the mean effect that fit the data reasonably well. Two possibilities fit here: that, on average, chlorophyll has no influence, and that it has quite a lot. So the answer is neither “yes” nor “no”, but “we do not know yet”. It refers to the average of the 11 turtles: each one may behave differently."),
    "var.simple": (
        "Repetí el cálculo cambiando una decisión cada vez. En las 11 versiones, contando la principal, la tendencia media es positiva. Pero en 8 de ellas el intervalo incluye «sin efecto».",
        "I repeated the calculation, changing one decision each time. In all 11 versions, including the main one, the mean trend is positive. But in 8 of them the interval includes “no effect”."),
    "prod.simple": (
        "Hay varias formas de calcular la clorofila a partir del satélite. Probé otras y el resultado sigue siendo incierto: a veces el intervalo incluye «sin efecto» y a veces no.",
        "There are several ways of calculating chlorophyll from satellite data. I tried others and the result is still uncertain: sometimes the interval includes “no effect” and sometimes it does not."),
    "met.simple": (
        "Cada día comparo el sitio donde estuvo la tortuga con otros 10 sitios a los que podría haber ido, sorteados alrededor de ese mismo punto. Si suele estar donde hay más clorofila que en los otros, la estimación sale positiva.",
        "For each day I compare the place where the turtle was with 10 other places it could have gone to, drawn at random around that same point. If it tends to be where there is more chlorophyll than at the others, the estimate comes out positive."),
    "lim.s1": (
        "Son solo 11 tortugas y no se eligieron al azar. No representan a todas.",
        "There are only 11 turtles and they were not chosen at random. They do not represent all of them."),
    "lim.s2": (
        "La clorofila suele ser más alta cerca de la costa. No se puede separar del todo una cosa de la otra.",
        "Chlorophyll tends to be higher near the coast. The two cannot be fully separated."),
    "lim.s3": (
        "En otra comprobación, con menos días y solo 5 de las 11 tortugas, el efecto medio es prácticamente cero. Cambia mucho según qué tortugas entran.",
        "In another check, with fewer days and only 5 of the 11 turtles, the mean effect is practically zero. It changes a lot depending on which turtles are included."),
    "lim.s4": (
        "Algunas decisiones del análisis se cerraron después de ver resultados preliminares.",
        "Some decisions in the analysis were settled after seeing preliminary results."),
    "lim.s5": (
        "El resultado dice qué sitios usaron, no por qué.",
        "The result says which sites they used, not why."),
    "lim.s8": (
        "El análisis no distingue si la tortuga buscaba comida, descansaba o iba de paso. Todos los días cuentan igual, y eso puede diluir la relación con la clorofila.",
        "The analysis does not distinguish whether the turtle was looking for food, resting or passing through. Every day counts the same, and that may dilute the relationship with chlorophyll."),
    "lim.s6": (
        "No hay datos de abril a junio, y más de la mitad de los días son de noviembre y diciembre.",
        "There are no data from April to June, and more than half of the days are from November and December."),
    "lim.s7": (
        "El lugar de la suelta pudo influir en los primeros días de cada tortuga.",
        "The place of release may have influenced each turtle’s first days."),
    "tem.titulo": (
        "¿Por qué todavía no está la temperatura?",
        "Why is temperature not included yet?"),
    "tem.simple": (
        "La temperatura del mar también puede influir en dónde están las tortugas, y puede cambiar a la vez que la clorofila. Como no está en el modelo, parte de lo que parece efecto de la clorofila podría deberse a la temperatura.",
        "Sea temperature may also influence where the turtles are, and it can change along with chlorophyll. As it is not in the model, part of what looks like an effect of chlorophyll could be due to temperature."),
    "tem.porque": (
        "Todavía no la incluyo porque, con 11 tortugas, cada dato que se añade al modelo hace más difícil separar los efectos. Antes quiero fijar por escrito cómo entrará.",
        "I do not include it yet because, with 11 turtles, every variable added to the model makes the effects harder to separate. First I want to set down in writing how it will be included."),
    "tem.detalle": (
        "El producto de temperatura sin huecos de Copernicus Marine que he consultado tiene celdas de unos 5 km, frente a cerca de 1 km en la clorofila. Entre sitios cercanos de un mismo día la temperatura puede variar poco, y entonces el modelo casi no podría medir su efecto. Hay que comprobarlo antes de incluirla.",
        "The gap-free Copernicus Marine temperature product I have looked at has cells of about 5 km, compared with about 1 km for chlorophyll. Between nearby places on the same day the temperature may vary little, and the model would then hardly be able to measure its effect. This has to be checked before including it."),
    "sig.detalle": (
        "Las reglas dirán de antemano qué tortugas entran, qué producto de clorofila se usa para todas y cómo se añade la temperatura. El nuevo análisis irá aparte: las cifras de esta página no cambian.",
        "The rules will say in advance which turtles are included, which chlorophyll product is used for all of them and how temperature is added. The new analysis will be separate: the figures on this page do not change."),
    "glo.titulo": (
        "Glosario",
        "Glossary"),
    "fue.simple": (
        "Todos los datos son públicos. Las posiciones las publica VLIZ, la clorofila viene de Copernicus Marine y el relieve del fondo, de EMODnet. Aquí están las citas y licencias completas.",
        "All the data are public. The positions are published by VLIZ, chlorophyll comes from Copernicus Marine and seabed relief from EMODnet. The full citations and licences are given here."),
    "visor.capas": (
        "Qué es cada capa",
        "What each layer is"),
    "visor.capa.chl": (
        "Más oscuro, más clorofila. Es una pista de dónde hay más algas microscópicas, no un mapa de comida.",
        "Darker means more chlorophyll. It is a clue to where there are more microscopic algae, not a map of food."),
    "visor.capa.prof": (
        "Más oscuro, más profundo.",
        "Darker means deeper."),
    "visor.capas.marcas": (
        "Marcas: la posición de una tortuga en un día. El color y la forma dicen qué tortuga es.",
        "Marks: the position of one turtle on one day. The colour and shape tell you which turtle it is."),
    "visor.capas.clorofila": (
        "Clorofila: la media de todo el periodo en cada sitio. No es la que había el día en que pasó la tortuga.",
        "Chlorophyll: the mean over the whole period at each place. It is not what was there on the day the turtle passed."),
    "visor.capas.prof": (
        "Profundidad: el relieve del fondo del mar. Se usa para comparar sitios igual de profundos.",
        "Depth: the relief of the seabed. It is used to compare sites of equal depth."),
    "visor.capas.rayado": (
        "Rayado: mar sin dato de clorofila o de profundidad en esa vista. No significa que el valor sea cero.",
        "Hatching: sea with no chlorophyll or depth data in that view. It does not mean that the value is zero."),
    "visor.capas.puntos": (
        "Puntos numerados: aparecen al comparar. Son 10 sitios al azar a los que la tortuga podría haber ido ese día, no sitios donde estuvo.",
        "Numbered points: they appear when you compare. They are 10 random places the turtle could have gone to that day, not places where it was."),
    "visor.capas.nueve": (
        "Clorofila de 9 días: también aparece al comparar. Es la media de los días cercanos a esa fecha, la que usa el modelo.",
        "9-day chlorophyll: it also appears when you compare. It is the mean of the days around that date, the one the model uses."),
    "glo.argos": (
        "Argos",
        "Argos system"),
    "glo.argos.def": (
        "Sistema que localiza por satélite el emisor que lleva la tortuga.",
        "System that uses satellites to locate the transmitter carried by the turtle."),
    "glo.bati": (
        "Batimetría",
        "Bathymetry"),
    "glo.bati.def": (
        "Mapa de la profundidad del mar.",
        "Map of the depth of the sea."),
    "glo.boot": (
        "Bootstrap (remuestreo)",
        "Bootstrap"),
    "glo.boot.def": (
        "Repetir el cálculo muchas veces sorteando tortugas, para ver cuánto cambia el resultado.",
        "Repeating the calculation many times with turtles drawn at random, to see how much the result changes."),
    "glo.clo": (
        "Clorofila-a",
        "Chlorophyll-a"),
    "glo.clo.def": (
        "Pigmento verde que se usa para estimar cuánto fitoplancton hay.",
        "Green pigment used to estimate how much phytoplankton there is."),
    "glo.coef": (
        "Coeficiente",
        "Coefficient"),
    "glo.coef.def": (
        "Número que resume el efecto. Cero es «sin efecto»; positivo, más uso donde hay más clorofila.",
        "Number that summarises the effect. Zero is “no effect”; positive means more use where there is more chlorophyll."),
    "glo.fito": (
        "Fitoplancton",
        "Phytoplankton"),
    "glo.fito.def": (
        "Algas microscópicas que flotan en el mar.",
        "Microscopic algae that drift in the sea."),
    "glo.ic": (
        "Intervalo de confianza",
        "Confidence interval"),
    "glo.ic.def": (
        "Margen de incertidumbre de una estimación. Cuanto más ancho, menos precisa es.",
        "Margin of uncertainty around an estimate. The wider it is, the less precise the estimate."),
    "glo.juv": (
        "Juvenil",
        "Juvenile"),
    "glo.juv.def": (
        "Tortuga joven que todavía no es adulta.",
        "Young turtle that is not yet an adult."),
    "glo.disp": (
        "Punto disponible",
        "Available point"),
    "glo.disp.def": (
        "Sitio al azar al que la tortuga podría haber ido ese día.",
        "Random place the turtle could have gone to that day."),
    "glo.sel": (
        "Selección de hábitat",
        "Habitat selection"),
    "glo.sel.def": (
        "Usar unos sitios más que otros entre los que están al alcance.",
        "Using some places more than others among those within reach."),
    # ---- fuentes
    "fue.titulo": ("Fuentes y créditos", "Sources and credits"),
    "fue.posiciones": ("Posiciones", "Positions"),
    "fue.vliz": (
        "Posiciones de tortugas: derivadas del conjunto «Satellite-tracking of loggerhead sea turtles tracked from western Mediterranean», archivo del 14-06-2023, Flanders Marine Institute (VLIZ), https://doi.org/10.15468/fn5tgw, y Abalo-Morla et al. (2022), https://doi.org/10.1016/j.dib.2022.108432. Fuente bajo CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/); su ficha anota además ODbL. Modificado: filtrado de posiciones, una por animal y día, solo juveniles. El mapa y el visor contienen información de `posiciones.json` y `visor.json`, disponibles bajo ODbL 1.0 (https://opendatacommons.org/licenses/odbl/1-0/).",
        "Turtle positions: derived from the dataset “Satellite-tracking of loggerhead sea turtles tracked from western Mediterranean”, archive dated 14-06-2023, Flanders Marine Institute (VLIZ), https://doi.org/10.15468/fn5tgw, and Abalo-Morla et al. (2022), https://doi.org/10.1016/j.dib.2022.108432. Source under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/); its record also notes ODbL. Modified: positions filtered, one per animal per day, juveniles only. The map and the viewer contain information from `posiciones.json` and `visor.json`, which are made available under ODbL 1.0 (https://opendatacommons.org/licenses/odbl/1-0/)."),
    "fue.autores": ("Autores del conjunto: Belda, Tomás, Crespo-Picazo, Marco y Revuelta. Ni los autores, ni VLIZ, ni Copernicus Marine, ni EMODnet avalan este trabajo.",
                    "Dataset authors: Belda, Tomás, Crespo-Picazo, Marco and Revuelta. The authors, VLIZ, Copernicus Marine and EMODnet do not endorse this work."),
    "fue.chl": ("Clorofila", "Chlorophyll"),
    "fue.relieve": ("Relieve marino", "Seabed relief"),
    "fue.emodnet": (
        "Relieve marino derivado de EMODnet Digital Bathymetry (DTM 2024), EMODnet Bathymetry Consortium, https://doi.org/10.12770/cf51df64-56f9-4a99-b1aa-36b8d7b743a1, CC BY 4.0. Modificado: recortado, remuestreado y sombreado. No usar para navegar.",
        "Seabed relief derived from EMODnet Digital Bathymetry (DTM 2024), EMODnet Bathymetry Consortium, https://doi.org/10.12770/cf51df64-56f9-4a99-b1aa-36b8d7b743a1, CC BY 4.0. Modified: cropped, resampled and hillshaded. Not to be used for navigation."),
    "fue.ambiente": ("La tortuga, los peces y los fondos ilustrados no son datos. El relieve de EMODnet sí lo es.",
                     "The turtle, the fish and the illustrated backgrounds are not data. The EMODnet relief is."),
    "fue.codigo": ("Código", "Code"),
    "fue.ia.titulo": ("Uso de IA", "Use of AI"),
    "fue.ia": (
        "He usado Claude, de Anthropic, para ayudarme a escribir el código del análisis y de la web, redactar textos y crear los scripts que generan la tortuga, los peces y los fondos ilustrados. La pregunta del estudio y las decisiones sobre cómo abordarla y presentarla son mías. No he usado generadores de imágenes ni de modelos 3D.",
        "I used Claude, by Anthropic, to help me write the code for the analysis and the website, draft text, and create the scripts that generate the turtle, the fish and the illustrated backgrounds. The study question and the decisions on how to approach and present it are mine. I did not use image or 3D model generators."),
    "fue.licencia": ("Licencia CC BY 4.0: https://creativecommons.org/licenses/by/4.0/", "CC BY 4.0 licence: https://creativecommons.org/licenses/by/4.0/"),
    "fue.scripts": ("El análisis está hecho con scripts de Python y R.", "The analysis was carried out with Python and R scripts."),
    "fue.metodo": (
        "El modelo sigue el método de Muff, Signer y Fieberg (2020), https://doi.org/10.1111/1365-2656.13087. La forma de definir lo disponible influye en el resultado: ver Northrup et al. (2013), https://doi.org/10.1890/12-1688.1. Los tamaños del error de Argos son de Hoenner et al. (2012), https://doi.org/10.1371/journal.pone.0040713. El máximo de velocidad de 5 km/h coincide con el usado por Cardona et al. (2005), https://doi.org/10.1007/s00227-005-1578-9, con tortugas de 37 a 49 cm de caparazón recto en el Mediterráneo occidental. El de 10 km/h, que probé solo al filtrar posiciones, no en el modelo, coincide con el de Abecassis et al. (2013), https://doi.org/10.1371/journal.pone.0073274, en el Pacífico Norte.",
        "The model follows the method of Muff, Signer and Fieberg (2020), https://doi.org/10.1111/1365-2656.13087. How availability is defined affects the result: see Northrup et al. (2013), https://doi.org/10.1890/12-1688.1. The Argos error sizes are from Hoenner et al. (2012), https://doi.org/10.1371/journal.pone.0040713. The maximum speed of 5 km/h matches the one used by Cardona et al. (2005), https://doi.org/10.1007/s00227-005-1578-9, with turtles of 37 to 49 cm straight carapace length in the western Mediterranean. The 10 km/h one, which I tried only when filtering positions, not in the model, matches that of Abecassis et al. (2013), https://doi.org/10.1371/journal.pone.0073274, in the North Pacific."),
    "fue.licencia.titulo": ("Licencia", "Licence"),
    # ---- privacidad
    "priv.titulo": ("Privacidad", "Privacy"),
    "error.titulo": ("Esta página no existe", "This page does not exist"),
    "fue.propia": (
        "Los textos, las imágenes y la tortuga de esta web están bajo CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Autor: Daniel Muñoz de la Cámara. Los mapas y los datos conservan además la licencia y la atribución de sus fuentes, indicadas arriba. Las imágenes con posiciones contienen información de posiciones.json, disponible bajo ODbL 1.0 (https://opendatacommons.org/licenses/odbl/1-0/). El código propio está bajo la licencia MIT.",
        "The text, images and turtle on this website are under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Author: Daniel Muñoz de la Cámara. The maps and data also keep the licence and attribution of their sources, given above. The images showing positions contain information from posiciones.json, available under ODbL 1.0 (https://opendatacommons.org/licenses/odbl/1-0/). The website’s own code is under the MIT licence."),
    "priv.web": (
        "Esta web no usa cookies ni analítica, y no tiene formularios ni cuentas. Si eliges idioma con los botones, tu navegador lo recuerda. Al abrir el visor, también guarda por dónde ibas en el artículo, hasta que cierras la pestaña. Esos datos no salen de tu dispositivo y puedes borrarlos desde el navegador.",
        "This website uses no cookies or analytics, and has no forms or accounts. If you choose a language with the buttons, your browser remembers it. When you open the viewer, it also stores your place in the article until you close the tab. That information never leaves your device, and you can delete it from your browser."),
    "priv.github": (
        "La web está alojada en GitHub Pages. GitHub registra la dirección IP de cada visitante por seguridad y es responsable de ese registro. GitHub no indica un plazo concreto de conservación. Puede tratar los datos fuera de la Unión Europea, también en Estados Unidos, con las garantías que explica en su declaración de privacidad: https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement",
        "This website is hosted on GitHub Pages. GitHub logs each visitor’s IP address for security and is the controller of that log. GitHub does not state a specific retention period. It may process the data outside the European Union, including in the United States, with the safeguards explained in its privacy statement: https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement"),
    "priv.contacto": (
        "Responsable de esta web: Daniel Muñoz de la Cámara. Contacto: LinkedIn, https://www.linkedin.com/in/daniel-munoz-dlc/. Si me escribes, uso tu nombre, tu perfil y tu mensaje solo para responderte. La base es mi interés legítimo en contestar a quien me escribe. El mensaje pasa por LinkedIn, que trata esos datos según su propia política de privacidad. Yo los conservo mientras dure la conversación. Puedes pedirme acceder a ellos, corregirlos, borrarlos, limitar su uso u oponerte. Para el registro de GitHub, dirígete a GitHub. También puedes reclamar ante la Agencia Española de Protección de Datos: https://www.aepd.es/",
        "Controller of this website: Daniel Muñoz de la Cámara. Contact: LinkedIn, https://www.linkedin.com/in/daniel-munoz-dlc/. If you write to me, I use your name, profile and message only to reply. The legal basis is my legitimate interest in answering people who write to me. The message goes through LinkedIn, which processes that data under its own privacy policy. I keep it for as long as the conversation lasts. You can ask me to access, correct or delete it, to restrict its use, or object to it. For the GitHub log, contact GitHub. You can also complain to the Spanish Data Protection Agency (AEPD): https://www.aepd.es/"),
}

# Créditos obligatorios y citas: iguales en los dos idiomas.
FIJOS = {
    "credito.copernicus": "Generated using E.U. Copernicus Marine Service Information; https://doi.org/10.48670/moi-00299; https://doi.org/10.48670/moi-00300",
    "cita.articulo": "Abalo-Morla, S., Belda, E. J., Tomás, J., Crespo-Picazo, J. L., Marco, A., & Revuelta, O. (2022). Satellite-tracking dataset of loggerhead sea turtles tracked from western Mediterranean. Data in Brief, 43, 108432. https://doi.org/10.1016/j.dib.2022.108432",
    "autor": "Daniel Muñoz de la Cámara",
}

# Textos que no estaban en el documento aprobado (o que cambian su forma).
NUEVOS = {
    "portada.datos", "res.unidad", "lim.14", "lim.15", "lim.s6", "lim.s7", "lim.s8", "met.1", "fue.metodo", "met.2", "lim.2", "lim.3", "lim.8", "lim.9",
    "mas.detalle", "clo.titulo", "clo.que", "clo.pista", "clo.solo", "clo.cadena",
    "clo.c1", "clo.c1.nota", "clo.c2", "clo.c2.nota", "clo.c3", "clo.c3.nota",
    "clo.c4", "clo.c4.nota", "clo.lim", "clo.l1", "clo.l2", "clo.l3",
    "clo.l4", "clo.l5", "mapa.simple", "res.simple.titulo", "res.simple", "var.simple",
    "prod.simple", "met.simple", "lim.s1", "lim.s2", "lim.s3", "lim.s4",
    "lim.s5", "tem.titulo", "tem.simple", "tem.porque", "tem.detalle", "sig.detalle",
    "glo.titulo", "fue.simple", "visor.capas", "visor.capa.chl", "visor.capa.prof", "visor.capas.marcas",
    "visor.capas.clorofila", "visor.capas.prof", "visor.capas.rayado", "visor.capas.puntos", "visor.capas.nueve", "glo.argos",
    "glo.argos.def", "glo.bati", "glo.bati.def", "glo.boot", "glo.boot.def", "glo.clo",
    "glo.clo.def", "glo.coef", "glo.coef.def", "glo.fito", "glo.fito.def", "glo.ic",
    "glo.ic.def", "glo.juv", "glo.juv.def", "glo.disp", "glo.disp.def", "glo.sel",
    "glo.sel.def",
    "fue.ambiente", "fue.ia.titulo", "fue.ia", "visor.nombres", "visor.historia", "visor.invita", "visor.invita.texto", "visor.abrir", "visor.panel", "visor.ocultar", "visor.mostrar", "visor.lista.ayuda",
    "visor.todas", "visor.ninguna", "visor.ver", "visor.diaadia", "visor.hueca", "visor.volver", "visor.comparar", "visor.cerrar",
    "visor.acercar", "visor.alejar", "visor.encuadrar", "visor.credito", "visor.teclado",
    "entrada.boton", "fosa.alt", "og.alt", "fue.licencia.titulo", "fue.propia",
    "error.titulo", "portada.codigo", "priv.titulo", "priv.web", "priv.github", "priv.contacto",
    "visor.radio", "sig.titulo", "sig.texto",
    "etapa.early juvenile", "etapa.late juvenile", "fondo.alt", "fondo.metodo",
    "fondo.titulo", "graf.alt", "graf.grafico", "graf.valor", "graf.variante", "mapa.lineal", "mapa.sindato",
    "met.disponibles", "met.esquema", "met.radio", "met.usado", "mov.activar", 
    "mov.pausar", "nav.articulo", "nav.etiqueta", "nav.fuentes", "nav.idioma", "nav.metodo", "nav.resultado",
    "nav.saltar", "nav.visor", "origen.collected at nest", "origen.driftnet bycatch",
    "origen.recovered at rescue centre", "origen.trawler bycatch", "portada.corta",
    "portada.relieve", "res.frase", "res.leer", "res.mas", "res.menos", "res.productos.titulo", "tort.abrir", "tort.alt",
    "tort.ayuda", "tort.dias", "tort.once", "tort.todas", "var.titulo", "visor.anterior", "visor.aviso",
    "visor.chl", "visor.chl9", "visor.clase", "visor.clase.nota", "visor.curvo", "visor.de", "visor.dia",
    "visor.disponible", "visor.enlace", "visor.entrada", "visor.estudio", "visor.etapa", "visor.ficha",
    "visor.ficha.nota", "visor.fondo", "visor.fuera", 
    "visor.mapa.alt", "visor.meta.descripcion", "visor.meta.titulo",
    "visor.metros", "visor.origen", "visor.peso", "visor.prof", "visor.punto", "visor.puntos", "visor.recto",
    "visor.seguimiento", "visor.sexo", "visor.siguiente", "visor.sindato", "visor.sindatos", "visor.sinjs", "visor.tabla",
    "visor.titulo", "visor.toca", "visor.usada",
    "nav.corto", "nav.menu", "visor.leyenda", "visor.ordenador", "visor.ordenador.cerrar",
}

# Gráfico de variantes: clave de la etiqueta, estimación, extremo inferior, extremo superior (como en el informe).
VARIANTES = [
    ("graf.principal", "0.47", "-0.04", "1.00"), ("graf.corte", "0.43", "0.03", "0.84"),
    ("graf.parada", "0.47", "-0.04", "0.99"), ("graf.pequena", "0.39", "-0.08", "0.86"),
    ("graf.grande", "0.48", "0.12", "0.87"), ("graf.p5", "0.54", "-0.01", "1.10"),
    ("graf.p20", "0.33", "-0.08", "0.78"), ("graf.huecos", "0.24", "0.02", "0.51"),
    ("graf.costa", "0.46", "-0.06", "1.02"), ("graf.precisas", "0.52", "-0.00", "1.07"),
    ("graf.tope", "0.42", "-0.21", "1.04"),
]
