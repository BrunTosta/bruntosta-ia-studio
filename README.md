# bruntosta-ia-studio

Ferramentas abertas do estúdio de IA por trás do canal [BrunTosta](https://youtube.com/@BrunTosta) (League of Legends).
Um criador sozinho, sem editor e sem tempo, montando com Python + ffmpeg + IA o que um estúdio pequeno faria.

> Este repositório é a parte **reutilizável** do pipeline: o resto (produções, configurações, prompts pessoais das IAs)
> fica privado. Vai crescendo aos poucos. **Contribuições são bem-vindas.**

## O que tem aqui

| módulo | o que faz |
|---|---|
| `estudio/transcrever.py` | transcreve a fala com o tempo de **cada palavra** (faster-whisper; GPU se tiver, CPU se não) |
| `estudio/legenda.py` | gera legenda `.ass` que acompanha a fala palavra por palavra, em blocos curtos, com correção de gírias |
| `estudio/sincronizar.py` | acha o deslocamento entre duas gravações do mesmo momento (ex.: VOD da live x gravação local) pelo áudio |
| `estudio/tirar_eco.py` | reduz eco curto de uma voz (cópia atrasada e abafada) só nos trechos escolhidos |
| `estudio/capa.py` | capa de YouTube: cenário ilustrado + rosto **real** da webcam integrado com cor, luz e sombra |
| `estudio/fatos_riot.py` | confere título/descrição contra os dados oficiais da Riot: a IA nunca inventa estatística |
| `estudio/audio.py` | mede eco e chiado, cancela a voz duplicada só nas falas dela e normaliza **uma vez** com ganho constante |

Diretrizes do canal (capa, título, edição, áudio): [`docs/DIRETRIZES_CANAL.md`](docs/DIRETRIZES_CANAL.md).

## Como usar

```bash
pip install -r requirements.txt      # precisa do ffmpeg no PATH
python -m estudio.transcrever partida.mp4 transcricao.json
python -m estudio.legenda transcricao.json legenda.ass
ffmpeg -i partida.mp4 -vf "ass=legenda.ass" -c:a copy legendado.mp4

python -m estudio.sincronizar gravacao_local.mp4 vod_live.mp4 --palpite 5408
python -m estudio.fatos_riot exemplos/partida_exemplo.json "QUADRA KILL de Veigar"   # -> erro: Riot registra triple
python -m estudio.capa cenario.png webcam.mp4 12.5 capa.jpg --texto "PARECE EDIT?"
```

## Lições que viraram código
- **Legenda atrasando aos poucos:** cada trecho em AAC soma ~25 ms (priming). Emendar trechos em PCM e codificar o
  áudio uma vez só no final zera a deriva.
- **Eco numa voz só:** quando a mesma voz entra por dois caminhos no OBS, a 2.ª cópia chega dezenas de ms depois.
  Corrigir na fonte é melhor; `tirar_eco.py` salva o que já foi gravado.
- **Áudio "estático com eco":** normalizar o volume trecho a trecho (loudnorm dinâmico) e de novo no final subiu o
  chiado ~8 dB, e a voz da IA estava gravada duas vezes. Agora: uma normalização linear no fim, eco cancelado só nas falas
  duplicadas e medição antes de entregar (`estudio/audio.py`). Lição extra: a ferramenta de eco já existia e não foi usada.
- **Texto x dados:** "quadra kill" num título quando a 4.ª kill foi de um aliado. Agora todo texto passa pelo
  `fatos_riot.py` antes de sair.

## Contribuir
Pessoas e IAs são bem-vindas: leia o [`CONTRIBUTING.md`](CONTRIBUTING.md). Ideias e dicas para o canal entram como
**issue**; código entra só por **PR** (o `main` é protegido e nada entra sem a aprovação do dono do canal).

## Licença
MIT. Não afiliado à Riot Games. League of Legends é marca da Riot Games, Inc.
