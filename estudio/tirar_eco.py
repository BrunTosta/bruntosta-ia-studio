"""Reduz um eco curto (cópia atrasada e mais abafada da mesma voz) em trechos escolhidos do áudio.

Caso real: a voz de uma IA chegava duas vezes no OBS (captura do Discord + microfone do headset),
a 2.ª cópia ~47 ms depois e sem agudos. Filtro inverso de pente: y[n] = x[n] - g * passa-baixa(y[n - D]),
com g escolhido por janela (minimiza a autocorrelação no atraso D). Corta o eco mais ou menos pela metade.
"""
import numpy as np
from scipy.signal import butter, lfilter

SR = 48000


def _autocorr(x):
    x = x - x.mean()
    X = np.fft.rfft(x, 2 * len(x))
    a = np.fft.irfft(X * np.conj(X))
    return a / (a[0] + 1e-12)


def _desfazer(x, g, D, fc=3000, sr=SR):
    b, a = butter(2, fc / (sr / 2))
    y = np.zeros_like(x)
    zi = np.zeros(max(len(a), len(b)) - 1)
    for i in range(0, len(x), D):
        n = min(D, len(x) - i)
        prev = y[i - D:i - D + n] if i >= D else np.zeros(n)
        f, zi = lfilter(b, a, prev, zi=zi)
        y[i:i + n] = x[i:i + n] - g * f
    return y


def tirar_eco(audio, janelas, atraso_ms=47.4, sr=SR):
    """audio: array (n, canais) float; janelas: [(ini_s, fim_s), ...] onde só a voz com eco aparece."""
    D = int(round(atraso_ms * sr / 1000))
    out = audio.copy()
    for a, b in janelas:
        i0, i1 = max(0, int((a - 0.05) * sr)), min(len(audio), int((b + 0.3) * sr))
        if i1 - i0 < sr // 2:
            continue
        mono = audio[i0:i1].mean(1)
        antes = _autocorr(mono)[D - 100:D + 100].max()
        melhor = (antes, 0.0)
        for g in np.arange(0.2, 0.86, 0.05):
            r = abs(_autocorr(_desfazer(mono, g, D, sr=sr))[D - 100:D + 100]).max()
            if r < melhor[0]:
                melhor = (r, float(g))
        if melhor[1] == 0:
            continue
        proc = np.stack([_desfazer(audio[i0:i1, c], melhor[1], D, sr=sr) for c in range(audio.shape[1])], 1)
        rampa = np.ones(i1 - i0)
        k = int(0.02 * sr)
        rampa[:k], rampa[-k:] = np.linspace(0, 1, k), np.linspace(1, 0, k)
        out[i0:i1] = audio[i0:i1] * (1 - rampa[:, None]) + proc * rampa[:, None]
    return out
