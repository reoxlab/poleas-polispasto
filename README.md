# Poleas y polipasto — Reox Lab

Simulación en Python/NumPy de un polipasto: cómo un contrapeso de 5 kg
levanta una carga de 50 kg con 12 tramos de cuerda, y por qué no hay
energía gratis.

## Física

- Peso de la carga: 50 kg × 9,81 m/s² = 490,5 N.
- Ventaja mecánica ideal = número de tramos que sostienen la carga móvil.
- Con 12 tramos, la tensión ideal es 490,5 / 12 ≈ 40,9 N (equivalente a
  4,17 kg), así que un contrapeso de 5 kg (49,1 N) sí levanta la carga.
- Precio: para subir la carga 1,00 m hay que recoger 12 m de cuerda.
- Trabajo ideal constante: 490,5 J con 1, 2, 4, 6 o 12 tramos.
- Para 100 kg con 5 kg hacen falta al menos 20 tramos ideales; con una
  eficiencia total supuesta del 85 % (modelo simplificado de fricción),
  24 tramos.

## Archivos

- `modelo.py` — modelo físico (tensión, distancia de cuerda, trabajo,
  fricción simplificada y tramos mínimos).
- `render.py` — render del vídeo vertical 1080×1920 a 30 fps (45 s) con
  PIL y ffmpeg: escena de taller, polipasto animado, vectores de tensión,
  los cinco casos (1, 2, 4, 6 y 12 tramos) uno por uno a pantalla grande,
  medidores y gráficas ligados al modelo.
- `tests/` — tests de las cifras mostradas y de los casos secuenciales.

## Uso

```bash
python3 -m pytest tests -q
python3 render.py
```

Música clásica de dominio público, sintetizada en código.
Simulado con Python / NumPy.
