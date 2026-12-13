# Guía de montaje — EP01 (CapCut o cualquier editor)

## Proyecto
- Lienzo: **16:9 · 1920×1080 · 24 fps**.
- Pistas (de arriba abajo):
  1. **V2** títulos / etiquetas técnicas
  2. **V1** clips de animación (`04_VIDEO/escena_XX/EP01_EXX_CXX_*.mp4`)
  3. **A1 Narración** (tu voz, `05_AUDIO/narracion/EP01_N01.wav` …)
  4. **A2 Efectos** (`05_AUDIO/efectos/SFX_*.wav`)
  5. **A3 Música** (−18 a −22 dB bajo la voz; *ducking* automático en CapCut: "Reducción de música")

## Flujo recomendado
1. Graba los bloques N01–N22 del guion, un archivo por bloque (pausa de 1 s antes y después).
2. Colócalos en A1 en orden. **La voz manda el ritmo**: los clips se ajustan a la voz, no al revés.
3. Coloca cada clip en V1 debajo de su bloque (tabla). Cada clip trae ~0,5 s de cola al principio y al final para recortar.
4. Si tu bloque dura más que el clip: congela 0 frames — **no** uses imagen fija; usa el bucle indicado en la tabla (los ciclos del motor enlazan sin salto).
5. Efectos en A2 según la columna SFX. Volumen orientativo: motor −20 dB, turbina −18 dB, gags −12 dB.
6. Subtítulos: importa `06_EDICION/EP01_subtitulos_borrador.srt` y ajusta tiempos a tu voz (o usa los subtítulos automáticos de CapCut y corrige términos: *wastegate*, *blow-off*, *turbo lag*).

## Mapa de clips
**Estado (12 dic 2026): los 9 clips están renderizados y codificados** en `04_VIDEO/escena_XX/`. La escena 05 se re-renderizó (v2) con la barra de presión dentro de cuadro; la v1 quedó en `escena_05/_v1_barra_fuera/` y no debe usarse.

Todos los clips: 24 fps, render 720p escalado a 1080p, con versión `_9x16` (Shorts) y `_preview_sfx` (con efectos colocados, solo para referencia: en el montaje usa los WAV sueltos de `05_AUDIO/efectos/`).

| # | Clip | Escena | Voz | Duración | Contenido |
|---|---|---|---|---|---|
| 1 | EP01_E01_C01_gancho | 01 | N01–N04 | 12,0 s | Motor al ralentí, entra el Turbo, se baja las gafas, pistones asustados |
| 2 | EP01_E01_C02_titulo | 01 | N05 | 5,0 s | Cartela del título con rebote metálico |
| 3 | EP01_E02_C01_ciclo4t | 02 | N06–N09 | 16,0 s (bucle) | Ciclo de 4 tiempos en corte (aire azul / escape naranja) |
| 4 | EP01_E03_C01_corte_turbo | 03 | N11–N13 | 14,0 s | Turbo técnico rayos X: turbina, eje común, compresor, etiquetas |
| 5 | EP01_E03_C02_gag_piston | 03 | N14–N15 | 12,0 s | Chorro de aire, pistón sale volando, Turbo culturista |
| 6 | EP01_E04_C01_turbo_lag | 04 | N16–N17 | 14,0 s | Pedal, Turbo dormido, manómetro con retraso, llega la presión |
| 7 | EP01_E05_C01_wastegate | 05 | N18 | 12,0 s | Lado escape: la wastegate abre y desvía gas por el bypass |
| 8 | EP01_E06_C01_blowoff | 06 | N19–N20 | 12,0 s | Mariposa se cierra, aire se acumula, PSSSHHH, variante recirculadora |
| 9 | EP01_E07_C01_cierre | 07 | N21–N22 | 14,0 s | Turbo presume sus piezas, pistones con hollín se quejan, guiño, logo |

**Duración de animación: ~111 s. Tu narración dura ~4,5 min**, así que cada clip se estira con estas técnicas (sin imágenes fijas):
- Clip 3 (ciclo 4T) es un bucle perfecto: repítelo 2–3 veces.
- Ralentiza al 50–70 % los tramos de flujo (CapCut → Velocidad → Normal) en clips 4, 7 y 8: las partículas siguen moviéndose.
- Reutiliza planos: el final del clip 1 (Turbo presumiendo) sirve de plano de reacción en N15, N19 y N22.
- Inserta tus planos de manos/pie (ver abajo) en N16 y N20.
- Las etiquetas de los clips 4, 7, 8 y 9 ya vienen en la imagen; los subtítulos van aparte.

## Tus apariciones (etapa inicial)
- Opcional en escena 04 (N16): plano de **tu pie pisando el acelerador** o **tus manos** en el volante. Graba en 1080p 24 fps, luz cálida lateral, fondo oscuro para casar con la paleta.
- Opcional en escena 06 (N20): tus manos soltando el acelerador.
- Inserta esos planos en V1 durante 1–2 s; el clip de animación sigue después.

## Shorts 9:16
- Clip 01 ya exportado en 9:16 con paneo de pistones a Turbo (`CROP_X='656+(990-656)*if(lt(t,4),0,if(gt(t,7.5),1,(1-cos(PI*(t-4)/3.5))/2))'`).
- Regla general: recorte de 608×1080 escalado a 1080×1920. Los planos de personaje están compuestos para que el Turbo quede en el tercio central.
- Candidatos: E01_C01 (presentación del Turbo), E03_C02 (pistón sale volando), E06_C01 (PSSSHHH).
