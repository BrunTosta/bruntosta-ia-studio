# Diretrizes do canal (versão pública)

Regras que o pipeline segue para capa, título, edição e áudio. Valem até os números dizerem o contrário.
A versão completa, com dados privados, fica no repositório privado; aqui está só o que é reutilizável.

## 1. Nicho e personagem
- League of Legends, Veigar ADC/mid, SoloQ EUW, público brasileiro.
- O diferencial não é gameplay de alto nível: é um jogador comum melhorando um pouco todo dia (kaizen), com a **Rita**,
  uma IA de coach por voz, provocando, ensinando e errando junto.
- Conflito central: **Rita x jogador** (ela manda recuar e ele ignora; ou ela acerta e ele não escuta). Tom: call entre
  amigos com LoL de fundo.

## 2. CTR: capa e título (auditoria dez/2026)
Dados do YouTube Studio (15/11–12/12/2026): CTR do canal 1,4% em 53 mil impressões.
| título (resumo) | impressões | CTR |
|---|---|---|
| "Uma IA foi meu coach e eu fiz 19 kills de Veigar ADC" | 1.593 | 4,4% |
| "Como aprendi inglês jogando de Veigar ADC com 2 IAs de coach" | 6.318 | 2,8% |
| "Como GANHAR no LoL morrendo 15 vezes…" | 3.949 | 0,6% |
| "Perdi com QUASE 60K DE DANO… então fui pro TOP" | 6.304 | 0,4% |

Hipótese de trabalho (não é causalidade): IA como personagem + conflito concreto clica; resultado puro não clica.

**Regra central:** a capa mostra o conflito; o título completa a história. Nunca repetir na capa o que o título diz.
- **Capa:** 1 rosto grande + 1 elemento do jogo + até 3 palavras de conflito; um foco só; legível no celular em 1 s.
  Proibido texto genérico ("DANO ABSURDO", "CARREGANDO").
- **Título:** [IA/personagem] + [ação/conflito] + [risco/consequência]. Escrever "minha IA"/"IA de coach" (quem não
  conhece o canal não sabe quem é "Rita"). Sem título de resultado puro.
- **Fatos:** número e multikill só se a Riot registrou (`estudio/fatos_riot.py`).
- **Experimento:** uma variável por vez; depois 2 capas com o mesmo título; medir CTR e retenção 0–30 s em 7 e 28 dias.

## 3. Edição do vídeo longo
1. Os primeiros 30 s entregam exatamente a cena que capa e título prometem.
2. Contexto depois, só o mínimo (seleção de campeão curta, só se pagar mais tarde).
3. Quebra de padrão a cada 30–45 s: zoom, corte seco, reação da IA, texto na tela.
4. Trecho sem tensão, humor ou aprendizado acontecendo é candidato a corte. Nunca cortar fala no meio.
5. Erro da IA aparece e vira cena ("Tá delirando, Rita?").
6. Pergunta binária ligada à decisão da cena no pico de tensão ("comenta: ia na torre ou recuava?").
7. Fim de partida com os números reais da Riot.

## 4. Shorts
Uma ideia só: 0–2 s gancho · 2–20 s cena · 20–35 s payoff · pergunta curta. 9:16 nativo, 2–3 cenas fortes por longo.

## 5. Áudio (obrigatório)
Ver `estudio/audio.py`.
- Uma normalização só, no fim: ganho fixo + limitador nos picos (o loudnorm com `linear=true` cai sozinho no modo dinâmico). Nada de loudnorm por trecho.
- Voz duplicada (mesma voz por dois caminhos no OBS): cancelar só nos trechos dela e medir antes/depois.
- Medir o MASTER antes de entregar: eco < 0,1 e piso de ruído no máximo 3 dB acima da gravação.
- Correção na origem: uma captura só por voz e gravar faixas separadas (mistura, microfone, IA, jogo).
