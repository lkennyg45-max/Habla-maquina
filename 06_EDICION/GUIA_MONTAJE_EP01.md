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

## Mapa de clips (se completa a medida que se renderizan)
| Clip | Escena | Bloques voz | Duración | Estado | SFX sugeridos (segundo del clip) |
|---|---|---|---|---|---|
| EP01_E01_C01_gancho | 01 | N01–N04 | 12,0 s | ✅ render 720p→1080p (+ versión 9:16 con paneo y previo con SFX) | 0,0 `SFX_02_ralenti_loop` · 4,0 `SFX_17_whoosh` + `SFX_05_turbina_giro_loop` · 6,7 `SFX_16_clic_gafas` · 9,0 `SFX_04_turbo_spool` · 10,0 `SFX_15_gulp_piston` · 10,3 `SFX_18_chillido_susto_piston` |
| EP01_E01_C02_titulo | 01 | N05 | ~5 s | pendiente | `SFX_10_golpe_metalico_a` + `SFX_17_whoosh` |
| EP01_E02_C01_ciclo4t | 02 | N06–N09 | 16,0 s (bucle perfecto: repetir para cubrir la voz) | en render | 1,0 `SFX_06_flujo_aire` (admisión) · 7,9 `SFX_11_golpe_metalico_b` (combustión) · 11,8 `SFX_09_wastegate_valvula` NO: usar soplido grave del motor (`SFX_02_ralenti_loop`) para el escape |
| EP01_E02_C02_sombra | 02 | N10 | ~10 s | pendiente | — |
| EP01_E03_C01_entrada | 03 | N11 | ~12 s | pendiente | `SFX_12_golpe_metalico_c` |
| EP01_E03_C02_corte_turbo | 03 | N11–N13 | ~35 s | pendiente | `SFX_05_turbina_giro_loop`, `SFX_06_flujo_aire` |
| EP01_E03_C03_gag_piston | 03 | N14–N15 | ~15 s | pendiente | `SFX_13_explosion_comica`, `SFX_14_boing`, `SFX_19_tada_metalico` |
| EP01_E04_C01_lag | 04 | N16–N17 | ~55 s | pendiente | `SFX_20_pedal`, `SFX_03_motor_acelerando`, `SFX_04_turbo_spool` |
| EP01_E05_C01_wastegate | 05 | N18 | ~45 s | pendiente | `SFX_09_wastegate_valvula` |
| EP01_E06_C01_blowoff | 06 | N19–N20 | ~55 s | pendiente | `SFX_21_mariposa_cierra`, `SFX_07_blowoff_pssh`, `SFX_08_recirculadora_suave` |
| EP01_E07_C01_cierre | 07 | N21–N22 | ~45 s | pendiente | `SFX_16_clic_gafas`, `SFX_10_golpe_metalico_a` |

## Tus apariciones (etapa inicial)
- Opcional en escena 04 (N16): plano de **tu pie pisando el acelerador** o **tus manos** en el volante. Graba en 1080p 24 fps, luz cálida lateral, fondo oscuro para casar con la paleta.
- Opcional en escena 06 (N20): tus manos soltando el acelerador.
- Inserta esos planos en V1 durante 1–2 s; el clip de animación sigue después.

## Shorts 9:16
- Clip 01 ya exportado en 9:16 con paneo de pistones a Turbo (`CROP_X='656+(990-656)*if(lt(t,4),0,if(gt(t,7.5),1,(1-cos(PI*(t-4)/3.5))/2))'`).
- Regla general: recorte de 608×1080 escalado a 1080×1920. Los planos de personaje están compuestos para que el Turbo quede en el tercio central.
- Candidatos: E01_C01 (presentación del Turbo), E03_C03 (pistón sale volando), E06_C01 (PSSSHHH).
