# Telemetria do GT7: como funciona

O GT7 tem uma interface de telemetria por rede (*Simulator Interface*). Ela não é documentada oficialmente; os detalhes abaixo vêm da comunidade de sim racing e são os usados em `gt7_engenheiro.py`.

## Conexão

1. O laptop envia um pacote UDP com o texto `A` (*heartbeat*) para o **IP do console, porta 33739**.
2. O console passa a enviar pacotes de telemetria para o laptop, **porta 33740**, cerca de 60 por segundo.
3. O heartbeat precisa ser repetido de tempos em tempos; o programa envia um por segundo. Sem ele, o console para de mandar dados.

## Decifragem

Cada pacote vem cifrado com **Salsa20**:

- **Chave:** os 32 primeiros bytes do texto `Simulator Interface Packet GT7 ver 0.0`.
- **Nonce (8 bytes):** lê-se `iv1` = 4 bytes na posição `0x40` do pacote cifrado; `iv2 = iv1 XOR 0xDEADBEAF`; nonce = `iv2 (little-endian) + iv1`.
- Depois de decifrar, os 4 primeiros bytes devem ser o número mágico `0x47375330` ("G7S0"). Se não forem, o pacote é descartado.

O valor `0xDEADBEAF` corresponde ao heartbeat `A` (pacote de 296 bytes). Versões mais novas do jogo aceitam outros heartbeats (`B`, `~`) que devolvem pacotes maiores, com campos extras.

## Campos usados (pacote "A", 296 bytes, little-endian)

| Offset | Tipo | Campo |
|---|---|---|
| `0x00` | int32 | Número mágico `0x47375330` |
| `0x04` | 3× float | Posição x, y, z (m) |
| `0x10` | 3× float | Velocidade x, y, z |
| `0x3C` | float | RPM |
| `0x40` | 4 bytes | IV da cifra (não é dado) |
| `0x44` | float | Combustível atual |
| `0x48` | float | Capacidade do tanque |
| `0x4C` | float | Velocidade (m/s) |
| `0x50` | float | Turbo (valor − 1 = pressão em bar) |
| `0x58` | float | Temperatura da água |
| `0x5C` | float | Temperatura do óleo |
| `0x60` | 4× float | Temperatura dos pneus (DE, DD, TE, TD) em °C |
| `0x70` | int32 | ID do pacote |
| `0x74` | int16 | Volta atual |
| `0x76` | int16 | Total de voltas da corrida |
| `0x78` | int32 | Melhor volta (ms, −1 se não houver) |
| `0x7C` | int32 | Última volta (ms, −1 se não houver) |
| `0x84` | int16 | Posição na corrida |
| `0x86` | int16 | Número de carros |
| `0x8E` | uint16 | Flags (bit 0: na pista · bit 1: pausado · bit 2: carregando · ...) |
| `0x90` | byte | Marcha atual (4 bits baixos) e marcha sugerida (4 bits altos) |
| `0x91` | byte | Acelerador (0–255) |
| `0x92` | byte | Freio (0–255) |
| `0x124` | int32 | Código do carro |

Há outros campos no pacote (rotação das rodas, suspensão, relação de marchas, embreagem...) que ainda não são usados.

## Como uma volta é detectada

- Quando o campo **volta atual** aumenta, a volta anterior terminou.
- O tempo oficial da volta (`0x7C`) às vezes só é atualizado alguns pacotes depois. Por isso o programa espera até 3 segundos por esse valor antes de gravar e anunciar a volta.
- Se a volta atual diminuir (reinício, nova corrida), começa uma nova sessão.
- Amostras com o jogo pausado, carregando ou com o carro fora da pista não são gravadas.
