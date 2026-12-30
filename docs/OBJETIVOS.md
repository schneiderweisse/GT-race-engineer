# Objetivos

## Por que este projeto existe

Num carro de corrida de verdade, o piloto não está sozinho: um engenheiro no rádio acompanha a telemetria, avisa quando economizar combustível, quando os pneus estão no limite e se a volta foi boa. Depois da corrida, os dois sentam juntos com os dados e descobrem onde está o tempo perdido.

O Gran Turismo 7 já envia essa telemetria pela rede, mas o jogo não faz nada com ela por você. O **GT Race Engineer** quer trazer esse trabalho de engenheiro para quem joga GT7 em casa, num PS4 com um laptop comum e sem equipamento especial.

## Objetivo principal

> Ser o engenheiro de corrida de quem joga GT7: falar com o piloto durante a corrida e ajudá-lo a ficar mais rápido analisando os dados depois.

## Objetivos específicos

### 1. Capturar e guardar os dados
- Receber a telemetria do GT7 pelo Wi-Fi, sem cabo nem hardware extra.
- Gravar **cada volta** com todos os dados (velocidade, freio, acelerador, marcha, pneus, combustível, posição na pista).
- Manter um **histórico permanente** das voltas, já que o próprio jogo não exporta os tempos.
- Usar arquivos simples (CSV), que abrem no Excel e são fáceis de compartilhar.

### 2. Calls ao vivo, como no rádio
- Tempo da volta e diferença para a melhor.
- Estratégia de combustível: quantas voltas ainda dá para fazer.
- Alerta de pneus superaquecendo.
- Avisos de corrida, como a última volta.
- Tudo **em português** e sem distrair: poucas frases curtas, nos momentos certos.

### 3. Análise depois da corrida
- Comparar voltas entre si e com a melhor volta.
- Mostrar **onde** o tempo é perdido: freada cedo demais, saída de curva lenta, marcha errada.
- Planejar corridas longas: consumo de combustível e desgaste de pneus por stint.
- Acompanhar a evolução do piloto ao longo do tempo, por pista e por carro.

### 4. Fácil para quem não é programador
- Instalação com dois cliques no Windows.
- Um modo de teste que funciona sem o console.
- Mensagens e documentação em português.

## Fora do escopo (por enquanto)

- **Recuperar tempos antigos salvos dentro do jogo:** o GT7 não oferece nenhuma forma de exportar isso.
- **Gap para outros carros:** a telemetria do GT7 só traz dados do seu carro.
- **Interferir no jogo:** o projeto apenas lê dados que o GT7 já envia. Não altera nada no console nem no jogo.

## Como saber se deu certo

- O piloto liga o programa, pilota, e recebe calls úteis sem precisar mexer em nada.
- Depois de algumas sessões, existe um histórico confiável das voltas.
- A análise dos dados leva a voltas mais rápidas e consistentes.
