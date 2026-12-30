# GT Race Engineer

**Engenheiro de corrida para Gran Turismo 7.** Ele lê a telemetria do jogo pelo Wi-Fi, fala com você durante a corrida e guarda cada volta no computador para análise depois.

Funciona no PS4 e no PS5, em qualquer modo em que você esteja pilotando: Circuit Experience, Time Trial e corridas offline ou online.

```
PS4 / PS5 (GT7)  ──Wi-Fi──▶  laptop (este programa)  ──▶  calls por voz, ao vivo
                                      │
                                      └──▶  pasta "dados" (CSV)  ──▶  análise das voltas
```

> **Status:** primeira versão (v0.1). Testada com o simulador incluído, mas ainda **não testada com um console real nem com a voz do Windows**. Veja [Desenvolvimento](docs/DESENVOLVIMENTO.md).

---

## O que ele faz

**Durante a corrida (voz em português)**
- Tempo de cada volta e diferença para a sua melhor: *"Volta 3, 1 minuto e 32,1. 5 décimos mais lento que a melhor."*
- Combustível: *"Combustível para 4 voltas."*, e um alerta quando estiver acabando.
- Pneu superaquecendo: *"Pneu dianteiro esquerdo quente, 104 graus."*
- Aviso de última volta.

**Depois da corrida (arquivos que abrem no Excel)**
- `dados/historico.csv`: todas as voltas que você já fez.
- `dados/<data>_<sessão>/resumo.csv`: as voltas de uma sessão.
- `dados/<data>_<sessão>/volta_03.csv`: a volta inteira, cerca de 60 amostras por segundo, com velocidade, RPM, marcha, acelerador, freio, combustível, turbo, temperatura dos 4 pneus e posição na pista.

## Como usar (Windows)

**1. Baixar:** nesta página, clique em **Code → Download ZIP** e descompacte.

**2. Instalar (uma vez só)**
1. Instale o Python em [python.org/downloads](https://www.python.org/downloads/). Na primeira tela, **marque "Add python.exe to PATH"**.
2. Dê dois cliques em **`INSTALAR.bat`**.

**3. Testar sem o console:** dê dois cliques em **`TESTAR.bat`**. Um simulador finge ser o GT7, com voltas de 20 segundos, e o engenheiro deve começar a falar. Se o Windows perguntar sobre o Firewall, clique em **Permitir acesso**.

**4. Usar com o GT7**
1. O console e o laptop precisam estar **na mesma rede Wi-Fi**. A rede de convidados não serve.
2. No PS4, vá em *Configurações → Rede → Ver status da conexão* e anote o **Endereço IP**.
3. Abra o GT7, entre numa pista e dê dois cliques em **`INICIAR.bat`**.
4. Na primeira vez ele pede o IP (depois ele lembra) e um nome para a sessão, como "Interlagos Gr3".
5. Quando aparecer **"Recebendo telemetria do GT7!"**, é só pilotar.

Passo a passo completo e solução de problemas: [`LEIA-ME.txt`](LEIA-ME.txt).

### Opções de linha de comando

```
py gt7_engenheiro.py --ip 192.168.0.15 --sessao "Brands Hatch Gr3"
py gt7_engenheiro.py --sem-voz             # só texto na tela
py gt7_engenheiro.py --limite-pneu 95      # temperatura do aviso de pneu (°C)
```

## Limites do próprio jogo

- Os tempos que já estão salvos dentro do GT7 **não saem do jogo**. O registro começa a partir do momento em que o programa está rodando.
- O GT7 **não envia dados dos outros carros**, então não há gap para quem está na frente ou atrás. A posição na corrida vem.
- O jogo não diz qual é a pista. Por isso o programa pede um nome para a sessão.

## Estrutura do repositório

| Arquivo | Para que serve |
|---|---|
| `gt7_engenheiro.py` | Programa principal: recebe a telemetria, fala e grava |
| `simulador.py` | Finge ser o GT7, para testar sem o console |
| `INSTALAR.bat` / `TESTAR.bat` / `INICIAR.bat` | Atalhos de dois cliques para Windows |
| `LEIA-ME.txt` | Guia passo a passo para o usuário |
| `requirements.txt` | Dependências Python (`pycryptodome`) |
| [`docs/index.html`](docs/index.html) | Página de introdução do projeto |
| [`docs/OBJETIVOS.md`](docs/OBJETIVOS.md) | Por que o projeto existe e onde ele quer chegar |
| [`docs/DESENVOLVIMENTO.md`](docs/DESENVOLVIMENTO.md) | O que já foi feito, status e próximos passos |
| [`docs/TELEMETRIA.md`](docs/TELEMETRIA.md) | Detalhes técnicos do protocolo de telemetria do GT7 |
| [`docs/FONTES_DE_DADOS.md`](docs/FONTES_DE_DADOS.md) | Fontes públicas de dados sobre telemetria, carros e pistas |

## Créditos

O formato da telemetria do GT7 não é documentado oficialmente pela Polyphony Digital. Ele foi descoberto e documentado pela comunidade de sim racing. Este projeto não tem ligação com a Sony nem com a Polyphony Digital.
