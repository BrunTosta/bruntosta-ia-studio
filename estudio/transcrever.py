"""Transcreve uma faixa de áudio com o tempo de cada palavra (faster-whisper).

Uso:
    python -m estudio.transcrever video.mp4 saida.json [--faixa 0:a:0] [--ini 0] [--fim 120] [--modelo medium]

Saída: {"faixa": ..., "segmentos": [{"inicio", "fim", "texto", "palavras": [[a, b, "palavra"], ...]}]}
"""
import argparse
import json
import subprocess
from pathlib import Path

import numpy as np


def ler_audio(video, faixa="0:a:0", ini=0.0, fim=None, sr=16000):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{ini:.3f}"]
    if fim is not None:
        cmd += ["-t", f"{fim - ini:.3f}"]
    cmd += ["-i", str(video), "-map", faixa, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, "<f4").copy()


def transcrever(video, faixa="0:a:0", ini=0.0, fim=None, modelo="medium", idioma="pt"):
    from faster_whisper import WhisperModel
    try:
        m = WhisperModel(modelo, device="cuda", compute_type="float16")
    except Exception:  # sem GPU: CPU funciona, só é mais lento
        m = WhisperModel(modelo, device="cpu", compute_type="int8")
    segs, _ = m.transcribe(ler_audio(video, faixa, ini, fim), language=idioma, word_timestamps=True,
                           vad_filter=True, condition_on_previous_text=False)
    out = []
    for s in segs:
        pal = [[round(w.start + ini, 2), round(w.end + ini, 2), w.word] for w in (s.words or [])]
        out.append({"inicio": round(s.start + ini, 2), "fim": round(s.end + ini, 2), "texto": s.text.strip(),
                    "palavras": pal})
    return {"faixa": f"{Path(video).name} {faixa}", "segmentos": out}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("saida")
    ap.add_argument("--faixa", default="0:a:0"); ap.add_argument("--ini", type=float, default=0.0)
    ap.add_argument("--fim", type=float); ap.add_argument("--modelo", default="medium")
    ap.add_argument("--idioma", default="pt")
    a = ap.parse_args()
    d = transcrever(a.video, a.faixa, a.ini, a.fim, a.modelo, a.idioma)
    Path(a.saida).write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    print("ok", len(d["segmentos"]), "falas")
