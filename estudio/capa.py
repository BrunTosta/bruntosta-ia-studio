"""Capa de YouTube: cenário ilustrado + o rosto REAL da webcam integrado (sem cara de recortado e colado).

Passos: recorte (rembg) -> casa a cor com o cenário -> luz lateral colorida + contorno -> sombra suave ->
vinheta e grão únicos por cima de tudo -> texto com contorno.

Uso:
    python -m estudio.capa cenario.png webcam.mp4 12.5 capa.jpg --texto "PARECE EDIT?" \
        [--altura 0.47] [--x 0.10] [--busto 0.62] [--lado esq] [--luz 184,97,255] [--fonte Anton-Regular.ttf]
"""
import argparse
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1280, 720


def recortar(video, t):
    from rembg import new_session, remove
    with tempfile.TemporaryDirectory() as d:
        q = Path(d) / "q.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", str(video), "-frames:v", "1", str(q)],
                       check=True)
        return remove(Image.open(q).convert("RGB"), session=new_session("birefnet-portrait"))


def compor(cenario, pessoa, saida, texto="", altura=0.47, x=0.10, busto=0.62, lado="esq",
           luz=(184, 97, 255), fonte=None):
    p = pessoa.convert("RGBA")
    bb = p.split()[-1].getbbox()
    p = p.crop((bb[0], bb[1], bb[2], bb[1] + int((bb[3] - bb[1]) * busto)))
    alt = int(H * altura)
    p = p.resize((int(p.width * alt / p.height), alt), Image.LANCZOS)

    B = np.asarray(Image.open(cenario).convert("RGB").resize((W, H), Image.LANCZOS)).astype(float) / 255
    P = np.asarray(p).astype(float) / 255
    rgb, a = P[..., :3], P[..., 3:4]

    m = a[..., 0] > 0.5                                  # 1) cor: 45% em direção ao cenário
    for c in range(3):
        mu, sd = rgb[..., c][m].mean(), rgb[..., c][m].std()
        alvo = (rgb[..., c] - mu) / (sd + 1e-6) * (sd * .75 + B[..., c].std() * .25) + (mu * .6 + B[..., c].mean() * .4)
        rgb[..., c] = rgb[..., c] * .55 + alvo * .45
    g = rgb.mean(2, keepdims=True)
    rgb = np.clip((np.clip(g + (rgb - g) * 1.25, 0, 1) - .5) * 1.12 + .52, 0, 1)

    h_, w_ = a.shape[:2]                                 # 2) luz lateral + contorno
    alpha = Image.fromarray((a[..., 0] * 255).astype(np.uint8))
    desl = Image.new("L", alpha.size); desl.paste(alpha, (-18, 0))
    borda = np.clip(np.asarray(alpha.filter(ImageFilter.GaussianBlur(1))) / 255.
                    - np.asarray(desl.filter(ImageFilter.GaussianBlur(8))) / 255., 0, 1)[..., None]
    cor = np.array(luz) / 255
    grad = np.linspace(0, 1, w_)[None, :, None] ** 1.6
    rgb = np.clip(rgb + cor * .22 * grad + cor * borda * .95, 0, 1) * (.82 + .18 * np.linspace(0, 1, w_)[None, :, None])

    x0, y0 = -int(w_ * x), H - h_ + int(h_ * .04)        # 3) posição + sombra
    sh = Image.new("L", (W, H)); sh.paste(alpha, (x0 + 30, y0 + 10))
    out = B * (1 - np.asarray(sh.filter(ImageFilter.GaussianBlur(28)))[..., None] / 255 * .55)
    camada, am = np.zeros_like(out), np.zeros((H, W, 1))
    ys, xs = slice(max(0, y0), min(H, y0 + h_)), slice(max(0, x0), min(W, x0 + w_))
    py, px = slice(ys.start - y0, ys.stop - y0), slice(xs.start - x0, xs.stop - x0)
    camada[ys, xs], am[ys, xs] = rgb[py, px], a[py, px]
    am = np.asarray(Image.fromarray((am[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)))[..., None] / 255
    out = out * (1 - am) + camada * am

    yy, xx = np.mgrid[0:H, 0:W]                          # 4) vinheta + grão únicos
    out *= (1 - .28 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2))[..., None]
    out = np.clip(out + np.random.default_rng(7).normal(0, .018, (H, W, 1)), 0, 1)
    img = Image.fromarray((out * 255).astype(np.uint8))

    if texto:                                            # 5) texto
        f = ImageFont.truetype(fonte, 128) if fonte else ImageFont.load_default(128)
        d = ImageDraw.Draw(img)
        tx = 40 if lado == "esq" else W - d.textlength(texto, font=f) - 40
        d.text((tx, 18), texto, font=f, fill=(255, 221, 40), stroke_width=9, stroke_fill=(10, 0, 20))
    img.save(saida, quality=95)
    return saida


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cenario"); ap.add_argument("webcam"); ap.add_argument("t", type=float); ap.add_argument("saida")
    ap.add_argument("--texto", default=""); ap.add_argument("--altura", type=float, default=.47)
    ap.add_argument("--x", type=float, default=.10); ap.add_argument("--busto", type=float, default=.62)
    ap.add_argument("--lado", default="esq"); ap.add_argument("--luz", default="184,97,255")
    ap.add_argument("--fonte")
    r = ap.parse_args()
    compor(r.cenario, recortar(r.webcam, r.t), r.saida, r.texto, r.altura, r.x, r.busto, r.lado,
           tuple(int(v) for v in r.luz.split(",")), r.fonte)
    print("ok", r.saida)
