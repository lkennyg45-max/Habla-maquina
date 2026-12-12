"""Codifica todos los clips renderizados (MP4 16:9, 9:16 y previo con efectos).

Uso: python3 encode_todos.py <dir_frames_base> <dir_salida_04_VIDEO> <dir_sfx>
Cada clip se codifica solo si sus frames están completos y el MP4 aún no existe.
"""
import os
import subprocess
import sys

BASE, OUT, SFX = sys.argv[1:4]
HERE = os.path.dirname(os.path.abspath(__file__))


def pan(x0, x1, t0, t1):
    return f"{x0}+({x1}-{x0})*if(lt(t,{t0}),0,if(gt(t,{t1}),1,(1-cos(PI*(t-{t0})/({t1}-{t0})))/2))"


CLIPS = [
    # (dir_frames, frames, escena, nombre, crop_x, cues "seg:archivo:dB")
    ("e01c02", 120, "escena_01", "EP01_E01_C02_titulo", "656",
     ["0.1:SFX_17_whoosh.wav:-6", "0.85:SFX_10_golpe_metalico_a.wav:-2", "1.2:SFX_12_golpe_metalico_c.wav:-2",
      "1.7:SFX_19_tada_metalico.wav:-6"]),
    ("e03c01", 336, "escena_03", "EP01_E03_C01_corte_turbo", "656",
     ["0:SFX_05_turbina_giro_loop.wav:-12", "6:SFX_05_turbina_giro_loop.wav:-12", "0.4:SFX_06_flujo_aire.wav:-12",
      "2.5:SFX_06_flujo_aire.wav:-8", "7.5:SFX_06_flujo_aire.wav:-8"]),
    ("e03c02", 288, "escena_03", "EP01_E03_C02_gag_piston", pan(420, 1050, 9.6, 11.0),
     ["0:SFX_05_turbina_giro_loop.wav:-12", "6:SFX_05_turbina_giro_loop.wav:-14", "0.5:SFX_06_flujo_aire.wav:-6",
      "2.3:SFX_18_chillido_susto_piston.wav:-10", "4.55:SFX_13_explosion_comica.wav:-1", "4.7:SFX_14_boing.wav:-4",
      "9.8:SFX_11_golpe_metalico_b.wav:-4", "9.9:SFX_14_boing.wav:-8", "10.5:SFX_19_tada_metalico.wav:-4"]),
    ("e04c01", 336, "escena_04", "EP01_E04_C01_turbo_lag", "656",
     ["1.2:SFX_20_pedal.wav:-1", "1.3:SFX_03_motor_acelerando.wav:-12", "5.6:SFX_04_turbo_spool.wav:-6",
      "9.7:SFX_17_whoosh.wav:-4", "10.0:SFX_14_boing.wav:-6", "10.1:SFX_18_chillido_susto_piston.wav:-12"]),
    ("e05c01v2", 288, "escena_05", "EP01_E05_C01_wastegate", "560",
     ["0:SFX_05_turbina_giro_loop.wav:-12", "6:SFX_05_turbina_giro_loop.wav:-12", "0:SFX_06_flujo_aire.wav:-14",
      "4.2:SFX_09_wastegate_valvula.wav:-2"]),
    ("e06c01", 288, "escena_06", "EP01_E06_C01_blowoff", "656",
     ["0:SFX_05_turbina_giro_loop.wav:-12", "0:SFX_06_flujo_aire.wav:-10", "3.5:SFX_14_boing.wav:-8",
      "3.9:SFX_20_pedal.wav:-4", "4.05:SFX_21_mariposa_cierra.wav:-2", "5.33:SFX_07_blowoff_pssh.wav:0",
      "8.6:SFX_08_recirculadora_suave.wav:-4"]),
    ("e07c01", 336, "escena_07", "EP01_E07_C01_cierre",
     f"if(lt(t,8.4),{pan(656, 1030, 1.4, 2.4)},if(lt(t,10.9),{pan(1030, 450, 8.4, 9.4)},{pan(450, 1000, 10.9, 11.8)}))",
     ["0:SFX_02_ralenti_loop.wav:-10", "1.6:SFX_17_whoosh.wav:-10", "8.9:SFX_18_chillido_susto_piston.wav:-8",
      "11.5:SFX_16_clic_gafas.wav:-2", "12.5:SFX_10_golpe_metalico_a.wav:-2", "12.6:SFX_19_tada_metalico.wav:-6"]),
]

for d, n, esc, name, crop, cues in CLIPS:
    fdir = os.path.join(BASE, d)
    if not os.path.isdir(fdir) or len([f for f in os.listdir(fdir) if f.endswith(".png")]) < n:
        print("pendiente", name)
        continue
    odir = os.path.join(OUT, esc)
    os.makedirs(odir, exist_ok=True)
    if os.path.exists(os.path.join(odir, name + ".mp4")):
        print("ya existe", name)
        continue
    tmp = os.path.join("/tmp/enc_all", name)
    os.makedirs("/tmp/enc_all", exist_ok=True)
    env = dict(os.environ, CROP_X=crop)
    subprocess.run(["bash", os.path.join(HERE, "encode_clip.sh"), fdir, tmp, SFX] + cues, check=True, env=env)
    for suf in ("", "_9x16", "_preview_sfx"):
        subprocess.run(["cp", f"{tmp}{suf}.mp4", odir], check=True)
    print("OK", name)
