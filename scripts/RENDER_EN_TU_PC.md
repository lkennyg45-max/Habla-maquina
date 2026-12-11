# Renderizar en tu PC (opcional, mucho más rápido)

El entorno de Claude no tiene GPU: renderiza un clip de 12 s en ~1,5 h (720p).
Con una tarjeta gráfica normal, los mismos scripts generan el clip en minutos y a 1080p nativo.

## Requisitos
- Blender 5.x (gratis): https://www.blender.org/download/
- ffmpeg (opcional, para unir los frames en MP4).

## Comandos
```bash
git clone https://github.com/lkennyg45-max/habla-maquina
cd habla-maquina/scripts
# 1080p, todos los frames (EEVEE con GPU)
blender -b --python e01_clip01_gancho.py -- ../04_VIDEO/escena_01/frames_c01 1920 1080
# unir en MP4
ffmpeg -framerate 24 -i ../04_VIDEO/escena_01/frames_c01/f%04d.png -c:v libx264 -crf 16 -pix_fmt yuv420p EP01_E01_C01_gancho.mp4
```
> Nota: los scripts leen sus argumentos después de `--` cuando se ejecutan dentro de Blender.

Variables útiles:
- `HM_CYCLES=32` → usa Cycles (más realista) con 32 muestras.
- `HM_NO_RT=1` → EEVEE sin raytracing (más rápido).
