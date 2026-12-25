"""
Color y forma de cada tortuga: los mismos en el visor y en la imagen que lleva a él.

Con 11 tortugas el color no basta. Las formas se repiten solo entre colores muy distintos, y el nombre va siempre escrito.
`tests/test_web.py` comprueba que los colores se distinguen también con daltonismo.
"""
_FORMAS = {  # trazado SVG centrado en 0,0 y de radio 1, más o menos con la misma superficie
    "circulo": "M.95 0A.95 .95 0 1 1-.95 0A.95 .95 0 1 1 .95 0Z",
    "cuadrado": "M-.85-.85H.85V.85H-.85Z",
    "triangulo": "M0-1.15 1.12 .85H-1.12Z",
    "rombo": "M0-1.25 1.25 0 0 1.25-1.25 0Z",
    "invertido": "M0 1.15 1.12-.85H-1.12Z",
    "cruz": "M-.42-1.15H.42V-.42H1.15V.42H.42V1.15H-.42V.42H-1.15V-.42H-.42Z",
}
_TORTUGAS = {
    "Ali": ("#9d2700", "rombo"), "Cuqui": ("#14ffeb", "invertido"), "Kika": ("#d8eb27", "circulo"),
    "Luisa": ("#b1769d", "cruz"), "NuevaVicenta": ("#9db1ff", "rombo"), "Nueve": ("#d84e14", "triangulo"),
    "Princess": ("#0062d8", "circulo"), "Seis": ("#62004e", "cuadrado"), "Theworld": ("#764e76", "invertido"),
    "Vistamar": ("#eb9d89", "cuadrado"), "Wonder": ("#27149d", "triangulo"),
}
COLOR = {n: c for n, (c, _) in _TORTUGAS.items()}
FORMA = {n: _FORMAS[f] for n, (_, f) in _TORTUGAS.items()}
