# Desenvolvimento

Registro do que já foi feito, do status atual e dos próximos passos.

## Status atual: v0.1 (primeira versão)

| Parte | Status |
|---|---|
| Receber e decifrar a telemetria do GT7 | ✅ Feito e testado com o simulador |
| Gravar cada volta em CSV, com resumo por sessão e histórico geral | ✅ Feito e testado com o simulador |
| Calls de volta, combustível, pneu e última volta | ✅ Feito e testado com o simulador (em texto) |
| Voz em português no Windows | ⚠️ Feito, mas **ainda não testado** num Windows real |
| Funcionamento com um PS4 real pelo Wi-Fi | ⚠️ **Ainda não testado** |
| Atalhos de instalação e uso (`.bat`) | ✅ Feito |
| Simulador para testar sem console | ✅ Feito |

### Primeiro teste com o console (a fazer)

- [ ] `TESTAR.bat` funciona no laptop e a voz sai em português
- [ ] `INICIAR.bat` conecta no PS4 pelo Wi-Fi ("Recebendo telemetria do GT7!")
- [ ] Time Trial: os tempos falados batem com os tempos do jogo
- [ ] Circuit Experience: as voltas e seções são gravadas
- [ ] Corrida offline: o combustível e a última volta são avisados corretamente
- [ ] Corrida online: tudo continua funcionando
- [ ] O aviso de pneu de 100 °C faz sentido, ou precisa de ajuste

## Histórico

### v0.1 (dezembro de 2026)
- Primeira versão do programa `gt7_engenheiro.py`:
  - conexão com o console (heartbeat na porta 33739 e recebimento na porta 33740);
  - decifragem dos pacotes (Salsa20) e leitura dos campos principais;
  - detecção de voltas, com espera pelo tempo oficial da volta enviado pelo jogo;
  - gravação em `dados/` (por volta, por sessão e histórico geral);
  - calls por voz usando a síntese de fala do próprio Windows, sem instalar nada a mais;
  - painel de texto ao vivo na tela (posição, volta, velocidade, marcha, RPM, combustível, pneus).
- `simulador.py` para testar o programa sem o console.
- Atalhos `INSTALAR.bat`, `TESTAR.bat` e `INICIAR.bat`, e o guia `LEIA-ME.txt`.

## Próximos passos (ideias)

### Curto prazo
- Ajustar as calls depois dos primeiros testes reais: o que falar, quando falar e como falar.
- Detectar a pista automaticamente pelo traçado (coordenadas x/z), sem precisar digitar o nome.
- Mostrar o nome do carro em vez do código numérico.
- Marcar voltas inválidas (saída de pista, volta de saída e volta de entrada nos boxes).

### Médio prazo
- **Delta ao vivo:** comparar a volta atual com a melhor, ponto a ponto, e avisar no meio da volta ("dois décimos abaixo no setor 2").
- **Setores:** dividir a pista em setores e mostrar a melhor volta teórica.
- **Relatório de análise** gerado automaticamente depois de cada sessão, com gráficos de velocidade, freio e acelerador comparando voltas.
- Plano de combustível para corridas longas: quantas voltas por stint e quando parar.

### Longo prazo
- Painel visual (dashboard) no navegador, para ver ao vivo num segundo monitor ou no celular.
- Calls configuráveis (o que avisar, volume, frequência).
- Pacotes de telemetria mais novos do GT7, que trazem campos extras como a posição do volante.

## Notas técnicas

- **Por que no laptop, e não na nuvem:** as calls precisam sair na hora, então o programa roda no laptop, junto do console. A análise mais pesada pode ser feita depois, com os arquivos CSV.
- **Wi-Fi:** os dados chegam por UDP, que pode perder pacotes no Wi-Fi. Por isso o programa limita os saltos de tempo ao calcular a distância e usa o tempo oficial do jogo para cada volta.
- **Detalhes do protocolo:** [TELEMETRIA.md](TELEMETRIA.md).
- **Fontes de dados externas** (carros, pistas, replays, pacotes novos): [FONTES_DE_DADOS.md](FONTES_DE_DADOS.md).
