# ¡HABLA, MÁQUINA!

Canal de divulgación automotriz con humor y animación 3D.
Episodio 01: **¿Quién le dio esteroides a este motor?** (turbocompresor, turbo lag, wastegate, blow-off).

## Estructura
| Carpeta | Contenido |
|---|---|
| `01_PREPRODUCCION/` | Guion por bloques, storyboard, biblia visual |
| `02_PERSONAJES/` | Modelos y hojas de referencia del Turbo y los Pistones |
| `03_ASSETS/` | Motores, turbocompresores y efectos visuales reutilizables |
| `04_VIDEO/escena_XX/` | Clips renderizados por escena (no se versionan en git) |
| `05_AUDIO/` | Narración de Kenny, música con licencia, efectos originales |
| `06_EDICION/` | Proyecto de CapCut, guía de montaje, subtítulos |
| `07_EXPORTACION/` | Versiones finales 16:9 y Shorts 9:16 |
| `scripts/` | Scripts de Blender (bpy) y ffmpeg que generan todo |

## Herramientas
- Blender 5.3 (módulo `bpy`) para modelado, animación y render.
- ffmpeg para montaje automático, versiones 9:16 y audio.
- Python + numpy para efectos de sonido sintetizados (originales).

## Reglas de producción
- Toda la narración la graba Kenny. No se genera voz de narrador.
- Animación continua: nada de slideshows.
- Exactitud mecánica obligatoria (escape y admisión nunca se mezclan; wastegate ≠ blow-off).
- Los videos y audios pesados no van en git (ver `.gitignore`).

## Licencias
Ver `LICENCIAS.md`: qué es original, qué es referencia y qué necesita licencia.
