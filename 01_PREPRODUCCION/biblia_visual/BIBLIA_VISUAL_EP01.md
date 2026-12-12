# Biblia visual — ¡HABLA, MÁQUINA! · v1

> Fuente de verdad: `scripts/hm_lib.py`. Los personajes **no se dibujan de nuevo en cada plano**:
> todas las escenas llaman a `build_turbo()` y `build_piston()`. Cambiar el diseño = cambiar
> la librería y subir versión (v1 → v2), nunca retocar un plano suelto.

Imágenes de referencia: `img/` (renders de la propia librería).

## 1. Paleta
| Nombre | Hex | Uso |
|---|---|---|
| Negro | `#0B0C0E` | Fondos, gomas, sombras |
| Grafito | `#2A2D33` | Bloque motor, carcasa central, cejas |
| Acero | `#8E959E` | Bielas, cigüeñal, brazos, tornillos |
| Aluminio | `#C4C8CE` | Carcasa de compresor (Turbo), pistones |
| Naranja | `#FF6A13` | Acento de marca: bridas, tapa de balancines, **gases de escape**, neón inferior |
| Ámbar | `#FFB020` | Lentes de las gafas, destellos de combustión |
| Azul frío | `#3FA9F5` | Luz de contra, neón superior, **aire de admisión** |
| Blanco guante | `#F4F2EE` | Guantes del Turbo |
| Cuero | `#4A2E1F` | Correa de las gafas |

**Código de flujos (obligatorio):** aire de admisión = azul frío · gases de escape = naranja/ámbar. Nunca se mezclan ni comparten conducto.

## 2. El Turbo (diseño definitivo v2 — 12 dic 2026)
> v1 descartado por Kenny: "no parece turbo". v2 usa la silueta real de un turbocompresor.
- **Frente = carcasa de compresor** de aluminio cepillado con **caracol en espiral real** (sección creciente) y **salida tangencial** arriba con brida naranja. Corona de 10 pernos.
- **Boca = boca de admisión** del compresor, con labio naranja y la **rueda de compresor girando dentro** (6 álabes completos + 6 intercalados, tuerca naranja). Literalmente "respira" aire por la boca.
- **Centro:** carcasa central grafito con toma y tubo de aceite.
- **Atrás:** carcasa de turbina de fundición oscura con bordes al rojo, su propio caracol, brida de entrada de escape y salida de escape (downpipe).
- **Lateral:** **actuador de wastegate** (bote dorado con varilla hacia la turbina): se usará en la escena 05.
- **Ojos** grandes sobre la boca, párpados de aluminio al 78 % (suficiencia). Cejas grafito, la derecha arqueada.
- **Sonrisa pícara:** pliegues asimétricos en las comisuras de la boca. Variante "risa": pliegues amplios + brillo naranja en el labio.
- **Gafas de aviador:** aros de latón, lentes ámbar, correa de cuero. Arriba (sobre el caracol) por defecto; abajo sobre los ojos "en acción".
- **Brazos** de acero, **guantes blancos**. Flota, sin piernas.
- Vista lateral de referencia: `img/TURBO_ref_lateral_turbina_wastegate_v2.png` (compresor + carcasa central + turbina + actuador = silueta de turbo reconocible).

## 3. Los Pistones (diseño definitivo v1)
- Pistón realista de aluminio: corona ligeramente abombada, **3 segmentos** (2 de compresión + 1 rascador de aceite, más ancho), falda lisa, bulón visible a ambos lados.
- **Biela** de acero con pie y cabeza; dentro del motor sigue la **cinemática real biela-manivela** (calculada, no a mano).
- Ojos grandes (r = 0,14) y expresivos; párpados del mismo aluminio.
- Bocas: *tranquila* (sonrisita) y *susto* (óvalo abierto con lengua).
- Brazos pequeños que salen del bulón, manos metálicas (sin guante: el guante blanco es exclusivo del Turbo).
- Personalidad: nerviosos y dramáticos; tiritan, se agachan, salen despedidos (gag).

## 4. Motor
- 4 cilindros en línea, **corte frontal**: se ven camisas, tabiques, culata grafito con tapa de balancines naranja, cárter y cigüeñal.
- Orden de encendido 1-3-4-2: los pistones 1 y 4 suben juntos; 2 y 3 van en oposición.
- Al ralentí "de cámara lenta" para que se lea (licencia de animación, se indica en guion).

## 5. Entorno e iluminación
- Taller oscuro: suelo grafito reflectante, pared con columnas, **neón naranja abajo y azul arriba**.
- Llave ámbar cálida arriba-izquierda · contra azul fría detrás-derecha · relleno suave frontal · cenital tenue.
- Softboxes invisibles a cámara para dar reflejos al metal.
- Tonemapping AgX "Medium High Contrast".

## 6. Cámara
- Objetivos: 35 mm (generales), 40–50 mm (personajes), 65–85 mm (detalle técnico).
- Movimientos siempre motivados y suavizados (ease in/out). Nada de zooms digitales sobre imágenes fijas.
- Profundidad de campo suave (f/4–5.6) en planos de personaje.
- Altura de cámara ≈ ojos de los pistones (2–3 m) para que el espectador "esté dentro" del motor.

## 7. Reglas de continuidad
1. Turbo siempre con guantes blancos, gafas de latón/ámbar y rueda de compresor girando (nunca parada salvo gag de "dormido" en turbo lag).
2. Las gafas solo cambian de posición con una acción visible (mano que las mueve).
3. El Turbo entra desde la **derecha de cámara** y el motor está a la **izquierda** en los planos generales (eje de acción fijo).
4. Los pistones mantienen su número (1–4, de izquierda a derecha) y su biela.
5. Hollín y despeinado de los pistones solo a partir de la escena 06 (acumulativo).
6. Gags (explosiones, pistones que salen volando) se marcan con estética cartoon; las explicaciones técnicas usan el corte técnico sin gags simultáneos.

## 8. Formatos
- Master: 1920×1080, 24 fps.
- Shorts 9:16: los planos se componen dejando al personaje dentro del tercio central (zona segura vertical 608×1080) para poder recortar.

## 9. Origen de los recursos
- Modelos, materiales, animación, efectos de sonido: **originales** (generados por los scripts del repo).
- Narración: Kenny.
- Música: con licencia, pendiente (ver `LICENCIAS.md`).
