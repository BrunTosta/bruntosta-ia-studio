"""Legenda que acompanha a fala palavra por palavra (ASS), a partir da transcrição de estudio.transcrever.

Blocos de até N palavras; um bloco nunca atravessa uma pausa longa; correções por regex (gírias e nomes
que o Whisper erra, ex.: "let game" -> "late game").

Uso:
    python -m estudio.legenda transcricao.json saida.ass [--palavras 4] [--fonte Anton]
    ffmpeg -i video.mp4 -vf "ass=saida.ass" -c:a copy legendado.mp4
"""
import argparse
import json
import re
from pathlib import Path

CORRECOES = [(r"\blet game\b", "late game"), (r"\blet\b", "late")]

CABECALHO = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: fala,{fonte},78,&H00FFFFFF,&H000000FF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,6,2,2,80,80,90,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def tempo(x):
    h, r = divmod(max(0.0, x), 3600)
    m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def corrigir(txt, correcoes=CORRECOES):
    for pad, novo in correcoes:
        txt = re.sub(pad, novo, txt, flags=re.I)
    return txt


def blocos(transcricao, max_palavras=4, pausa=0.6):
    pal = [p for s in transcricao["segmentos"] for p in s["palavras"]]
    atual, out = [], []
    for p in pal:
        if atual and (len(atual) >= max_palavras or p[0] - atual[-1][1] > pausa):
            out.append(atual); atual = []
        atual.append(p)
    if atual:
        out.append(atual)
    return [(b[0][0], b[-1][1], corrigir("".join(w[2] for w in b).strip())) for b in out]


def escrever_ass(transcricao, saida, max_palavras=4, fonte="Arial Black"):
    linhas = [CABECALHO.format(fonte=fonte)]
    for a, b, txt in blocos(transcricao, max_palavras):
        linhas.append(f"Dialogue: 0,{tempo(a)},{tempo(b + 0.15)},fala,,0,0,0,,{txt}\n")
    Path(saida).write_text("".join(linhas), encoding="utf-8")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("transcricao"); ap.add_argument("saida")
    ap.add_argument("--palavras", type=int, default=4); ap.add_argument("--fonte", default="Arial Black")
    a = ap.parse_args()
    escrever_ass(json.loads(Path(a.transcricao).read_text(encoding="utf-8")), a.saida, a.palavras, a.fonte)
    print("ok", a.saida)
