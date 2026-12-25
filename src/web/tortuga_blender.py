"""Modela la tortuga boba de la portada desde cero y la exporta.

Lee: nada (sin modelos ni texturas descargados).
Escribe: tortuga.glb y tortuga.webp en la carpeta SALIDA.
Uso: se ejecuta dentro de Blender 5.3 (editor de scripts o MCP for Blender en
     modo seguro), cambiando antes SALIDA_AQUI por la carpeta de salida.
OJO: borra todos los objetos, mallas y materiales de la escena abierta; usar un archivo nuevo.
En Blender la cabeza mira a -Y y arriba es +Z; en glTF pasan a +Z y +Y.
"""
import math

import bmesh
import bpy

SALIDA = "SALIDA_AQUI"
if "/" not in SALIDA.replace("\\", "/"):
    raise ValueError("Pon en SALIDA la carpeta de salida, con su ruta completa")

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
for m in list(bpy.data.meshes):
    bpy.data.meshes.remove(m)
for m in list(bpy.data.materials):
    bpy.data.materials.remove(m)


def lineal(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def material(nombre, hexa):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    b = [n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"][0]
    rgb = [lineal(int(hexa[i:i + 2], 16) / 255) for i in (0, 2, 4)]
    b.inputs["Base Color"].default_value = (rgb[0], rgb[1], rgb[2], 1)
    b.inputs["Roughness"].default_value = 0.8
    b.inputs["Metallic"].default_value = 0
    return m


CAP, SUT, PIEL, CLARO = 0, 1, 2, 3
MATS = [material("caparazon", "9A4A22"), material("suturas", "5E2A14"),
        material("piel", "B9854A"), material("claro", "E3CC8F")]


def objeto(nombre, piezas, pos=(0, 0, 0)):
    """Une piezas (vertices, caras, materiales) en un objeto facetado."""
    V, F, M = [], [], []
    for v, f, m in piezas:
        n = len(V)
        V += v
        F += [tuple(i + n for i in c) for c in f]
        M += m if isinstance(m, list) else [m] * len(f)
    me = bpy.data.meshes.new(nombre)
    me.from_pydata(V, [], F)
    for m in MATS:
        me.materials.append(m)
    for p, m in zip(me.polygons, M):
        p.material_index = m
        p.use_smooth = False
    me.update()
    o = bpy.data.objects.new(nombre, me)
    o.location = pos
    bpy.context.scene.collection.objects.link(o)
    return o


def interp(xs, ys, x):
    for i in range(len(xs) - 1):
        if x <= xs[i + 1]:
            t = (x - xs[i]) / (xs[i + 1] - xs[i])
            return ys[i] + t * (ys[i + 1] - ys[i])
    return ys[-1]


# --- Caparazon: contorno acorazonado, mitad izquierda (+X), t = 0 delante, 1 detras
TX = [0, .10, .22, .36, .50, .64, .78, .90, 1]
OX = [.0, .19, .33, .405, .415, .37, .27, .13, .0]
OY = [-.47, -.455, -.38, -.23, -.06, .13, .32, .46, .53]


def suave(ys, t):
    """Catmull-Rom sobre TX, para que el contorno no tenga picos."""
    i = max(k for k in range(len(TX) - 1) if TX[k] <= t + 1e-9)
    p0, p1 = ys[max(i - 1, 0)], ys[i]
    p2, p3 = ys[i + 1], ys[min(i + 2, len(ys) - 1)]
    u = (t - TX[i]) / (TX[i + 1] - TX[i])
    return .5 * (2 * p1 + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u
                 + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3)


def borde(t, k=1.0):
    return (suave(OX, t) * k, suave(OY, t) * k + .015 * (1 - k))


ANG = []
for i in range(201):
    bx, by = borde(i / 200)
    ANG.append((math.atan2(max(bx, 0), -by), math.hypot(bx, by)))


def cupula(x, y):
    a = math.atan2(abs(x), -y)
    r = math.hypot(x, y) / interp([p[0] for p in ANG], [p[1] for p in ANG], a)
    quilla = .014 * max(0, 1 - abs(x) / .07) * max(0, 1 - r)
    return .215 * max(0, 1 - min(r, 1) ** 2.3) ** .8 + quilla


def espejo(P):
    return [(-x, y) for x, y in reversed(P)]


def escudo(P, alto=.012, junta=.007):
    """Escudo: canto oscuro, bisel y meseta con el centro levantado."""
    cx = sum(p[0] for p in P) / len(P)
    cy = sum(p[1] for p in P) / len(P)
    n = len(P)
    v = []
    for corte, dz in ((junta, -.006), (junta + .006, alto), (None, alto + .007)):
        for x, y in P:
            d = math.hypot(x - cx, y - cy)
            k = .42 if corte is None else max(.3, 1 - corte / d)
            qx, qy = cx + (x - cx) * k, cy + (y - cy) * k
            v.append((qx, qy, cupula(qx, qy) + dz))
    v.append((cx, cy, cupula(cx, cy) + alto + .011))
    f, m = [], []
    for a in (0, n):
        for i in range(n):
            j = (i + 1) % n
            f.append((a + i, a + j, a + n + j, a + n + i))
            m.append(SUT if a == 0 else CAP)
    for i in range(n):
        f.append((2 * n + i, 2 * n + (i + 1) % n, 3 * n))
        m.append(CAP)
    area = sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n))
    if area < 0:
        f = [tuple(reversed(c)) for c in f]
    return v, f, m


K = .84                                             # limite interior de los marginales
caras = []
lados = [-.375, -.235, -.075, .095, .255, .43]      # juntas entre vertebrales
semi = [.075, .070, .070, .066, .058, .040]
medio = [-.305, -.155, .010, .175, .335]            # vertices laterales
ancho = [.125, .130, .125, .112, .090]
TS = [.0, .215, .375, .515, .655, .82, 1.0]         # donde cada junta toca el borde
for i in range(5):                                  # 5 vertebrales
    P = [(semi[i], lados[i]), (ancho[i], medio[i]), (semi[i + 1], lados[i + 1])]
    caras.append(escudo(P + espejo(P), .015))
for i in range(5):                                  # 5 pares de costales
    if i == 0:
        dentro = [(ancho[0], medio[0]), (semi[0], lados[0])]
        t0 = .085
    else:
        dentro = [(ancho[i], medio[i]), (semi[i], lados[i]), (ancho[i - 1], medio[i - 1])]
        t0 = TS[i]
    fuera = [borde(t0 + (TS[i + 1] - t0) * k / 3, K) for k in range(4)]
    P = dentro + fuera
    caras += [escudo(P), escudo(espejo(P))]
P = [(semi[0], lados[0]), borde(.085, K), borde(.085)]          # nucal
caras.append(escudo(P + espejo(P), .008))
P = [(ancho[4], medio[4]), borde(.82, K), borde(.91, K), (semi[5], lados[5])]
caras += [escudo(P, .010), escudo(espejo(P), .010)]             # supracaudales
for i in range(12):                                 # 12 pares de marginales
    a, b = .085 + .915 * i / 12, .085 + .915 * (i + 1) / 12
    P = [borde(a, K), borde(a), borde(b), borde(b, K)]
    if i == 11:
        P = [borde(a, K), borde(a), (.004, .53), (.004, borde(1, K)[1])]
    caras += [escudo(P, .007, .005), escudo(espejo(P), .007, .005)]

# Fondo oscuro de las juntas, canto y plastron
N = 40
aro = [borde(2 * i / N) for i in range(N // 2 + 1)]
aro = aro + [(-x, y) for x, y in aro[-2:0:-1]]
v, f, m = [], [], []
anillos = [(1, .0, 0), (.92, 1, 0), (.75, 1, 0), (.5, 1, 0), (.25, 1, 0)]
for k, c, _ in anillos:
    v += [(x * k, y * k, (cupula(x * k, y * k) if c else 0) - .004) for x, y in aro]
v.append((0, 0, cupula(0, 0) - .004))
for a in range(4):
    for i in range(N):
        j = (i + 1) % N
        f.append((a * N + i, a * N + j, (a + 1) * N + j, (a + 1) * N + i))
        m.append(SUT)
for i in range(N):
    f.append((4 * N + i, 4 * N + (i + 1) % N, 5 * N))
    m.append(SUT)
n0 = len(v)
for k, z in ((.97, -.035), (.80, -.085), (.45, -.105)):
    v += [(x * k, y * k, z) for x, y in aro]
v.append((0, 0, -.108))
for a, (s, e) in enumerate(((0, n0), (n0, n0 + N), (n0 + N, n0 + 2 * N))):
    for i in range(N):
        j = (i + 1) % N
        f.append((s + j, s + i, e + i, e + j))
        m.append(CLARO)
for i in range(N):
    f.append((n0 + 2 * N + (i + 1) % N, n0 + 2 * N + i, n0 + 3 * N))
    m.append(CLARO)
caras.append((v, f, m))


def tubo(secciones, mats, lados_n=10, tapa=True):
    """Superficie por secciones: (centro, eje lateral, eje vertical)."""
    v, f, m = [], [], []
    for c, a, b in secciones:
        for i in range(lados_n):
            t = 2 * math.pi * i / lados_n
            v.append(tuple(c[k] + a[k] * math.cos(t) + b[k] * math.sin(t) for k in range(3)))
    for s in range(len(secciones) - 1):
        for i in range(lados_n):
            j = (i + 1) % lados_n
            q = (s * lados_n + i, s * lados_n + j, (s + 1) * lados_n + j, (s + 1) * lados_n + i)
            f.append(q)
            m.append(mats(s, i))
    if tapa:
        for s, orden in ((0, -1), (len(secciones) - 1, 1)):
            f.append(tuple(range(s * lados_n, (s + 1) * lados_n))[::orden])
            m.append(mats(s, 0))
    return v, f, m


def anillo(y, rx, rz, z=0.0, x=0.0):
    return ((x, y, z), (rx, 0, 0), (0, 0, rz))


def mat_cuello(s, i):
    return PIEL if i < 6 else CLARO


def mat_piel(s, i):
    return PIEL


# Cuello, hombros y cola (fijos al cuerpo). El eje va de detras a delante.
caras.append(tubo([anillo(-.20, .23, .075, -.02), anillo(-.36, .20, .085, -.01),
                   anillo(-.47, .115, .080, .005), anillo(-.56, .088, .070, .012)],
                  mat_cuello, 12))
caras.append(tubo([anillo(.585, .012, .012, -.045), anillo(.52, .032, .026, -.045),
                   anillo(.40, .06, .04, -.045)], mat_piel, 8))
cuerpo = objeto("cuerpo", caras)

# --- Cabeza: grande y ancha, con pico y placas. Pivote en la nuca.
S = [(.05, .080, .062, .0), (-.01, .104, .080, .002), (-.08, .122, .092, .004),
     (-.15, .118, .088, .002), (-.21, .092, .070, -.006), (-.255, .060, .050, -.016),
     (-.285, .026, .030, -.028)]


def mat_cabeza(s, i):
    if s >= 5:
        return CLARO                                # pico
    if 7 <= i <= 10:
        return CLARO                                # garganta
    if 1 <= i <= 4 and s in (1, 2, 3):
        return CAP                                  # placas de la coronilla
    return PIEL


piezas = [tubo([anillo(y, a, b, z) for y, a, b, z in S], mat_cabeza, 12)]
for lado in (1, -1):                                # ojos
    c = (lado * .098, -.178, .030)
    v = [(c[0] + lado * .012, c[1], c[2])]
    v += [(c[0] - lado * .004, c[1] + .023 * math.cos(math.pi * k / 3),
           c[2] + .019 * math.sin(math.pi * k / 3)) for k in range(6)]
    f = [(0, 1 + k, 1 + (k + 1) % 6) for k in range(6)]
    piezas.append((v, f if lado < 0 else [tuple(reversed(q)) for q in f], SUT))
cabeza = objeto("cabeza", piezas, (0, -.55, .015))


# --- Aletas: perfil por secciones a lo largo de una linea curva.
def aleta(linea, cuerda, grosor, lado, unas):
    secs = []
    n = len(linea)
    for k in range(n):
        a, b = linea[max(k - 1, 0)], linea[min(k + 1, n - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dy)
        px, py = -dy / d * cuerda[k] / 2, dx / d * cuerda[k] / 2
        x, y, z = linea[k]
        secs.append(((lado * x, y, z), (lado * px, py, 0), (0, 0, grosor[k] / 2)))

    def mats(s, i):
        if i >= 5:
            return CLARO                            # cara inferior
        if s in (0, n - 2):
            return PIEL
        return CAP if i in (1, 2, 3) else PIEL      # centro pardo, margen claro

    v, f, m = tubo(secs, mats, 10)
    if lado > 0:
        f = [tuple(reversed(c)) for c in f]
    piezas = [(v, f, m)]
    for k in unas:                                  # unas en el borde de ataque
        c, e, _ = secs[k]
        ax, ay = c[0] - e[0], c[1] - e[1]
        L = math.hypot(e[0], e[1])
        ux, uy = -e[0] / L, -e[1] / L
        w = [(ax - ux * .012 - uy * .014, ay - uy * .012 + ux * .014, c[2] + .004),
             (ax - ux * .012 + uy * .014, ay - uy * .012 - ux * .014, c[2] + .004),
             (ax - ux * .012, ay - uy * .012, c[2] + .018),
             (ax + ux * .016, ay + uy * .016, c[2])]
        piezas.append((w, [(0, 1, 3), (1, 2, 3), (2, 0, 3), (0, 2, 1)], CLARO))
    return piezas


DEL = [(-.05, .03, 0), (.06, -.035, .004), (.17, -.085, .010), (.28, -.095, .014),
       (.39, -.055, .012), (.49, .03, .006), (.57, .14, -.004), (.625, .26, -.016),
       (.645, .335, -.024)]
DEL_C = [.12, .150, .170, .182, .172, .150, .118, .072, .018]
DEL_G = [.070, .066, .058, .048, .038, .030, .022, .014, .005]
TRA = [(-.04, -.03, 0), (.05, .035, 0), (.12, .10, -.004), (.175, .175, -.010),
       (.205, .25, -.018), (.215, .30, -.024)]
TRA_C = [.09, .115, .145, .155, .120, .035]
TRA_G = [.050, .044, .034, .024, .015, .005]

partes = {}
for nombre, lado in (("izq", 1), ("der", -1)):
    partes["del_" + nombre] = objeto("aleta_del_" + nombre, aleta(DEL, DEL_C, DEL_G, lado, (3, 4)),
                                     (lado * .25, -.30, -.045))
    partes["tras_" + nombre] = objeto("aleta_tras_" + nombre, aleta(TRA, TRA_C, TRA_G, lado, (2,)),
                                      (lado * .19, .33, -.050))

# Pose: media brazada, con asimetria leve
partes["del_izq"].rotation_euler = (0, math.radians(10), math.radians(-7))
partes["del_der"].rotation_euler = (0, math.radians(8), math.radians(-6))
partes["tras_izq"].rotation_euler = (0, math.radians(6), math.radians(6))
partes["tras_der"].rotation_euler = (0, math.radians(-4), math.radians(-12))
cabeza.rotation_euler = (math.radians(-4), 0, math.radians(7))

# Normales hacia fuera
for o in bpy.context.scene.objects:
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
tris = 0
for o in bpy.context.scene.objects:
    o.data.calc_loop_triangles()
    tris += len(o.data.loop_triangles)
print("triangulos", tris)

# Sin normales: el visor las calcula por cara (facetado) y el archivo pesa menos.
bpy.ops.export_scene.gltf(filepath=SALIDA + "/tortuga.glb", export_format="GLB", export_yup=True,
                          export_animations=False, export_cameras=False, export_lights=False,
                          export_texcoords=False, export_normals=False, export_extras=False)

# --- Imagen de reserva: misma camara y luz que la portada
esc = bpy.context.scene
e, g, dist = math.radians(55), math.radians(30), 4.45
cam = bpy.data.objects.new("camara", bpy.data.cameras.new("camara"))
cam.data.angle = math.radians(25)
cam.location = (math.sin(g) * math.cos(e) * dist, math.cos(g) * math.cos(e) * dist, math.sin(e) * dist)
cam.rotation_euler = (math.radians(35), 0, math.radians(180) - g)
esc.collection.objects.link(cam)
esc.camera = cam
sol = bpy.data.objects.new("sol", bpy.data.lights.new("sol", "SUN"))
sol.data.energy = 2.3
sol.data.angle = .15
sol.rotation_euler = (math.radians(45), 0, math.radians(100))
esc.collection.objects.link(sol)
if esc.world is None:
    esc.world = bpy.data.worlds.new("mundo")
esc.world.use_nodes = True
for n in esc.world.node_tree.nodes:
    if n.type == "BACKGROUND":
        n.inputs[0].default_value = (.80, .90, .93, 1)
        n.inputs[1].default_value = .6
r = esc.render
r.resolution_x = r.resolution_y = 1040
r.film_transparent = True
r.image_settings.file_format = "WEBP"
r.image_settings.color_mode = "RGBA"
r.image_settings.quality = 80
esc.view_settings.view_transform = "Standard"
r.filepath = SALIDA + "/tortuga.webp"
bpy.ops.render.render(write_still=True)
print("listo", r.engine)
