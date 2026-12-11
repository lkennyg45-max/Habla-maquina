"""Efectos de sonido ORIGINALES sintetizados (numpy) para ¡HABLA, MÁQUINA!

Sin muestras de terceros: todo se genera matemáticamente, así que los derechos
son del canal (apto para monetizar). 48 kHz, 24 bits, WAV mono/estéreo.

Uso: python sfx_synth.py <carpeta_salida>
"""
import os
import sys
import wave

import numpy as np

SR = 48000
rng = np.random.default_rng(7)
OUT = sys.argv[1] if len(sys.argv) > 1 else "."
os.makedirs(OUT, exist_ok=True)


def t_axis(dur):
    return np.arange(int(dur * SR)) / SR


def env_adsr(n, a=0.01, d=0.1, s=0.7, r=0.2):
    a_n, d_n, r_n = int(a * SR), int(d * SR), int(r * SR)
    s_n = max(0, n - a_n - d_n - r_n)
    e = np.concatenate([np.linspace(0, 1, a_n, endpoint=False), np.linspace(1, s, d_n, endpoint=False),
                        np.full(s_n, s), np.linspace(s, 0, r_n)])
    return np.pad(e, (0, max(0, n - len(e))))[:n]


def onepole_lp(x, fc):
    """Paso bajo de 1 polo con frecuencia de corte variable (array o escalar)."""
    fc = np.broadcast_to(np.asarray(fc, dtype=float), x.shape)
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc = (1 - a[i]) * x[i] + a[i] * acc
        y[i] = acc
    return y


def bandpass(x, fc, q=2.0):
    """Biquad pasa-banda con fc variable (array)."""
    fc = np.broadcast_to(np.asarray(fc, dtype=float), x.shape)
    y = np.zeros_like(x)
    x1 = x2 = y1 = y2 = 0.0
    for i in range(len(x)):
        w0 = 2 * np.pi * fc[i] / SR
        al = np.sin(w0) / (2 * q)
        b0, b2 = al, -al
        a0, a1, a2 = 1 + al, -2 * np.cos(w0), 1 - al
        yi = (b0 * x[i] + b2 * x2 - a1 * y1 - a2 * y2) / a0
        x2, x1 = x1, x[i]
        y2, y1 = y1, yi
        y[i] = yi
    return y


def norm(x, peak=0.89):
    m = np.max(np.abs(x)) or 1.0
    return x / m * peak


def save(name, x, stereo_width=0.0):
    x = norm(x)
    if stereo_width:
        d = int(0.012 * SR)
        r = np.concatenate([np.zeros(d), x[:-d]])
        st = np.stack([x, x * (1 - stereo_width) + r * stereo_width], axis=1)
    else:
        st = x[:, None]
    pcm = (np.clip(st, -1, 1) * (2 ** 23 - 1)).astype(np.int32)
    raw = bytearray()
    for v in pcm.reshape(-1):
        raw += int(v).to_bytes(4, "little", signed=True)[:3]
    path = os.path.join(OUT, name)
    with wave.open(path, "wb") as w:
        w.setnchannels(st.shape[1])
        w.setsampwidth(3)
        w.setframerate(SR)
        w.writeframes(bytes(raw))
    print("ok", path, f"{len(x) / SR:.2f}s")


def engine_tone(rpm_curve, cyl=4, rough=0.25):
    """Motor de 4T: pulsos de combustión a (rpm/60)*(cyl/2) Hz con armónicos y ruido."""
    f_fire = rpm_curve / 60.0 * cyl / 2
    ph = np.cumsum(f_fire / SR)
    pulse = np.exp(-((ph % 1.0) * 9.0)) - 0.11  # pulso de escape por combustión
    jitter = 1 + rough * rng.standard_normal(len(ph)) * 0.15
    body = pulse * jitter
    sub = np.sin(2 * np.pi * ph * 0.5) * 0.35   # media orden (carácter)
    noise = onepole_lp(rng.standard_normal(len(ph)), 900) * 0.25
    x = body + sub + noise * (0.4 + rpm_curve / 8000)
    return onepole_lp(x, 1200 + rpm_curve * 0.6)


def turbine_whine(speed, base=1800, top=9000):
    """Silbido de turbina: tono principal + armónico de álabes, sube con la velocidad (0..1)."""
    f = base + (top - base) * speed
    ph = np.cumsum(f / SR)
    x = np.sin(2 * np.pi * ph) * 0.6 + np.sin(2 * np.pi * ph * 2.01) * 0.25 + np.sin(2 * np.pi * ph * 0.5) * 0.1
    hiss = bandpass(rng.standard_normal(len(f)), f * 0.8, q=3.0) * 0.4
    return (x + hiss) * (0.15 + 0.85 * speed)


# 1. Arranque de motor (marcha de arranque + encendido + ralentí)
t = t_axis(4.0)
starter_f = 11 + 3 * np.sin(2 * np.pi * 1.3 * t)
starter = (np.sign(np.sin(2 * np.pi * np.cumsum(starter_f / SR))) * 0.5 +
           onepole_lp(rng.standard_normal(len(t)), 2500) * 0.3) * (t < 1.4)
rpm = np.where(t < 1.4, 220, np.interp(t, [1.4, 1.8, 2.6, 4.0], [220, 1700, 900, 850]))
eng = engine_tone(rpm) * (t >= 1.25)
save("SFX_01_arranque_motor.wav", starter * env_adsr(len(t), 0.05, 0.1, 1, 0.1) + eng * env_adsr(len(t), 0.02, 0.2, 1, 0.3), 0.3)

# 2. Ralentí en bucle (8 s, cola y cabeza cruzadas para loop)
t = t_axis(8.0)
idle = engine_tone(np.full(len(t), 850) + 25 * np.sin(2 * np.pi * 0.4 * t))
fade = int(0.5 * SR)
loop = idle.copy()
loop[:fade] = idle[:fade] * np.linspace(0, 1, fade) + idle[-fade:] * np.linspace(1, 0, fade)
save("SFX_02_ralenti_loop.wav", loop[:-fade], 0.3)

# 3. Motor acelerando (ralentí -> 6500 rpm -> suelta)
t = t_axis(5.0)
rpm = np.interp(t, [0, 0.3, 3.2, 3.4, 5.0], [850, 1200, 6500, 6200, 1400])
save("SFX_03_motor_acelerando.wav", engine_tone(rpm) * env_adsr(len(t), 0.05, 0.1, 1, 0.4), 0.3)

# 4. Turbo cargando (spool) — silbido que sube progresivamente (turbo lag)
t = t_axis(4.0)
spd = np.clip((t - 0.4) / 3.0, 0, 1) ** 1.7
save("SFX_04_turbo_spool.wav", turbine_whine(spd) * env_adsr(len(t), 0.2, 0.1, 1, 0.3), 0.4)

# 5. Giro de turbina estable (loop 6 s)
t = t_axis(6.0)
spd = 0.7 + 0.02 * np.sin(2 * np.pi * 0.7 * t)
save("SFX_05_turbina_giro_loop.wav", turbine_whine(spd), 0.4)

# 6. Flujo de aire (admisión) — ruido rosa filtrado con "respiración"
t = t_axis(5.0)
white = rng.standard_normal(len(t))
pink = onepole_lp(white, 1200) + onepole_lp(white, 300) * 0.6
air = bandpass(pink, 600 + 400 * np.sin(2 * np.pi * 0.35 * t), q=0.7)
save("SFX_06_flujo_aire.wav", air * env_adsr(len(t), 0.6, 0.2, 1, 0.8), 0.6)

# 7. Blow-off "PSSSHHH" (descarga a la atmósfera)
t = t_axis(1.6)
n = rng.standard_normal(len(t))
sweep = np.interp(t, [0, 0.08, 1.6], [2500, 5200, 1800])
bo = bandpass(n, sweep, q=1.2) * 0.8 + onepole_lp(n, 7000) * 0.35
envb = np.interp(t, [0, 0.015, 0.12, 1.6], [0, 1, 0.8, 0]) ** 1.4
flutter = 1 + 0.25 * np.sin(2 * np.pi * 38 * t) * np.exp(-t * 2)
save("SFX_07_blowoff_pssh.wav", bo * envb * flutter, 0.5)

# 8. Válvula recirculadora (más corta y apagada, para comparar)
t = t_axis(0.9)
rc = onepole_lp(bandpass(rng.standard_normal(len(t)), 1600, q=1.0), 2500)
save("SFX_08_recirculadora_suave.wav", rc * np.interp(t, [0, 0.03, 0.9], [0, 1, 0]))

# 9. Wastegate: "clac" metálico de válvula + soplido de gas grave
t = t_axis(1.4)
modes = [(1830, 0.9, 18), (2710, 0.6, 25), (4420, 0.4, 32), (640, 0.5, 12)]
clack = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in modes)
gas = onepole_lp(rng.standard_normal(len(t)), 500) * np.interp(t, [0, 0.05, 0.5, 1.4], [0, 0.9, 0.6, 0])
save("SFX_09_wastegate_valvula.wav", clack * 0.6 + gas, 0.3)

# 10-12. Golpes mecánicos (3 variantes)
for i, (f0, dec) in enumerate(((310, 9), (520, 14), (180, 6))):
    t = t_axis(1.2)
    hit = sum((0.9 / (k + 1)) * np.sin(2 * np.pi * f0 * r * t) * np.exp(-t * dec * (1 + k * 0.6))
              for k, r in enumerate((1.0, 2.76, 5.4, 8.9)))
    click = onepole_lp(rng.standard_normal(len(t)), 6000) * np.exp(-t * 120)
    save(f"SFX_{10 + i}_golpe_metalico_{chr(97 + i)}.wav", hit + click * 0.6)

# 13. Explosión cómica (pop + estruendo + cascabeleo de tuercas)
t = t_axis(2.2)
pop = np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, 0.15], [160, 40]) / SR)) * np.exp(-t * 6)
rumble = onepole_lp(rng.standard_normal(len(t)), np.interp(t, [0, 0.05, 2.2], [3000, 900, 120])) * np.exp(-t * 2.2)
bits = np.zeros(len(t))
for k in range(9):
    st = int((0.35 + 0.15 * k + rng.random() * 0.08) * SR)
    if st < len(t) - 2000:
        tt = t[: len(t) - st]
        bits[st:] += 0.25 * np.sin(2 * np.pi * (2400 + 500 * rng.random()) * tt) * np.exp(-tt * 60)
save("SFX_13_explosion_comica.wav", pop * 1.2 + rumble * 1.4 + bits, 0.5)

# 14. Boing (pistón sale despedido)
t = t_axis(1.1)
fb = 220 + 160 * np.sin(2 * np.pi * 7 * t) * np.exp(-t * 2.5) + 300 * t
save("SFX_14_boing.wav", np.sin(2 * np.pi * np.cumsum(fb / SR)) * env_adsr(len(t), 0.005, 0.1, 0.8, 0.6))

# 15. Gulp nervioso (pistón traga saliva)
t = t_axis(0.45)
fg = np.interp(t, [0, 0.12, 0.45], [500, 170, 140])
gulp = np.sin(2 * np.pi * np.cumsum(fg / SR)) * np.interp(t, [0, 0.03, 0.2, 0.45], [0, 1, 0.5, 0])
save("SFX_15_gulp_piston.wav", bandpass(gulp + 0.1 * rng.standard_normal(len(t)), 400, 1.5) + gulp * 0.6)

# 16. Clic de gafas (latón)
t = t_axis(0.35)
click = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in ((3200, 60), (5100, 90), (1250, 45)))
save("SFX_16_clic_gafas.wav", click * np.exp(-t * 20))

# 17. Whoosh (transiciones / entrada del turbo)
t = t_axis(1.0)
wf = np.interp(t, [0, 0.55, 1.0], [400, 2600, 600])
wh = bandpass(rng.standard_normal(len(t)), wf, q=1.4) * np.sin(np.pi * np.clip(t / 1.0, 0, 1)) ** 2
save("SFX_17_whoosh.wav", wh, 0.7)

# 18. Chirrido de susto (reacción pistones, sin palabras)
t = t_axis(0.6)
fe = np.interp(t, [0, 0.1, 0.6], [700, 1500, 1350]) * (1 + 0.04 * np.sin(2 * np.pi * 30 * t))
eek = np.sign(np.sin(2 * np.pi * np.cumsum(fe / SR))) * 0.3 + np.sin(2 * np.pi * np.cumsum(fe / SR))
save("SFX_18_chillido_susto_piston.wav", onepole_lp(eek, 3500) * env_adsr(len(t), 0.01, 0.05, 0.8, 0.25))

# 19. "Ta-dá" metálico del turbo (dos golpes de campana)
t = t_axis(1.5)
bell = lambda f: sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * d) for r, a, d in ((1, 1, 3), (2.4, 0.5, 5), (5.1, 0.25, 8)))
tada = bell(880) * (t < 0.2) * 0.6
second = np.concatenate([np.zeros(int(0.18 * SR)), bell(1318)[: len(t) - int(0.18 * SR)]])
save("SFX_19_tada_metalico.wav", tada + second, 0.4)

# 20. Pedal pisado (golpe sordo de pie + clic)
t = t_axis(0.4)
ped = onepole_lp(rng.standard_normal(len(t)), 300) * np.exp(-t * 25) + 0.3 * np.sin(2 * np.pi * 95 * t) * np.exp(-t * 18)
save("SFX_20_pedal.wav", ped)

# 21. Mariposa de admisión cerrándose (clic + silbido corto)
t = t_axis(0.5)
thr = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in ((2100, 70), (3900, 110))) * 0.5
thr += bandpass(rng.standard_normal(len(t)), 3000, 2.0) * np.interp(t, [0, 0.02, 0.5], [0, 0.6, 0])
save("SFX_21_mariposa_cierra.wav", thr)
print("SFX_DONE")
