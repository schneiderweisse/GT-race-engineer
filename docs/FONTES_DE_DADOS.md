# Fontes de dados

Fontes públicas sobre a telemetria do GT7, os carros e as pistas, levantadas em dezembro de 2026.

- ✅ = conferido por dentro (arquivos abertos e conteúdo checado)
- ⭐ = mais útil para o projeto
- As demais foram encontradas por pesquisa e ainda precisam ser conferidas.

Antes de copiar dados ou código de qualquer fonte, confira a licença. Licenças MIT e MIT-0 permitem uso livre. GPL e LGPL têm regras próprias para código e dados derivados.

---

## 1. Telemetria do GT7

| Fonte | O que tem | Formato / licença |
|---|---|---|
| ✅ ⭐ [MacManley/gt7-udp](https://github.com/MacManley/gt7-udp) | A melhor documentação do protocolo: os 4 tipos de pacote (A, B, ~, C) campo a campo, a cifra e o heartbeat. | Biblioteca C++, MIT |
| ✅ [RaceCrewAI/gt-telem](https://github.com/RaceCrewAI/gt-telem) | Biblioteca Python pronta (`pip install gt-telem`). Acha o IP do console sozinha e entrega a telemetria como objeto. | Python |
| [Nenkai/PDTools: SimulatorInterface](https://github.com/Nenkai/PDTools/tree/master/PDTools.SimulatorInterface) | A implementação de referência, de quem descobriu o protocolo. | C#, MIT |
| [Planilha da comunidade](https://docs.google.com/spreadsheets/d/1Ll9nTdGbhBcseDykq1IUXFBlOsX89L8oPqfhPhSU3BY) | Os campos do pacote numa planilha, com os ainda desconhecidos marcados. | Google Sheets |
| ✅ [snipem/gt7dashboard](https://github.com/snipem/gt7dashboard) | O painel mais popular. Grava voltas de demonstração e replays. | Python, GPL-3: dá para estudar, mas copiar código obriga nosso projeto a ser GPL |
| ✅ ⭐ [jbhoorasingh/gt7-datalogger](https://github.com/jbhoorasingh/gt7-datalogger) | O projeto mais completo hoje: análise por curva, identificação de pista, levantamento de bordas e app pronto para Windows. | Python, MIT |
| [GTPlanet: visão geral dos softwares de telemetria](https://www.gtplanet.net/forum/threads/overview-of-gt7-telemetry-software.418011/) | Fórum com as ferramentas da comunidade. | Fórum |

### Tipos de pacote

O tipo de pacote é escolhido pelo caractere enviado no heartbeat. Hoje o programa usa o **A**.

| Pacote | Tamanho | O que acrescenta | Limitação |
|---|---|---|---|
| **A** | 296 bytes | Base: posição, velocidade, RPM, pneus, combustível, voltas, marcha, acelerador e freio | — |
| **B** | 316 bytes | Ângulo e velocidade do volante; acelerações lateral, vertical e longitudinal | Não funciona no Sport Mode |
| **~** | 344 bytes | Acelerador e freio filtrados, torque por roda, recuperação de energia | Não funciona em replays |
| **C** | 368 bytes | **Superfície sob os pneus (asfalto, zebra, grama/terra)**, tempo da volta em andamento, ângulo das rodas, entre-eixos e categoria do carro (Gr.3, Gr.4…) | Desde a atualização ~1.68. Falta testar em replays e no Sport Mode |

O pacote C é o candidato natural para a próxima versão: a superfície permite detectar volta inválida e saída de pista.

---

## 2. Carros

| Fonte | O que tem | Formato / licença |
|---|---|---|
| ✅ ⭐ [ddm999/gt7info `_data/db`](https://github.com/ddm999/gt7info/tree/web-new/_data/db) | `cars.csv`: 597 carros, **ID (o mesmo código da telemetria) → nome e fabricante**. Também `maker.csv`, `stockperf.csv` (PP de cada carro por tipo de pneu), `cargrp.csv` e `engineswaps.csv`. Atualizado com frequência. | CSV, MIT-0 (uso livre, sem exigir crédito) |
| ✅ ⭐ [gt7-datalogger `cars.json`](https://github.com/jbhoorasingh/gt7-datalogger/blob/main/backend/app/data/cars.json) | 584 carros com ficha técnica: potência, torque, peso, tração, aspiração, cilindrada, dimensões, PP e categoria. É a base para o modelo de carro. | JSON, MIT (montado a partir do site oficial) |
| [Car List oficial (gran-turismo.com)](https://www.gran-turismo.com/gb/gt7/carlist/) | O banco de dados oficial, com fotos e especificações. | Site |
| [DG-EDGE](https://www.dg-edge.com/articles/news/dg-edge-new-gran-turismo-7-database/589) | Carros, pistas, engine swaps e BoP (o balanceamento das corridas Gr.3/Gr.4). | Site |
| [KudosPrime](https://www.gtplanet.net/forum/threads/gt7-on-k-dr-score-visual-cars-list-tire-tracker-circuit-xp-tracker.404882/) | Lista de carros e um rastreador de Circuit Experience. | Site |

---

## 3. Pistas

| Fonte | O que tem | Formato / licença |
|---|---|---|
| ✅ ⭐ [gt7-datalogger `track-signatures.json`](https://github.com/jbhoorasingh/gt7-datalogger/blob/main/backend/app/data/track-signatures.json) | O traçado de **87 configurações de pista nas coordenadas do próprio GT7**, com um ponto a cada 20 m. Serve para identificar a pista automaticamente e desenhar o mapa. | JSON, MIT |
| ✅ ⭐ [ddm999/gt7info `course.csv`](https://github.com/ddm999/gt7info/blob/web-new/_data/db/course.csv) | 122 layouts: comprimento, maior reta, desnível, número de curvas, tempo perdido no pit lane, se é invertido, se é oval e se tem chuva. | CSV, MIT-0 |
| ✅ [gt7-datalogger `tracks.json`](https://github.com/jbhoorasingh/gt7-datalogger/blob/main/backend/app/data/tracks.json) | 43 pistas, 91 layouts e 132 configurações (com as invertidas), com os IDs oficiais. | JSON, MIT |
| ✅ ⭐ [TUMFTM/racetrack-database](https://github.com/TUMFTM/racetrack-database) | Linha central, largura da pista e linha ideal calculada de pistas reais. As que também estão no GT7: Interlagos, Spa, Suzuka, Monza, Nürburgring GP, Barcelona, Brands Hatch e Red Bull Ring. | CSV (`x, y, largura dir., largura esq.`), LGPL-3. É de 2021, e as coordenadas são do mundo real: precisam ser alinhadas com as do GT7. |
| [Track List oficial](https://www.gran-turismo.com/gb/gt7/tracklist/) | Lista oficial com comprimento e curvas de cada layout. | Site |
| [Wiki Gran Turismo (Fandom)](https://gran-turismo.fandom.com/wiki/Gran_Turismo_7/Track_List) | Lista de pistas com detalhes. | Wiki, CC BY-SA |
| [Coach Dave: lista de pistas](https://coachdaveacademy.com/tutorials/all-tracks-in-gran-turismo-7/) | 42 locais e 122 layouts, o que bate com o `course.csv`. | Artigo |

---

## 4. Telemetria e tempos de outros pilotos

| Fonte | O que tem | Observação |
|---|---|---|
| ✅ ⭐ **Replays dentro do próprio GT7** | Replays de ranking do Time Trial, demonstrações do Circuit Experience, replays de corridas. O jogo envia a telemetria durante o replay. | Caminho principal e gratuito. Confirmado pelo gt7dashboard e pelo [gt7-geisterhand](https://github.com/qshiqshi/gt7-geisterhand). Só o pacote ~ não funciona em replay. A telemetria não diferencia replay de volta pilotada, então o programa precisa de um modo "gravar replay". |
| [GTPlanet: telemetria de carros da IA](https://gtplanet.net/forum/threads/how-to-record-telemetry-data-of-ai-driven-cars.418714) | Discussão sobre gravar a telemetria de carros pilotados pela IA. | Fórum |
| [Coach Dave Delta](https://coachdaveacademy.com/announcements/new-laps-from-the-pros-in-gt7/) | Voltas de referência de pilotos profissionais, com telemetria, para as corridas diárias. | Pago |
| [DG-EDGE: estatísticas de eventos](https://www.dg-edge.com/events/stats) | Volta mais rápida de cada evento recente. | Só tempo, sem telemetria |
| [GTPlanet: rankings de Time Trial](https://www.gtplanet.net/forum/threads/time-trial-results-and-community-leader-boards.424113/) | Rankings da comunidade nos desafios de tempo. | Só tempo |

---

## O que evitar

O [PDTools](https://github.com/Nenkai/PDTools) também traz ferramentas que leem os arquivos internos do jogo (malha das pistas, linhas da IA). Seria a fonte mais precisa, mas extrair dados dos arquivos do jogo fere os termos de uso. O projeto usa apenas o que o jogo envia pela rede e dados públicos.

## Prioridades para o projeto

1. **`cars.csv` + `cars.json`:** nome e ficha técnica do carro a partir do código que vem na telemetria.
2. **`track-signatures.json` + `course.csv`:** identificação automática da pista, mapa e dados de cada layout.
3. **Replays:** telemetria dos pilotos mais rápidos, no mesmo carro e na mesma pista.
4. **Pacote C:** detecção de zebra e grama, ângulo do volante e categoria do carro.
