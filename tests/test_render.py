"""Tests del render: casos secuenciales y tarjeta oficial exacta."""

import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from render import CASOS, caso_en_tiempo, fotograma  # noqa: E402


def test_casos_uno_por_uno():
    """Cada caso ocupa su ventana de 1,6 s entre 14 y 22 s, sin solapes."""
    esperados = [(14.1, 1), (15.7, 2), (17.3, 4), (18.9, 6), (20.5, 12)]
    for t, n in esperados:
        indice, tramos, local = caso_en_tiempo(t)
        assert tramos == n
        assert CASOS[indice] == n
        assert 0 <= local < 1.6


def test_fotogramas_caso_y_tarjeta():
    """Un fotograma de caso mide 1080×1920 y el cierre es la tarjeta exacta."""
    assert fotograma(19.9).size == (1080, 1920)
    tarjeta = Path(__file__).resolve().parent.parent / "assets" / "tarjeta-suscripcion-oficial.png"
    md5 = hashlib.md5(tarjeta.read_bytes()).hexdigest()
    assert md5 == "183277ecb0d0e7e347a8d762be2f2ed5"
    assert fotograma(44.0).size == (1080, 1920)
