"""Acha o deslocamento entre duas gravações do mesmo momento (ex.: VOD da live x gravação local) pelo áudio.

Correlação cruzada do envelope de volume (10 ms) em 3 pontos, para conferir que não há deriva.
Resultado: tempo_no_B = tempo_no_A + OFFSET.

Uso:
    python -m estudio.sincronizar gravacao_local.mp4 vod_da_live.mp4 --palpite 5408 [--janela 60]
"""
import argparse
import subprocess

import numpy as np

SR = 8000


def pcm(arq, a, d, faixa="0:a:0"):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-t", f"{d:.3f}", "-i", str(arq), "-map", faixa,
           "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, "<f4").astype(float)


def envelope(x):
    k = SR // 100
    x = np.abs(x)[: len(x) // k * k].reshape(-1, k).mean(1)
    return (x - x.mean()) / (x.std() + 1e-9)


def offset(a, b, palpite, janela=60, pontos=(60, 200, 400), trecho=30):
    res = []
    for t in pontos:
        ref = envelope(pcm(a, t, trecho))
        ini = max(0.0, t + palpite - janela)
        alvo = envelope(pcm(b, ini, 2 * janela + trecho))
        c = np.correlate(alvo, ref, "valid")
        i = int(c.argmax())
        res.append({"t_a": t, "offset": round(ini + i / 100 - t, 2), "pico": round(float(c.max() / len(ref)), 3)})
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("a"); ap.add_argument("b")
    ap.add_argument("--palpite", type=float, required=True, help="diferença aproximada em segundos (b - a)")
    ap.add_argument("--janela", type=float, default=60)
    r = ap.parse_args()
    for linha in offset(r.a, r.b, r.palpite, r.janela):
        print(linha)
