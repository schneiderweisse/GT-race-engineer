# -*- coding: utf-8 -*-
"""
Simulador do GT7 para testar o engenheiro SEM o PS4.
Ele finge ser o console: manda telemetria falsa de um carro dando voltas.

Uso: abra o TESTAR.bat (ele abre o simulador e o engenheiro juntos).
"""
import math
import os
import random
import socket
import struct
import time

from Crypto.Cipher import Salsa20

CHAVE = b"Simulator Interface Packet GT7 ver 0.0"[:32]
DURACAO_VOLTA = float(os.environ.get("SIM_VOLTA_S", "20"))
TOTAL_VOLTAS = 5


def montar(t, volta, ultima_ms, melhor_ms, comb, pneus, pid):
    d = bytearray(0x128)
    ang = (t % DURACAO_VOLTA) / DURACAO_VOLTA * 2 * math.pi
    vel = 40 + 25 * math.sin(ang * 3)                      # m/s
    struct.pack_into("<i", d, 0x00, 0x47375330)
    struct.pack_into("<3f", d, 0x04, 300 * math.cos(ang), 0, 300 * math.sin(ang))
    struct.pack_into("<f", d, 0x3C, 4000 + vel * 80)
    struct.pack_into("<2f", d, 0x44, comb, 100.0)
    struct.pack_into("<f", d, 0x4C, vel)
    struct.pack_into("<f", d, 0x50, 1.0)
    struct.pack_into("<4f", d, 0x60, *pneus)
    struct.pack_into("<i", d, 0x70, pid)
    struct.pack_into("<2h", d, 0x74, volta, TOTAL_VOLTAS)
    struct.pack_into("<2i", d, 0x78, melhor_ms, ultima_ms)
    struct.pack_into("<2h", d, 0x84, 3, 12)
    struct.pack_into("<H", d, 0x8E, 1 | 8)
    marcha = max(1, min(6, int(vel / 12)))
    d[0x90] = marcha
    d[0x91] = 255 if math.sin(ang * 3) > -0.3 else 0
    d[0x92] = 200 if math.sin(ang * 3) < -0.6 else 0
    struct.pack_into("<i", d, 0x124, 1234)

    iv1 = random.getrandbits(32).to_bytes(4, "little")
    iv2 = (int.from_bytes(iv1, "little") ^ 0xDEADBEAF).to_bytes(4, "little")
    cifrado = bytearray(Salsa20.new(key=CHAVE, nonce=iv2 + iv1).encrypt(bytes(d)))
    cifrado[0x40:0x44] = iv1
    return bytes(cifrado)


def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("0.0.0.0", 33739))
    print("Simulador do GT7 ligado. Esperando o engenheiro conectar...")
    sock.settimeout(None)
    _, destino = sock.recvfrom(64)
    destino = (destino[0], 33740)
    sock.setblocking(False)
    print(f"Engenheiro conectado ({destino[0]}). Mandando voltas de {DURACAO_VOLTA:.0f}s...")

    inicio = time.monotonic()
    volta, ultima_ms, melhor_ms, pid = 1, -1, -1, 0
    comb = 100.0
    inicio_volta = inicio
    while volta <= TOTAL_VOLTAS:
        try:
            sock.recvfrom(64)
        except BlockingIOError:
            pass
        agora = time.monotonic()
        t = agora - inicio
        if t >= volta * DURACAO_VOLTA:
            # tempo "oficial" inventado: ~1:32 com variacao
            ultima_ms = int(92000 + random.uniform(-800, 800))
            melhor_ms = ultima_ms if melhor_ms < 0 else min(melhor_ms, ultima_ms)
            volta += 1
            print(f"  volta {volta - 1} concluída: {ultima_ms / 1000:.3f}s")
        comb = max(0.0, 100.0 - t / DURACAO_VOLTA * 18)       # ~18% por volta
        aquec = min(1.0, t / (DURACAO_VOLTA * 3))
        pneus = [70 + 35 * aquec, 68 + 25 * aquec, 65 + 20 * aquec, 65 + 20 * aquec]
        pid += 1
        sock.sendto(montar(t, volta, ultima_ms, melhor_ms, comb, pneus, pid), destino)
        time.sleep(1 / 60)
    for _ in range(30):   # manda mais um pouco para o engenheiro fechar a ultima volta
        sock.sendto(montar(t, volta, ultima_ms, melhor_ms, comb, pneus, pid), destino)
        time.sleep(1 / 60)
    print("Corrida simulada terminou. Pode fechar esta janela.")


if __name__ == "__main__":
    main()
