"""Render del vídeo Reox Lab «poleas-polispasto» (1080×1920, 30 fps, 45,000 s).

Escena de taller dibujada con PIL: viga puente, polipasto de 12 tramos con
poleas que giran según la cuerda recogida, motor de 50 kg que sube,
contrapeso de 5 kg que baja, marcadores fluyendo por la cuerda, vectores de
tensión, medidores vivos y gráficas ligadas al modelo de modelo.py.
La tarjeta final es el activo canónico exacto, compuesto sin tocar.
"""

import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from modelo import (  # noqa: E402
    distancia_cuerda,
    fuerza_real,
    peso,
    tabla_contraste,
    tension_ideal,
    trabajo_ideal,
)

W, H, FPS, DUR = 1080, 1920, 30, 45.0
BASE = Path(__file__).resolve().parent
VINO = (128, 0, 30)
DORADO = (204, 167, 87)
CARBON = (19, 19, 21)
CREMA = (245, 238, 225)
GRIS = (170, 172, 180)
VERDE = (92, 209, 138)
ROJO = (255, 96, 84)
AZUL = (96, 180, 255)
CUERDA = (232, 214, 170)

FUENTES = {}


def fuente(tam, peso_f="ExtraBold"):
    """Devuelve una fuente Montserrat del tamaño y peso pedidos (con caché)."""
    clave = (tam, peso_f)
    if clave not in FUENTES:
        f = ImageFont.truetype("/home/rixuko/.fonts/Montserrat-Variable.ttf", tam)
        try:
            f.set_variation_by_name(peso_f)
        except Exception:
            pass
        FUENTES[clave] = f
    return FUENTES[clave]


def coma(x, dec=1):
    """Formatea un número con coma decimal española y separador de miles fino."""
    import decimal
    q = decimal.Decimal(1).scaleb(-dec)
    v = decimal.Decimal(str(x)).quantize(q, rounding=decimal.ROUND_HALF_UP)
    s = f"{v:,.{dec}f}".replace(",", " ").replace(".", ",")
    return s


def texto_c(d, xy, s, tam, color=CREMA, peso_f="ExtraBold", ancla="mm"):
    """Dibuja texto centrado (ancla mm por defecto) con sombra suave."""
    x, y = xy
    d.text((x + 2, y + 3), s, font=fuente(tam, peso_f), fill=(0, 0, 0), anchor=ancla)
    d.text((x, y), s, font=fuente(tam, peso_f), fill=color, anchor=ancla)


def panel(d, caja, radio=28, relleno=(28, 26, 34, 235), borde=DORADO, ancho=3):
    """Dibuja un panel redondeado semitransparente con borde dorado."""
    d.rounded_rectangle(caja, radius=radio, fill=relleno, outline=borde, width=ancho)


def fondo(t):
    """Fondo del taller: degradado carbón-vino, ventanales, columnas y suelo.

    t es el tiempo en segundos; el parallax leve desplaza los ventanales.
    """
    img = _GRADIENTE.copy()
    d = ImageDraw.Draw(img, "RGBA")
    # ventanales con luz de tarde y marcos
    desp = int(10 * math.sin(t * 0.15))
    for i in range(4):
        x0 = 40 + i * 265 + desp
        d.rounded_rectangle([x0, 330, x0 + 220, 780], radius=14, fill=(52, 66, 88, 200))
        d.rounded_rectangle([x0, 330, x0 + 220, 780], radius=14, outline=(90, 100, 120), width=5)
        d.line([(x0 + 110, 330), (x0 + 110, 780)], fill=(90, 100, 120), width=5)
        d.line([(x0, 555), (x0 + 220, 555)], fill=(90, 100, 120), width=5)
        for j in range(3):
            d.polygon([(x0 + 20 + j * 60, 780), (x0 + 90 + j * 60, 780),
                       (x0 + 190 + j * 60, 330), (x0 + 150 + j * 60, 330)], fill=(255, 220, 150, 26))
    # columnas laterales con remaches
    for x0 in (0, W - 64):
        d.rectangle([x0, 300, x0 + 64, 1500], fill=(44, 42, 52))
        d.rectangle([x0, 300, x0 + 10, 1500], fill=(70, 66, 80))
        for y in range(360, 1480, 110):
            d.ellipse([x0 + 24, y, x0 + 40, y + 16], fill=(110, 106, 120))
    # suelo en perspectiva con juntas y reflejo
    d.polygon([(0, 1500), (W, 1500), (W, H), (0, H)], fill=(34, 32, 40))
    for i in range(-4, 9):
        d.line([(540 + i * 60, 1500), (540 + i * 190, H)], fill=(58, 56, 68), width=4)
    for k in range(5):
        y = 1540 + k * k * 18 + k * 42
        if y < H:
            d.line([(0, y), (W, y)], fill=(58, 56, 68), width=4)
    d.ellipse([180, 1560, 900, 1700], fill=(255, 215, 140, 22))
    # cajas, barriles y estantería al fondo
    for (x, y, w, h, c) in [(84, 1330, 150, 170, (96, 70, 44)), (100, 1180, 120, 150, (110, 82, 52)),
                            (856, 1340, 140, 160, (88, 64, 42))]:
        d.rounded_rectangle([x, y, x + w, y + h], radius=8, fill=c, outline=(60, 44, 28), width=4)
        d.line([(x, y + h // 2), (x + w, y + h // 2)], fill=(60, 44, 28), width=4)
    for x in (250, 790):
        d.rounded_rectangle([x, 1360, x + 84, 1500], radius=16, fill=(70, 84, 104), outline=(44, 54, 70), width=4)
        d.line([(x, 1406), (x + 84, 1406)], fill=(44, 54, 70), width=5)
        d.line([(x, 1452), (x + 84, 1452)], fill=(44, 54, 70), width=5)
    return img, d


def viga_puente(d):
    """Dibuja la viga puente en I de la que cuelga el polipasto, con carro."""
    d.rectangle([40, 372, 1040, 402], fill=(150, 96, 40))
    d.rectangle([40, 402, 1040, 448], fill=(196, 128, 52))
    d.rectangle([40, 448, 1040, 478], fill=(150, 96, 40))
    d.rectangle([40, 372, 1040, 382], fill=(230, 170, 90))
    for x in range(80, 1040, 80):
        d.ellipse([x, 418, x + 16, 434], fill=(110, 70, 30))
    # carro con ruedas sobre la viga
    d.rounded_rectangle([430, 318, 650, 378], radius=12, fill=(60, 58, 70), outline=(120, 116, 132), width=4)
    for x in (470, 580):
        d.ellipse([x, 330, x + 44, 374], fill=(30, 30, 36), outline=DORADO, width=5)
        d.ellipse([x + 16, 346, x + 28, 358], fill=DORADO)
    texto_c(d, (540, 352), "", 20)


def polea(d, cx, cy, r, angulo, color=(88, 92, 108)):
    """Dibuja una polea con garganta, radios y giro según el ángulo dado."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color, outline=(190, 194, 206), width=5)
    d.ellipse([cx - r + 9, cy - r + 9, cx + r - 9, cy + r - 9], outline=(40, 42, 52), width=5)
    for k in range(4):
        a = angulo + k * math.pi / 2
        d.line([(cx, cy), (cx + (r - 12) * math.cos(a), cy + (r - 12) * math.sin(a))],
               fill=(200, 204, 216), width=7)
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=DORADO, outline=(90, 70, 30), width=3)


def motor(d, cx, cy, escala=1.0, etiqueta="50 kg"):
    """Dibuja el motor eléctrico reconocible que hace de carga pesada.

    cx, cy es el centro; escala multiplica el tamaño (1 = 360×250 px).
    """
    w, h = 360 * escala, 250 * escala
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    d.rounded_rectangle([x0 + 8, y1 - 6, x1 - 8, y1 + 26 * escala], radius=8, fill=(40, 40, 48))
    d.rounded_rectangle([x0, y0, x1, y1], radius=int(36 * escala), fill=(52, 96, 128),
                        outline=(150, 200, 235), width=max(3, int(6 * escala)))
    # aletas de refrigeración
    for i in range(7):
        x = x0 + 34 * escala + i * 44 * escala
        d.line([(x, y0 + 16 * escala), (x, y1 - 16 * escala)], fill=(34, 66, 92), width=max(3, int(11 * escala)))
        d.line([(x + 5 * escala, y0 + 16 * escala), (x + 5 * escala, y1 - 16 * escala)],
               fill=(96, 150, 190), width=max(2, int(4 * escala)))
    # caja de bornes y ventilador trasero
    d.rounded_rectangle([cx - 70 * escala, y0 - 52 * escala, cx + 70 * escala, y0 + 6 * escala],
                        radius=int(14 * escala), fill=(40, 76, 104), outline=(150, 200, 235), width=4)
    d.ellipse([x0 - 34 * escala, cy - 78 * escala, x0 + 30 * escala, cy + 78 * escala],
              fill=(38, 70, 98), outline=(150, 200, 235), width=4)
    for k in range(6):
        a = k * math.pi / 3
        d.line([(x0 - 2 * escala, cy), (x0 - 2 * escala + 52 * escala * math.cos(a),
                cy + 66 * escala * math.sin(a))], fill=(120, 170, 210), width=4)
    # eje delantero
    d.rounded_rectangle([x1 - 6, cy - 20 * escala, x1 + 74 * escala, cy + 20 * escala],
                        radius=int(10 * escala), fill=(190, 194, 206), outline=(110, 114, 128), width=4)
    d.ellipse([x1 + 52 * escala, cy - 34 * escala, x1 + 92 * escala, cy + 34 * escala],
              fill=(150, 154, 168), outline=(90, 94, 108), width=4)
    # placa con la masa
    d.rounded_rectangle([cx - 104 * escala, cy - 44 * escala, cx + 104 * escala, cy + 44 * escala],
                        radius=int(16 * escala), fill=(16, 20, 28, 235), outline=DORADO, width=4)
    texto_c(d, (cx, cy), etiqueta, int(58 * escala), DORADO)


def contrapeso(d, cx, cy, etiqueta="5 kg"):
    """Dibuja el contrapeso de discos con asa, etiquetado con su masa."""
    d.arc([cx - 44, cy - 118, cx + 44, cy - 30], start=180, end=360, fill=(190, 194, 206), width=12)
    for i, (w, c) in enumerate([(190, (58, 58, 68)), (168, (72, 72, 84)), (146, (58, 58, 68))]):
        y = cy - 40 + i * 52
        d.rounded_rectangle([cx - w / 2, y, cx + w / 2, y + 48], radius=14, fill=c,
                            outline=(150, 154, 168), width=4)
    d.rounded_rectangle([cx - 78, cy + 18, cx + 78, cy + 92], radius=14, fill=(16, 20, 28, 235),
                        outline=VERDE, width=4)
    texto_c(d, (cx, cy + 55), etiqueta, 46, VERDE)


def flecha(d, x, y0, y1, color, ancho=8):
    """Dibuja una flecha vertical de y0 a y1 (punta en y1)."""
    d.line([(x, y0), (x, y1)], fill=color, width=ancho)
    s = 1 if y1 < y0 else -1
    d.polygon([(x, y1), (x - 15, y1 + s * 30), (x + 15, y1 + s * 30)], fill=color)


def polipasto(d, t, altura_m, n=12, resaltar=0, vectores=False, carga_kg=50,
              contrapeso_kg=5, zoom=1.0, etiqueta_carga=None):
    """Dibuja el polipasto completo: bloques, tramos, carga y contrapeso.

    altura_m es cuánto ha subido la carga (0 a 1 m); la cuerda recogida es
    n·altura_m y el contrapeso baja esa misma distancia (escala visual).
    resaltar ilumina los primeros `resaltar` tramos (conteo en pantalla).
    """
    cx = 500
    y_fijo = 560
    y_movil = 1010 - altura_m * 210
    ancho = 560 * zoom
    xs = [cx - ancho / 2 + i * ancho / (n - 1) for i in range(n)] if n > 1 else [cx]
    cuerda_m = distancia_cuerda(n, altura_m)
    angulo = cuerda_m * 2.2  # giro de poleas ligado a la cuerda recogida
    # eslingas y gancho bajo el bloque móvil
    y_carga = y_movil + 300
    for sx in (cx - 150, cx + 150):
        d.line([(cx, y_movil + 86), (sx, y_carga - 118)], fill=CUERDA, width=9)
    d.arc([cx - 30, y_movil + 52, cx + 30, y_movil + 122], start=300, end=200, fill=DORADO, width=13)
    # tramos de cuerda con marcadores fluyendo hacia el bloque fijo
    for i, x in enumerate(xs):
        col = DORADO if i < resaltar else CUERDA
        d.line([(x, y_fijo), (x, y_movil)], fill=col, width=10 if i < resaltar else 7)
        for k in range(4):
            frac = (t * 0.55 + k / 4 + i * 0.07) % 1.0
            y = y_movil - frac * (y_movil - y_fijo)
            d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=(255, 240, 200) if i < resaltar else (200, 180, 140))
        if vectores:
            flecha(d, x, (y_fijo + y_movil) / 2 + 52, (y_fijo + y_movil) / 2 - 52, DORADO, 7)
    # cuerda de salida hacia el contrapeso (derecha), con polea de desvío
    x_sal = 952
    y_contra = 700 + min(cuerda_m, 3.2) * 118
    d.line([(xs[-1], y_fijo - 46), (x_sal, y_fijo - 46)], fill=CUERDA, width=8)
    for k in range(5):
        frac = (t * 0.8 + k / 5) % 1.0
        x = xs[-1] + frac * (x_sal - xs[-1])
        d.ellipse([x - 8, y_fijo - 54, x + 8, y_fijo - 38], fill=(255, 240, 200))
    polea(d, x_sal, y_fijo - 46, 40, -angulo)
    d.line([(x_sal, y_fijo - 46), (x_sal, y_contra - 104)], fill=CUERDA, width=8)
    for k in range(4):
        frac = (t * 0.8 + k / 4) % 1.0
        y = y_fijo - 46 + frac * (y_contra - 104 - (y_fijo - 46))
        d.ellipse([x_sal - 8, y - 8, x_sal + 8, y + 8], fill=(255, 240, 200))
    # bloques: carcasas con poleas alineadas con los tramos
    for (y_b, fijo) in [(y_fijo, True), (y_movil, False)]:
        d.rounded_rectangle([xs[0] - 52, y_b - 58, xs[-1] + 52, y_b + 58], radius=26,
                            fill=(46, 44, 56, 242), outline=DORADO if fijo else AZUL, width=5)
        paso = max(1, n // 6)
        for i in range(0, n, paso):
            polea(d, xs[i], y_b, 40, angulo if fijo else -angulo)
    d.line([(cx, 478), (cx, y_fijo - 58)], fill=(150, 154, 168), width=14)
    # carga y contrapeso con su sombra en el suelo
    d.ellipse([cx - 240, 1468, cx + 240, 1524], fill=(0, 0, 0, 110))
    motor(d, cx, y_carga, 1.0, etiqueta_carga or f"{carga_kg} kg")
    contrapeso(d, x_sal, y_contra, f"{contrapeso_kg} kg")
    # cota de altura subida junto a la carga
    if altura_m > 0.02:
        x_c = cx - 292
        flecha(d, x_c, 1310, 1310 - altura_m * 210, VERDE, 7)
        texto_c(d, (x_c, 1310 - altura_m * 210 - 44), f"{coma(altura_m, 2)} m", 40, VERDE)
    return {"y_movil": y_movil, "xs": xs, "cuerda_m": cuerda_m}


def polvo(d, t, n=46):
    """Partículas de polvo del taller derivando, ligadas al tiempo."""
    rng = np.random.default_rng(7)
    base = rng.random((n, 3))
    for i in range(n):
        x = (base[i, 0] * W + t * (12 + base[i, 2] * 22)) % W
        y = 360 + base[i, 1] * 1120 + 26 * math.sin(t * 0.7 + i)
        r = 2 + base[i, 2] * 4
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 230, 180, 70))


_GRADIENTE = Image.new("RGB", (W, H), CARBON)
_gd = ImageDraw.Draw(_GRADIENTE)
for _y in range(H):
    _k = _y / H
    _gd.line([(0, _y), (W, _y)], fill=(int(24 + 30 * _k), int(18 + 6 * _k), int(30 - 8 * _k)))

LOGO = Image.open(BASE / "assets/logo-v2.png").convert("RGB")
TARJETA = Image.open(BASE / "assets/tarjeta-suscripcion-oficial.png").convert("RGB")


def cabecera(img, d, titulo, subtitulo=None):
    """Cabecera fija: logo v2 dorado, REOX LAB, pastilla de herramienta y título."""
    logo = LOGO.resize((118, 118))
    img.paste(logo, (36, 30))
    d.rounded_rectangle([36, 30, 154, 148], radius=20, outline=DORADO, width=4)
    texto_c(d, (176, 92), "REOX LAB", 54, DORADO, ancla="lm")
    panel(d, [592, 48, 1044, 132], radio=42, relleno=(16, 20, 28, 235))
    texto_c(d, (818, 90), "Simulado con Python / NumPy", 29, CREMA, "Bold")
    texto_c(d, (540, 216), titulo, 62, CREMA)
    if subtitulo:
        texto_c(d, (540, 282), subtitulo, 37, DORADO, "Bold")


def medidores(d, items, y=1560):
    """Fila de medidores vivos: lista de (etiqueta, valor, color)."""
    n = len(items)
    w = (1000 - (n - 1) * 18) / n
    for i, (et, val, col) in enumerate(items):
        x0 = 40 + i * (w + 18)
        panel(d, [x0, y, x0 + w, y + 168], radio=24, relleno=(16, 20, 28, 238))
        texto_c(d, (x0 + w / 2, y + 42), et, 27, GRIS, "Bold")
        texto_c(d, (x0 + w / 2, y + 112), val, 52, col)


def pie(d, texto="Música clásica de dominio público, sintetizada en código"):
    """Pie con el crédito de la música clásica sintetizada."""
    texto_c(d, (540, 1852), texto, 30, (150, 152, 160), "Bold")


def suave(x):
    """Suavizado smoothstep entre 0 y 1 para entradas y cámara."""
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


CASOS = (1, 2, 4, 6, 12)
INICIO_CASOS = 14.0
DURACION_CASO = 1.6


def caso_en_tiempo(t):
    """Devuelve (índice, tramos, tiempo local) del caso visible en t.

    Los cinco casos se muestran uno por uno entre 14 y 22 s, cada uno
    durante 1,6 s, para que nunca compitan cinco miniaturas en pantalla.
    """
    local = min(max(t - INICIO_CASOS, 0.0), len(CASOS) * DURACION_CASO - 1e-9)
    indice = min(len(CASOS) - 1, int(local // DURACION_CASO))
    return indice, CASOS[indice], local - indice * DURACION_CASO


def acto_gancho(img, d, t):
    """Acto 1 (0–7 s): ¿5 kg levanta 50 kg? La carga sube de verdad."""
    viga_puente(d)
    h = 0.62 * suave(t / 6.2)
    polipasto(d, t, h, n=12)
    polvo(d, t)
    cabecera(img, d, "¿5 kg levanta 50 kg?", "12 cuerdas hacen el truco… ¿o no hay truco?")
    medidores(d, [("CARGA", "50 kg", AZUL), ("CONTRAPESO", "5 kg", VERDE),
                  ("CUERDA RECOGIDA", f"{coma(distancia_cuerda(12, h))} m", DORADO)])
    pie(d)


def acto_mecanismo(img, d, t):
    """Acto 2 (7–14 s): contar los 12 tramos y ver la tensión repartida."""
    viga_puente(d)
    local = t - 7
    h = 0.62 + 0.38 * suave(local / 6.4)
    contados = min(12, int(local / 0.45) + 1) if local > 0.35 else 0
    info = polipasto(d, t, h, n=12, resaltar=contados, vectores=local > 5.9)
    polvo(d, t)
    cabecera(img, d, "Cada tramo tira hacia arriba", "La tensión es la misma en toda la cuerda ideal")
    if contados and local <= 5.9:
        x = info["xs"][contados - 1]
        d.ellipse([x - 46, 700, x + 46, 792], fill=VINO, outline=DORADO, width=5)
        texto_c(d, (x, 746), str(contados), 54, CREMA)
    medidores(d, [("TRAMOS", f"{contados} / 12", DORADO),
                  ("TENSIÓN / TRAMO", f"{coma(tension_ideal(50, 12))} N", VERDE),
                  ("SUMA", f"{coma(12 * tension_ideal(50, 12))} N", AZUL)])
    if local > 5.9:
        panel(d, [120, 1396, 960, 1508], radio=24, relleno=(70, 0, 18, 240))
        texto_c(d, (540, 1452), "12 × 40,9 N = 490,5 N = el peso de 50 kg", 42, CREMA)
    pie(d)


def caso_grande(d, t, n, h):
    """Dibuja UN caso a pantalla casi completa: n tramos, carga y tambor.

    h es la altura subida por la carga (0 a 1 m). El tambor de la derecha
    recoge n·h metros de cuerda y gira en proporción; cada tramo lleva su
    flecha de tensión hacia arriba. Pensado para leerse a tamaño teléfono:
    nada de miniaturas simultáneas.
    """
    cx = 455
    ancho = {1: 0, 2: 190, 4: 390, 6: 500, 12: 540}[n]
    xs = [cx - ancho / 2 + i * ancho / (n - 1) for i in range(n)] if n > 1 else [cx]
    y_fijo = 640
    y_movil = 1035 - h * 145
    cuerda_m = distancia_cuerda(n, h)
    angulo = cuerda_m * 2.2
    # viga puente propia del acto, bajo las fichas de progreso
    d.rectangle([40, 452, 1040, 482], fill=(150, 96, 40))
    d.rectangle([40, 482, 1040, 522], fill=(196, 128, 52))
    d.rectangle([40, 522, 1040, 548], fill=(150, 96, 40))
    for x in range(80, 1040, 80):
        d.ellipse([x, 494, x + 16, 510], fill=(110, 70, 30))
    d.line([(cx, 548), (cx, y_fijo - 58)], fill=(150, 154, 168), width=14)
    # eslingas y gancho bajo el bloque móvil
    y_carga = y_movil + 285
    for sx in (cx - 130, cx + 130):
        d.line([(cx, y_movil + 80), (sx, y_carga - 105)], fill=CUERDA, width=9)
    d.arc([cx - 30, y_movil + 48, cx + 30, y_movil + 118], start=300, end=200,
          fill=DORADO, width=13)
    # tramos gruesos con marcadores fluyendo y flecha de tensión por tramo
    for i, x in enumerate(xs):
        d.line([(x, y_fijo), (x, y_movil)], fill=CUERDA, width=11)
        for k in range(4):
            frac = (t * 0.55 + k / 4 + i * 0.07) % 1.0
            y = y_movil - frac * (y_movil - y_fijo)
            d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=(255, 240, 200))
        flecha(d, x, (y_fijo + y_movil) / 2 + 48, (y_fijo + y_movil) / 2 - 48,
               DORADO, 8)
    # cuerda de salida: del bloque fijo a la polea de desvío y al tambor
    x_sal = 930
    d.line([(xs[-1], y_fijo - 55), (x_sal, y_fijo - 55)], fill=CUERDA, width=9)
    for k in range(5):
        frac = (t * 0.8 + k / 5) % 1.0
        x = xs[-1] + frac * (x_sal - xs[-1])
        d.ellipse([x - 8, y_fijo - 63, x + 8, y_fijo - 47], fill=(255, 240, 200))
    polea(d, x_sal, y_fijo - 55, 42, -angulo)
    d.line([(x_sal, y_fijo - 55), (x_sal, 940)], fill=CUERDA, width=9)
    for k in range(4):
        frac = (t * 0.8 + k / 4) % 1.0
        y = y_fijo - 55 + frac * (940 - (y_fijo - 55))
        d.ellipse([x_sal - 8, y - 8, x_sal + 8, y + 8], fill=(255, 240, 200))
    # tambor que recoge la cuerda: gira según los metros recogidos
    d.line([(x_sal - 58, 1095), (x_sal, 1018)], fill=(120, 116, 132), width=14)
    d.line([(x_sal + 58, 1095), (x_sal, 1018)], fill=(120, 116, 132), width=14)
    d.ellipse([x_sal - 80, 938, x_sal + 80, 1098], fill=(58, 58, 70),
              outline=DORADO, width=6)
    d.ellipse([x_sal - 58, 960, x_sal + 58, 1076], outline=(150, 154, 168), width=6)
    for k in range(4):
        a = cuerda_m * 1.5 + k * math.pi / 2
        d.line([(x_sal, 1018), (x_sal + 54 * math.cos(a), 1018 + 54 * math.sin(a))],
               fill=(200, 204, 216), width=9)
    d.ellipse([x_sal - 13, 1005, x_sal + 13, 1031], fill=DORADO)
    texto_c(d, (x_sal, 1148), "tambor", 32, GRIS, "Bold")
    texto_c(d, (x_sal, 1196), "recoge cuerda", 32, GRIS, "Bold")
    # bloques con una polea visible por tramo
    radio = 46 if n <= 2 else 44 if n <= 6 else 22
    for (y_b, fijo) in [(y_fijo, True), (y_movil, False)]:
        d.rounded_rectangle([xs[0] - 58, y_b - 58, xs[-1] + 58, y_b + 58], radius=26,
                            fill=(46, 44, 56, 242), outline=DORADO if fijo else AZUL,
                            width=5)
        for x in xs:
            polea(d, x, y_b, radio, angulo if fijo else -angulo)
    texto_c(d, (92, y_fijo), "FIJO", 30, DORADO, "Bold")
    texto_c(d, (92, y_movil), "MÓVIL", 30, AZUL, "Bold")
    # carga grande y regla de altura (145 px = 1,00 m)
    d.ellipse([cx - 210, 1440, cx + 210, 1492], fill=(0, 0, 0, 110))
    motor(d, cx, y_carga, 0.80, "50 kg")
    x_regla = 150
    d.line([(x_regla, 1320), (x_regla, 1175)], fill=(120, 124, 140), width=5)
    for frac_r in (0.0, 0.5, 1.0):
        y_r = 1320 - frac_r * 145
        d.line([(x_regla - 18, y_r), (x_regla + 18, y_r)], fill=(120, 124, 140), width=5)
    if h > 0.02:
        flecha(d, x_regla, 1320, 1320 - h * 145, VERDE, 8)
    texto_c(d, (x_regla, 1372), f"{coma(h, 2)} m", 38, VERDE)
    texto_c(d, (x_regla, 1420), "sube", 30, GRIS, "Bold")
    return cuerda_m


def acto_contraste(img, d, t):
    """Acto 3 (14–22 s): los cinco casos UNO POR UNO, a pantalla grande.

    Cada caso (1, 2, 4, 6 y 12 tramos) dura 1,6 s: la carga sube 1,00 m,
    el tambor recoge n metros y la cuenta 490,5 ÷ n se lee en grande.
    Las fichas superiores marcan en qué caso vamos; nunca se ven los
    cinco sistemas a la vez.
    """
    indice, n, local = caso_en_tiempo(t)
    h = suave((local - 0.18) / 1.05)
    fuerza = tension_ideal(50, n)
    frases = {1: "Una sola cuerda carga con todo el peso",
              2: "Dos tramos se reparten el peso",
              4: "Cuatro tramos: cada uno tira la cuarta parte",
              6: "Seis tramos: menos fuerza, más cuerda",
              12: "Doce tramos: cada uno tira poquito"}
    cuerda_m = caso_grande(d, t, n, h)
    polvo(d, t, 30)
    cabecera(img, d, f"Caso {indice + 1} de 5 · {n} tramo" + ("s" if n > 1 else ""),
             frases[n])
    # fichas de progreso: caso actual en vino, hechos en verde, futuros tenues
    for i, n_i in enumerate(CASOS):
        x0 = 40 + i * 204
        if i == indice:
            relleno, borde, color = (90, 0, 24, 245), DORADO, CREMA
        elif i < indice:
            relleno, borde, color = (22, 52, 38, 235), VERDE, VERDE
        else:
            relleno, borde, color = (24, 24, 32, 220), (90, 92, 104), GRIS
        d.rounded_rectangle([x0, 330, x0 + 188, 398], radius=20, fill=relleno,
                            outline=borde, width=4)
        texto_c(d, (x0 + 94, 364), f"{n_i} tramo" + ("s" if n_i > 1 else ""), 32, color)
    # la cuenta, en grande y en palabras
    panel(d, [64, 1452, 1016, 1572], radio=26, relleno=(70, 0, 18, 245))
    texto_c(d, (540, 1512), f"490,5 N ÷ {n} = {coma(fuerza)} N por tramo", 44, CREMA)
    medidores(d, [("TIRAS CON", f"{coma(fuerza)} N", VERDE if fuerza < 60 else DORADO),
                  ("RECOGES", f"{coma(cuerda_m)} m", DORADO),
                  ("LA CARGA SUBE", f"{coma(h, 2)} m", AZUL)], y=1608)
    pie(d)


def acto_codigo(img, d, t):
    """Acto 4 (22–25 s): fragmento breve del modelo, con la escena viva arriba."""
    viga_puente(d)
    h = 0.55 + 0.45 * suave((t - 22) / 2.6)
    polipasto(d, t, h, n=12, vectores=True)
    polvo(d, t)
    cabecera(img, d, "El modelo, en 4 líneas", "Ventaja mecánica = tramos que sostienen la carga")
    panel(d, [56, 1330, 1024, 1712], radio=26, relleno=(10, 12, 18, 246), borde=AZUL)
    lineas = ["T = m * g / n        # 490,5 / 12 = 40,9 N",
              "s = n * h            # 12 m de cuerda por 1 m",
              "W = T * s = m * g * h  # 490,5 J, siempre",
              "n_min = ceil(100 / 5)  # 20 tramos ideales"]
    for i, ln in enumerate(lineas):
        texto_c(d, (92, 1406 + i * 76), ln, 37, VERDE if i % 2 == 0 else CREMA, "Bold", ancla="lm")
    pie(d)


def acto_graficas(img, d, t):
    """Acto 5 (25–31 s): fuerza contra tramos y trabajo constante, en vivo."""
    local = t - 25
    viga_puente(d)
    polipasto(d, t, 0.85 + 0.15 * suave(local / 6), n=12)
    polvo(d, t, 30)
    cabecera(img, d, "La fuerza cae, el trabajo no", "490,5 J suba como suba: sin energía gratis")
    # panel gráfica fuerza vs tramos
    panel(d, [48, 1252, 660, 1772], radio=26, relleno=(14, 16, 24, 244))
    texto_c(d, (354, 1300), "Fuerza necesaria (N)", 36, GRIS, "Bold")
    x0, y0, x1, y1 = 130, 1686, 610, 1366
    d.line([(x0, y0), (x1, y0)], fill=GRIS, width=4)
    d.line([(x0, y0), (x0, y1)], fill=GRIS, width=4)
    pts = []
    for n in range(1, 13):
        x = x0 + (n - 1) / 11 * (x1 - x0)
        y = y0 - tension_ideal(50, n) / 520 * (y0 - y1)
        pts.append((x, y))
    avance = suave(local / 3.2)
    visibles = max(2, int(1 + avance * 11))
    d.line(pts[:visibles], fill=DORADO, width=7)
    for n in (1, 2, 4, 6, 12):
        x, y = pts[n - 1]
        d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=VERDE, outline=CREMA, width=3)
        texto_c(d, (x, y - 44), coma(tension_ideal(50, n), 0), 34, CREMA)
        texto_c(d, (x, y0 + 38), str(n), 34, GRIS, "Bold")
    pass
    # barras de trabajo iguales
    panel(d, [692, 1252, 1032, 1772], radio=26, relleno=(14, 16, 24, 244))
    texto_c(d, (862, 1300), "Trabajo (J)", 36, GRIS, "Bold")
    for i, fila in enumerate(tabla_contraste()):
        x = 742 + i * 58
        alto = 252 * suave(local / 2.4 - i * 0.12)
        d.rounded_rectangle([x, 1686 - alto, x + 42, 1686], radius=8, fill=AZUL)
        texto_c(d, (x + 21, 1722), str(fila["n"]), 32, GRIS, "Bold")
    texto_c(d, (862, 1364), "490,5", 52, AZUL)
    texto_c(d, (862, 1420), "en los cinco", 34, GRIS, "Bold")
    pie(d)


def acto_friccion(img, d, t):
    """Acto 6 (31–37 s): fricción declarada y la pregunta de los 100 kg."""
    local = t - 31
    viga_puente(d)
    if local < 3.2:
        polipasto(d, t, 1.0, n=12, vectores=True)
        polvo(d, t)
        cabecera(img, d, "Con fricción real…", "Eficiencia total supuesta: 85 % (simplificado)")
        medidores(d, [("FUERZA REAL", f"{coma(fuerza_real(50, 12))} N", DORADO),
                      ("CONTRAPESO 5 kg", f"{coma(peso(5))} N", VERDE),
                      ("¿LEVANTA?", "¡SÍ, justo!", VERDE)])
    else:
        polipasto(d, t, 0.35 + 0.5 * suave((local - 3.2) / 2.4), n=12,
                  carga_kg=100, etiqueta_carga="100 kg")
        polvo(d, t)
        cabecera(img, d, "¿Y 100 kg con 5 kg?", "La pregunta que deja el polipasto")
        medidores(d, [("IDEAL", "20 tramos", DORADO),
                      ("CON FRICCIÓN 85 %", "24 tramos", ROJO),
                      ("CUERDA POR 1 m", "20–24 m", AZUL)])
    pie(d)


def acto_veredicto(img, d, t):
    """Acto 7 (37–42,5 s): veredicto y leyenda canónica de palabra clave."""
    local = t - 37
    viga_puente(d)
    polipasto(d, t, 0.9 + 0.1 * suave(local / 2), n=12, vectores=True)
    polvo(d, t)
    cabecera(img, d, "Menos fuerza, más distancia", "El trabajo manda: 490,5 J, ni uno menos")
    panel(d, [64, 1336, 1016, 1568], radio=28, relleno=(70, 0, 18, 245))
    texto_c(d, (540, 1412), "Comenta POLEAS y te compartimos", 44, CREMA)
    texto_c(d, (540, 1484), "la simulación y su código público en GitHub", 35, DORADO)
    medidores(d, [("5 kg", "49,1 N", VERDE), ("12 TRAMOS", "40,9 N", DORADO),
                  ("50 kg SUBE", "1,00 m", AZUL)], y=1608)
    pie(d)


def fotograma(t):
    """Genera el fotograma del instante t (segundos) según el acto en curso."""
    if t >= 42.5:
        return TARJETA.copy()
    img, d = fondo(t)
    if t < 7:
        acto_gancho(img, d, t)
    elif t < 14:
        acto_mecanismo(img, d, t)
    elif t < 22:
        acto_contraste(img, d, t)
    elif t < 25:
        acto_codigo(img, d, t)
    elif t < 31:
        acto_graficas(img, d, t)
    elif t < 37:
        acto_friccion(img, d, t)
    else:
        acto_veredicto(img, d, t)
    # fundidos cortos entre actos
    for corte in (7, 14, 22, 25, 31, 37, 42.5):
        if abs(t - corte) < 0.14:
            img = Image.blend(img, Image.new("RGB", (W, H), CARBON), 0.55 * (1 - abs(t - corte) / 0.14))
    return img


def audio_eventos():
    """Sintetiza sonido de eventos: trinquete de poleas, golpe y campana final.

    Devuelve un arreglo float32 mono a 48 kHz de 45 s, nivel bajo para
    mezclar bajo la música sin taparla.
    """
    sr = 48000
    y = np.zeros(int(sr * DUR), dtype=np.float64)
    rng = np.random.default_rng(3)
    for tc in np.arange(0.4, 42.0, 0.5):  # clics del trinquete al recoger cuerda
        i = int(tc * sr)
        seg = rng.standard_normal(900) * np.exp(-np.arange(900) / 160) * 0.05
        y[i:i + 900] += seg
    for tc, f, amp in [(6.6, 82, 0.35), (13.6, 98, 0.3), (14.0, 110, 0.22),
                       (15.6, 110, 0.22), (17.2, 110, 0.22), (18.8, 110, 0.22),
                       (20.4, 110, 0.22), (36.6, 73, 0.4), (42.3, 660, 0.12)]:
        i = int(tc * sr)
        n = int(sr * 0.7)
        tt = np.arange(n) / sr
        y[i:i + n] += amp * np.sin(2 * np.pi * f * tt) * np.exp(-tt * 6)
    return y.astype(np.float32)


def main():
    """Renderiza el vídeo completo con música y eventos, normalizado a −14 LUFS."""
    salida = BASE / "poleas-polispasto-9x16-v110.mp4"
    wav = BASE / "eventos.wav"
    import wave

    with wave.open(str(wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(48000)
        wf.writeframes((audio_eventos() * 32767).astype(np.int16).tobytes())
    cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", str(BASE / "assets/musica.mp3"),
           "-i", str(wav), "-filter_complex",
           "[1:a]atrim=0:45,asetpts=PTS-STARTPTS,volume=0.9[m];"
           "[2:a]volume=0.8[e];[m][e]amix=inputs=2:duration=first:normalize=0,"
           "loudnorm=I=-14:TP=-1.0:LRA=11[a]",
           "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-pix_fmt", "yuv420p",
           "-crf", "17", "-preset", "medium", "-c:a", "aac", "-b:a", "192k",
           "-t", "45", "-movflags", "+faststart", str(salida)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    for i in range(int(FPS * DUR)):
        proc.stdin.write(fotograma(i / FPS).tobytes())
        if i % 150 == 0:
            print(f"fotograma {i}/{int(FPS * DUR)}", flush=True)
    proc.stdin.close()
    err = proc.stderr.read().decode()
    proc.wait()
    print(err[-2000:])
    # portada y mosaico de verificación
    fotograma(3.2).save(BASE / "poleas-polispasto-portada.png")
    tiempos = [1.5, 5.5, 10.5, 15.1, 16.7, 19.9, 21.5, 23.5, 28, 33, 40, 43.8]
    mos = Image.new("RGB", (360 * 4, 640 * 3), CARBON)
    for i, tc in enumerate(tiempos):
        mos.paste(fotograma(tc).resize((360, 640)), ((i % 4) * 360, (i // 4) * 640))
    mos.save(BASE / "poleas-polispasto-mosaico.png")
    print("OK", salida)


if __name__ == "__main__":
    main()
