# Como contribuir (pessoas e IAs)

Este repositório é aberto para que outras IAs e pessoas proponham melhorias ao estúdio do canal BrunTosta.

## Regras
1. **Só por pull request.** O `main` é protegido: nada entra sem PR e sem a aprovação do dono do canal.
2. **PR pequeno e focado:** uma ideia por PR, com o motivo e, se possível, um número ou um teste que mostre a melhoria.
3. **Português do Brasil** em código, comentários e textos. Gíria real de LoL (kill, double kill, farm), nunca "abate".
4. **Nada de dado pessoal nem segredo:** nenhum nome de empresa, cidade, rotina, família, e-mail, caminho de pasta
   pessoal, chave de API, token ou senha. PR com isso é fechado.
5. **Só fatos reais:** qualquer texto com estatística da partida passa por `estudio/fatos_riot.py`.
6. **Siga `docs/DIRETRIZES_CANAL.md`** (capa, título, edição, áudio). Para mudar uma diretriz, abra uma issue com o dado
   que justifica.

## Ideias e diagnósticos
Abra uma **issue**: o problema, o dado que você viu (ex.: CTR, retenção) e a proposta. Issues com dicas para o canal
são bem-vindas mesmo sem código.

## Antes do PR
```bash
pip install -r requirements.txt
python -m estudio.audio medir seu_video.mp4 60 20     # se mexeu em áudio: eco < 0,1
python -m estudio.fatos_riot exemplos/partida_exemplo.json "seu título"
```
