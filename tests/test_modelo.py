"""Tests del modelo del polipasto: cifras que salen en pantalla."""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from modelo import (  # noqa: E402
    distancia_cuerda,
    equivalente_kg,
    fuerza_real,
    peso,
    tabla_contraste,
    tension_ideal,
    trabajo_entrada,
    trabajo_ideal,
    tramos_minimos,
)


def cerca(a, b, tol=0.05):
    """Compara dos cifras con tolerancia absoluta pequeña (redondeo pantalla)."""
    return abs(a - b) <= tol


def test_peso_50kg():
    """50 kg pesan 490,5 N con g = 9,81."""
    assert cerca(peso(50), 490.5)


def test_tension_12_tramos():
    """Con 12 tramos la tensión ideal es 40,9 N, equivalente a 4,17 kg."""
    assert cerca(tension_ideal(50, 12), 40.9)
    assert cerca(equivalente_kg(tension_ideal(50, 12)), 4.17, 0.01)


def test_5kg_si_levanta():
    """El contrapeso de 5 kg (49,1 N) supera la tensión ideal de 40,9 N."""
    assert cerca(peso(5), 49.1)
    assert peso(5) > tension_ideal(50, 12)


def test_suma_tramos_iguala_peso():
    """Los 12 tramos tiran hacia arriba y suman el peso completo."""
    assert cerca(12 * tension_ideal(50, 12), peso(50), 1e-9)


def test_distancias_contraste():
    """Para subir 1,00 m: cuerda recogida = 1, 2, 4, 6 y 12 m."""
    assert [distancia_cuerda(n, 1.0) for n in (1, 2, 4, 6, 12)] == [1, 2, 4, 6, 12]


def test_fuerzas_contraste():
    """Fuerza ideal por caso: 490,5 / 245,3 / 122,6 / 81,8 / 40,9 N."""
    esperado = [490.5, 245.3, 122.6, 81.8, 40.9]
    for fila, esp in zip(tabla_contraste(), esperado):
        assert cerca(fila["fuerza_n"], esp, 0.1)


def test_trabajo_constante():
    """El trabajo ideal es 490,5 J en todos los casos: sin energía gratis."""
    for fila in tabla_contraste():
        assert cerca(fila["trabajo_j"], 490.5, 1e-9)
    assert cerca(trabajo_ideal(50, 1.0), 490.5)


def test_trabajo_entrada_iguala_salida():
    """Fuerza por distancia de cuerda = peso por altura, para todo n."""
    for n in range(1, 25):
        assert math.isclose(trabajo_entrada(50, n, 1.0), trabajo_ideal(50, 1.0))


def test_100kg_con_5kg_ideal():
    """Para 100 kg con 5 kg hacen falta al menos 20 tramos ideales."""
    assert tramos_minimos(100, 5) == 20


def test_friccion_declarada():
    """Con eta total 0,85: 12 tramos piden 48,1 N (aún < 49,1) y 100 kg pide 24."""
    assert cerca(fuerza_real(50, 12), 48.1, 0.1)
    assert fuerza_real(50, 12) < peso(5)
    assert tramos_minimos(100, 5, eta=0.85) == 24
