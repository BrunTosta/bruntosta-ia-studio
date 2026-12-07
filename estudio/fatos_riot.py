"""Confere título e descrição contra os dados oficiais da partida (Riot match-v5) antes de publicar.

Nasceu de um erro real: um texto dizia "quadra kill", mas a Riot registrava só triple (a 4.ª kill da luta
foi de um aliado). Regra: o texto só afirma o que a Riot registrou. A IA nunca inventa estatística.

Formato esperado do JSON (resumo da partida já extraído da API):
    {"campeao", "vitoria", "kda", "dano_campeoes", "multikills": {"double", "triple", "quadra", "penta"},
     "first_blood": bool}

Uso:
    python -m estudio.fatos_riot partida.json "Título que quero checar"
"""
import json
import re
import sys
from pathlib import Path

NIVEIS = {"double": 2, "duplo": 2, "triple": 3, "tripla": 3, "triplo": 3, "quadra": 4, "penta": 5}


def carregar(riot):
    return riot if isinstance(riot, dict) else json.loads(Path(riot).read_text(encoding="utf-8"))


def maior_multikill(r):
    mk = r.get("multikills") or {}
    for nome, n in (("penta", 5), ("quadra", 4), ("triple", 3), ("double", 2)):
        if mk.get(nome, 0) > 0:
            return n
    return 1 if str(r.get("kda", "0/")).split("/")[0] != "0" else 0


def checar_texto(texto, riot):
    r = carregar(riot)
    maior = maior_multikill(r)
    probs = []
    for m in re.finditer(r"\b(double|duplo|triple|tripla|triplo|quadra|penta)\s*-?\s*kill", texto, re.I):
        if re.match(r"\s*(isso|mesmo|ou|\w{0,6})?\s*\?", texto[m.end():m.end() + 12]):
            continue  # pergunta não é afirmação
        if NIVEIS[m.group(1).lower()] > maior:
            probs.append(f"'{m.group(0)}', mas a Riot registra no máximo "
                         f"{['nenhuma', 'kill', 'double', 'triple', 'quadra', 'penta'][maior]}")
    if re.search(r"\bfirst\s*blood\b", texto, re.I) and not r.get("first_blood"):
        probs.append("fala em first blood, mas o first blood não foi do jogador")
    if re.search(r"\b(vit[óo]ria|ganhamos|venci)\b", texto, re.I) and not r.get("vitoria"):
        probs.append("fala em vitória, mas a partida foi derrota")
    return sorted(set(probs))


if __name__ == "__main__":
    p = checar_texto(sys.argv[2], sys.argv[1])
    print("\n".join(p) if p else "ok: nada contradiz a Riot")
    sys.exit(1 if p else 0)
