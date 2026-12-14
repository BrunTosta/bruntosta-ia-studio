"""Áudio de entrega: medir eco e chiado, cancelar a voz duplicada e normalizar UMA vez, com ganho constante.

Por que existe (caso real, dez/2026): um vídeo saiu com o áudio "estático e com eco". Medição:
  1. a voz da IA estava gravada duas vezes no OBS (cópia ~54 ms depois, força 0,25–0,34 na autocorrelação);
  2. o loudnorm dinâmico aplicado trecho a trecho, e de novo no final, subiu o piso de ruído ~8 dB.
Regras que viraram código:
  - nunca loudnorm por trecho nem dinâmico em cadeia: `normalizar()` aplica um ganho constante + limitador só nos picos
    (loudnorm com linear=true cai sozinho no modo dinâmico quando o pico não cabe);
  - cancelar o eco só nos trechos da voz duplicada (`cancelar_eco`), procurando atraso e força em cada fala;
  - medir antes de entregar (`medir`): se o eco passar de 0,1 ou o piso de ruído subir > 3 dB, não entrega.

Uso:
  python -m estudio.audio medir video.mp4 120 20            # eco (ms, força) e piso/pico de ruído em dB
  python -m estudio.audio normalizar entrada.wav saida.wav  # -14 LUFS, TP -1,5, ganho constante
"""
import json
import subprocess
import sys

import numpy as np
from scipy.signal import lfilter

SR = 48000


def ler(arquivo, ini=0.0, dur=None, sr=16000, faixa="0:a:0", canais=1):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(ini)] + (["-t", str(dur)] if dur else []) + [
        "-i", arquivo, "-map", faixa, "-ac", str(canais), "-ar", str(sr), "-f", "f32le", "-"]
    y = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, "<f4")
    return y.reshape(-1, canais) if canais > 1 else y


def _autocorr(x):
    x = x - x.mean(); n = len(x)
    f = np.fft.rfft(x, 2 * n); a = np.fft.irfft(f * np.conj(f))[:n]
    return a / (a[0] + 1e-12)


def eco(x, sr=16000, de_ms=15, ate_ms=400):
    """(atraso em ms, força) do pico de autocorrelação entre de_ms e ate_ms. Força > ~0,2 em voz = cópia audível."""
    a = _autocorr(x); lo, hi = int(de_ms * sr / 1000), int(ate_ms * sr / 1000)
    k = lo + int(np.argmax(a[lo:hi])); return round(1000 * k / sr), round(float(a[k]), 3)


def ruido(x, sr=16000):
    """(piso p10, fala p95) em dB, por blocos de 25 ms."""
    b = int(0.025 * sr); fr = x[: len(x) // b * b].reshape(-1, b); r = np.sqrt((fr ** 2).mean(1)) + 1e-9
    return round(float(20 * np.log10(np.percentile(r, 10))), 1), round(float(20 * np.log10(np.percentile(r, 95))), 1)


def medir(arquivo, ini, dur):
    x = ler(arquivo, ini, dur)
    return {"eco_ms_forca": eco(x), "piso_fala_db": ruido(x)}


def _inv(y, g, d):
    den = np.zeros(d + 1); den[0] = 1; den[d] = g
    return lfilter([1], den, y, axis=0)


def _forca(x, d):
    return abs(_autocorr(x)[d])


def ajustar(fala, sr=SR, atrasos_ms=range(45, 66), min_eco=0.12):
    """Procura (força g, atraso d) que zera a autocorrelação no atraso da cópia. Busca a 16 kHz (rápido)."""
    passo = max(1, sr // 16000); m = (fala.mean(1) if fala.ndim > 1 else fala)[::passo].astype(np.float64)
    melhor = (1.0, 0.0, 0)
    for dms in atrasos_ms:
        d16 = int(dms * 16); base = _forca(m, d16)
        if base < min_eco:
            continue
        for g in np.arange(0.06, 0.62, 0.02):
            v = _forca(_inv(m, g, d16), d16)
            if v < melhor[0]:
                melhor = (v, g, int(dms * sr / 1000))
    return melhor[1], melhor[2]


def cancelar_eco(y, trechos, sr=SR, transicao=0.04):
    """y: (n,) ou (n, 2). trechos: [(ini_s, fim_s)] só onde a voz duplicada fala. Devolve (y, registro)."""
    y = y.copy(); log = []
    for a, b in trechos:
        j0, j1 = max(0, int(a * sr)), min(len(y), int(b * sr))
        if j1 - j0 < sr // 2:
            continue
        g, d = ajustar(y[j0:j1], sr)
        if g < 0.08:
            continue
        i0, i1 = max(0, j0 - int(0.12 * sr)), min(len(y), j1 + int(0.2 * sr))
        pre = max(0, i0 - 4 * d); lim = _inv(y[pre:i1], g, d)[i0 - pre:]
        n = i1 - i0; tr = min(int(transicao * sr), n // 4)
        w = np.ones(n); w[:tr] = np.linspace(0, 1, tr); w[-tr:] = np.linspace(1, 0, tr)
        if y.ndim > 1:
            w = w[:, None]
        y[i0:i1] = y[i0:i1] * (1 - w) + lim * w
        log.append({"ini": a, "forca": round(float(g), 2), "atraso_ms": round(1000 * d / sr, 1)})
    return y, log


def normalizar(entrada, saida, alvo=-14.0, pico=-1.5, sr=SR):
    """Ganho CONSTANTE até o alvo + limitador só nos picos. (loudnorm com linear=true cai sozinho no modo dinâmico
    quando o pico não cabe — foi o que bombeou o chiado; por isso não usamos loudnorm para aplicar.)"""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(entrada), "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    resumo = r[r.rindex("Summary:"):]
    i_lufs = float(resumo.split("I:")[1].split("LUFS")[0])
    ganho = alvo - i_lufs
    lim = 10 ** (pico / 20)
    af = f"volume={ganho:.2f}dB,alimiter=limit={lim:.4f}:attack=5:release=60:level=disabled,aresample={sr}"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(entrada), "-af", af, "-ar", str(sr), str(saida)], check=True)
    return round(i_lufs, 1), round(ganho, 1)


if __name__ == "__main__":
    if len(sys.argv) >= 5 and sys.argv[1] == "medir":
        print(json.dumps(medir(sys.argv[2], float(sys.argv[3]), float(sys.argv[4])), ensure_ascii=False))
    elif len(sys.argv) >= 4 and sys.argv[1] == "normalizar":
        normalizar(sys.argv[2], sys.argv[3]); print("ok")
    else:
        print(__doc__)
