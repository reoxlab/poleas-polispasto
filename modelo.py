"""Modelo físico del polipasto (poleas) para el vídeo Reox Lab.

Supuestos declarados: cuerda ideal inextensible y sin masa, poleas sin masa
en el caso ideal; la fricción se introduce solo como una eficiencia total
del aparejo (modelo simplificado, eta = 0,85) en el acto de cierre.
Unidades SI en todo: kg, m, N, J. g = 9,81 m/s².
"""

G = 9.81  # aceleración de la gravedad, m/s²
ETA_TOTAL = 0.85  # eficiencia total simplificada del aparejo con fricción


def peso(masa_kg):
    """Devuelve el peso en newtons de una masa en kg: P = m·g."""
    return masa_kg * G


def tension_ideal(masa_kg, n_tramos):
    """Tensión ideal de la cuerda (N) con n tramos sosteniendo la carga móvil.

    En el polipasto ideal la tensión es la misma en toda la cuerda y cada
    tramo tira hacia arriba con esa tensión: n·T = m·g.
    """
    return peso(masa_kg) / n_tramos


def equivalente_kg(fuerza_n):
    """Masa en kg cuyo peso equivale a una fuerza en newtons."""
    return fuerza_n / G


def distancia_cuerda(n_tramos, altura_m):
    """Metros de cuerda que hay que recoger para subir la carga altura_m.

    Cada uno de los n tramos se acorta altura_m: s = n·h. Es el precio de
    la ventaja mecánica.
    """
    return n_tramos * altura_m


def trabajo_ideal(masa_kg, altura_m):
    """Trabajo ideal en julios para elevar la masa altura_m: W = m·g·h.

    No depende del número de tramos: no hay energía gratis.
    """
    return peso(masa_kg) * altura_m


def trabajo_entrada(masa_kg, n_tramos, altura_m):
    """Trabajo de entrada ideal (J): tensión por distancia de cuerda.

    Debe coincidir con trabajo_ideal para cualquier n (conservación).
    """
    return tension_ideal(masa_kg, n_tramos) * distancia_cuerda(n_tramos, altura_m)


def fuerza_real(masa_kg, n_tramos, eta=ETA_TOTAL):
    """Fuerza necesaria (N) con fricción, modelo simplificado de eficiencia.

    La ventaja mecánica real es n·eta, así que F = m·g/(n·eta). eta es la
    eficiencia total del aparejo, no por polea; se declara en pantalla.
    """
    return peso(masa_kg) / (n_tramos * eta)


def tramos_minimos(masa_carga_kg, masa_esfuerzo_kg, eta=1.0):
    """Mínimo entero de tramos para que el esfuerzo levante la carga.

    Con eta = 1 es el caso ideal (100 kg con 5 kg -> 20 tramos); con la
    eficiencia simplificada eta = 0,85 hacen falta más (24 tramos).
    """
    import math

    return math.ceil(masa_carga_kg / (masa_esfuerzo_kg * eta) - 1e-12)


def tabla_contraste(masa_kg=50.0, altura_m=1.0, casos=(1, 2, 4, 6, 12)):
    """Tabla del contraste a misma escala: fuerza, cuerda y trabajo por caso.

    Devuelve lista de dicts con n, fuerza_n, cuerda_m y trabajo_j.
    """
    return [
        {
            "n": n,
            "fuerza_n": tension_ideal(masa_kg, n),
            "cuerda_m": distancia_cuerda(n, altura_m),
            "trabajo_j": trabajo_entrada(masa_kg, n, altura_m),
        }
        for n in casos
    ]
