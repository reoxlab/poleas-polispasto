# SPEC — poleas-polispasto v1.1.0 (Reox Lab)

- Fecha asignada: sábado 10 jul 2027, 19:00 CST (primer hueco diario real;
  1, 3, 4, 5, 7 y 9 jul ocupados, 2 jul Newton y 6 jul nudo según COLA,
  8 jul dentro de la secuencia 1–8 jul agregada el 2026-12-21).
- Estado: construido en Magi, pendiente visto bueno final de Francisco.
  Sin crons ni programación hasta aprobar. Textos en borrador.
- Palabra clave: POLEAS («Comenta POLEAS y te compartimos la simulación y
  su código público en GitHub», antes de la tarjeta oficial).
- Formato: 45,000 s, 1080×1920, 30 fps, audio ~−14 LUFS, español, métrico,
  coma decimal. Logo v2 circuito dorado en cabecera desde el fotograma 0.
  Pastilla «Simulado con Python / NumPy». Tarjeta final: activo canónico
  exacto `~/workspace/reoxlab/marca-oficial/tarjeta-suscripcion-oficial.png`
  (MD5 183277ecb0d0e7e347a8d762be2f2ed5) en 42,5–45,0 s.
- Música: Barbero de Sevilla de Rossini, clásico de dominio público
  sintetizado en código, versión techno (hash MD5 del slug módulo 38 = 24),
  con crédito clásico en pie. Sonido de eventos sintetizado (trinquete,
  golpes) bajo la música.

## Física (modelo.py, tests 12/12 con render)

- Carga 50 kg, peso 490,5 N (g = 9,81 m/s²). Ventaja mecánica ideal =
  tramos que sostienen la carga móvil.
- 12 tramos: tensión ideal 40,9 N ≈ 4,17 kg; contrapeso 5 kg = 49,1 N sí
  levanta. Tensión igual en toda la cuerda ideal; conteo de tramos en
  pantalla y vectores por tramo.
- Contraste misma escala 1/2/4/6/12 tramos: fuerza 490,5 / 245,3 / 122,6 /
  81,8 / 40,9 N; cuerda para subir 1,00 m: 1/2/4/6/12 m; trabajo ideal
  constante 490,5 J. Gráfica fuerza contra tramos y barras de trabajo.
- Fricción declarada: eficiencia total supuesta 85 % (modelo simplificado).
  Con 12 tramos la fuerza real sería 48,1 N, aún menor que 49,1 N.
- Cierre: 100 kg con 5 kg pide al menos 20 tramos ideales; 24 con la
  fricción supuesta; 20–24 m de cuerda por metro de subida.

## Actos

1. 0–7 s gancho: taller con viga puente, motor de 50 kg subiendo con el
   contrapeso de 5 kg bajando, marcadores fluyendo por la cuerda.
2. 7–14 s mecanismo: conteo 1–12 de tramos, vectores de tensión, suma.
3. 14–22 s casos UNO POR UNO a pantalla grande (1,6 s cada uno: 1, 2, 4,
   6 y 12 tramos), con fichas de progreso, tambor que recoge la cuerda,
   cuenta 490,5 ÷ n en grande y medidores vivos. Corrección v1.1.0 tras
   el comentario de Francisco (2026-12-21): en v1.0.0 los cinco casos
   salían a la vez en miniatura y no se entendía nada.
4. 22–25 s fragmento breve de código del modelo.
5. 25–31 s gráficas en vivo: fuerza contra tramos y trabajo constante.
6. 31–37 s fricción declarada y pregunta de los 100 kg.
7. 37–42,5 s veredicto con la leyenda POLEAS.
8. 42,5–45 s tarjeta oficial exacta.

## Repos

- Gitea privado `fpena/poleas-polispasto`, rama `dev`.
- GitHub público `reoxlab/poleas-polispasto`, rama `dev` (sin push a main
  hasta el visto bueno final).
- README limpio con simulación y código de renderizado.
