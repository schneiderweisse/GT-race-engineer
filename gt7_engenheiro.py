# -*- coding: utf-8 -*-
"""
Engenheiro de corrida para Gran Turismo 7 (PS4/PS5).

Recebe a telemetria do GT7 pela rede, salva cada volta em CSV
e da "calls" por voz em portugues durante a corrida.

Uso:  py gt7_engenheiro.py               (pergunta o IP do PS4 na primeira vez)
      py gt7_engenheiro.py --ip 192.168.0.15 --sessao "Brands Hatch GR3"
      py gt7_engenheiro.py --sem-voz
"""
import argparse
import base64
import csv
import datetime
import json
import os
import queue
import re
import socket
import struct
import subprocess
import sys
import threading
import time

try:
    from Crypto.Cipher import Salsa20
except ImportError:
    print("Falta instalar a biblioteca de criptografia. Rode no terminal:")
    print("    py -m pip install pycryptodome")
    input("Aperte Enter para sair...")
    sys.exit(1)

PASTA = os.path.dirname(os.path.abspath(__file__))
ARQ_CONFIG = os.path.join(PASTA, "config.json")
PASTA_DADOS = os.path.join(PASTA, "dados")

PORTA_PS = 33739        # porta do console que recebe o "oi" (heartbeat)
PORTA_LOCAL = 33740     # porta do laptop que recebe a telemetria
CHAVE = b"Simulator Interface Packet GT7 ver 0.0"[:32]
MAGICO = 0x47375330     # "G7S0"
TAMANHO = 0x128         # 296 bytes

PNEUS = ["dianteiro esquerdo", "dianteiro direito", "traseiro esquerdo", "traseiro direito"]


# ---------------------------------------------------------------- pacote

def decifrar(dados):
    if len(dados) < TAMANHO:
        return None
    iv1 = dados[0x40:0x44]
    iv2 = (int.from_bytes(iv1, "little") ^ 0xDEADBEAF).to_bytes(4, "little")
    d = Salsa20.new(key=CHAVE, nonce=iv2 + iv1).decrypt(dados)
    if struct.unpack_from("<i", d, 0)[0] != MAGICO:
        return None
    return d


def ler_pacote(d):
    f = lambda o: struct.unpack_from("<f", d, o)[0]
    i32 = lambda o: struct.unpack_from("<i", d, o)[0]
    i16 = lambda o: struct.unpack_from("<h", d, o)[0]
    flags = struct.unpack_from("<H", d, 0x8E)[0]
    marcha = d[0x90]
    return {
        "x": f(0x04), "y": f(0x08), "z": f(0x0C),
        "rpm": f(0x3C),
        "combustivel": f(0x44), "tanque": f(0x48),
        "vel_kmh": f(0x4C) * 3.6,
        "turbo": f(0x50) - 1.0,
        "temp_oleo": f(0x5C), "temp_agua": f(0x58),
        "pneus": [f(0x60), f(0x64), f(0x68), f(0x6C)],
        "id": i32(0x70),
        "volta": i16(0x74), "total_voltas": i16(0x76),
        "melhor_ms": i32(0x78), "ultima_ms": i32(0x7C),
        "posicao": i16(0x84), "carros": i16(0x86),
        "na_pista": bool(flags & 1), "pausado": bool(flags & 2), "carregando": bool(flags & 4),
        "marcha": marcha & 0x0F, "marcha_sugerida": marcha >> 4,
        "acelerador": d[0x91] / 2.55, "freio": d[0x92] / 2.55,
        "carro": i32(0x124),
    }


# ---------------------------------------------------------------- voz

class Voz:
    """Fala em uma fila separada para nao travar a leitura da telemetria."""

    def __init__(self, ativa=True):
        self.ativa = ativa and os.name == "nt"
        self.fila = queue.Queue()
        threading.Thread(target=self._loop, daemon=True).start()

    def falar(self, texto):
        print(f"\n  [ENGENHEIRO] {texto}")
        if self.ativa:
            self.fila.put(texto)

    def _loop(self):
        while True:
            texto = self.fila.get()
            t = texto.replace("'", "''")
            ps = (
                "Add-Type -AssemblyName System.Speech;"
                "$s=New-Object System.Speech.Synthesis.SpeechSynthesizer;"
                "$v=$s.GetInstalledVoices()|?{$_.VoiceInfo.Culture.Name -like 'pt*'}|select -First 1;"
                "if($v){$s.SelectVoice($v.VoiceInfo.Name)};$s.Rate=1;"
                f"$s.Speak('{t}')"
            )
            cmd = base64.b64encode(ps.encode("utf-16-le")).decode()
            try:
                subprocess.run(["powershell", "-NoProfile", "-EncodedCommand", cmd],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                               creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            except Exception:
                pass


def tempo_falado(ms):
    s = ms / 1000
    m = int(s // 60)
    resto = f"{s - m * 60:.1f}".replace(".", ",")
    if m == 0:
        return f"{resto} segundos"
    return f"{m} minuto{'s' if m > 1 else ''} e {resto}"


def tempo_texto(ms):
    if ms is None or ms <= 0:
        return "--:--.---"
    s = ms / 1000
    return f"{int(s // 60)}:{s % 60:06.3f}"


def delta_falado(seg):
    a = abs(seg)
    if a < 0.1:
        n = round(a * 100)
        return f"{n} centésimo{'s' if n != 1 else ''}"
    if a < 1:
        n = round(a * 10)
        return f"{n} décimo{'s' if n != 1 else ''}"
    return f"{a:.1f}".replace(".", ",") + " segundos"


# ---------------------------------------------------------------- engenheiro

CAMPOS_AMOSTRA = ["tempo_s", "distancia_m", "vel_kmh", "rpm", "marcha", "acelerador_pct",
                  "freio_pct", "combustivel", "turbo", "pneu_de", "pneu_dd", "pneu_te", "pneu_td",
                  "x", "y", "z"]
CAMPOS_RESUMO = ["data_hora", "sessao", "carro", "volta", "tempo", "tempo_ms", "melhor_da_sessao",
                 "combustivel_usado", "vel_max_kmh", "pneu_max_c", "arquivo"]


class Engenheiro:
    def __init__(self, sessao, voz, limite_pneu):
        self.voz = voz
        self.sessao = sessao or "sessao"
        self.limite_pneu = limite_pneu
        self.nova_sessao()

    def nova_sessao(self):
        agora = datetime.datetime.now().strftime("%Y-%m-%d_%Hh%M")
        nome = re.sub(r"[^\w\- ]", "", self.sessao).strip().replace(" ", "_") or "sessao"
        self.pasta = os.path.join(PASTA_DADOS, f"{agora}_{nome}")
        self.volta = None
        self.amostras = []
        self.inicio = None
        self.dist = 0.0
        self.t_ant = None
        self.comb_inicio = None
        self.consumos = []
        self.melhor_ms = None
        self.pendente = None
        self.ultima_ms_ant = None
        self.aviso_pneu = 0
        self.aviso_ultima = False

    # chamado a cada pacote
    def processar(self, p):
        agora = time.monotonic()

        if self.pendente and (p["ultima_ms"] != self.pendente["ultima_ms_antes"]
                              or agora - self.pendente["quando"] > 3):
            self.fechar_volta(p)

        if self.volta is None or p["volta"] < self.volta:
            if self.volta is not None:
                self.voz.falar("Nova sessão detectada.")
                self.nova_sessao()
            self.volta = p["volta"]
            self.iniciar_volta(p, agora)
        elif p["volta"] > self.volta:
            if self.volta > 0 and self.amostras:
                self.pendente = {
                    "volta": self.volta, "amostras": self.amostras,
                    "comb_usado": (self.comb_inicio - p["combustivel"]) if self.comb_inicio is not None else 0,
                    "ultima_ms_antes": self.ultima_ms_ant, "quando": agora,
                    "duracao_ms": (agora - self.inicio) * 1000, "carro": p["carro"],
                }
            self.volta = p["volta"]
            self.iniciar_volta(p, agora)

        self.ultima_ms_ant = p["ultima_ms"]

        if p["pausado"] or p["carregando"] or not p["na_pista"]:
            self.t_ant = agora
            return

        dt = min(agora - self.t_ant, 0.1) if self.t_ant else 0
        self.t_ant = agora
        self.dist += p["vel_kmh"] / 3.6 * dt
        self.amostras.append([
            round(agora - self.inicio, 3), round(self.dist, 1), round(p["vel_kmh"], 1), round(p["rpm"]),
            p["marcha"], round(p["acelerador"]), round(p["freio"]), round(p["combustivel"], 2),
            round(p["turbo"], 2), *[round(t, 1) for t in p["pneus"]],
            round(p["x"], 2), round(p["y"], 2), round(p["z"], 2),
        ])

        quente = max(range(4), key=lambda k: p["pneus"][k])
        if p["pneus"][quente] > self.limite_pneu and agora - self.aviso_pneu > 45:
            self.aviso_pneu = agora
            self.voz.falar(f"Pneu {PNEUS[quente]} quente, {round(p['pneus'][quente])} graus.")

    def iniciar_volta(self, p, agora):
        self.amostras = []
        self.inicio = agora
        self.dist = 0.0
        self.comb_inicio = p["combustivel"]

    def fechar_volta(self, p):
        v = self.pendente
        self.pendente = None
        tempo_ms = p["ultima_ms"] if p["ultima_ms"] > 0 and p["ultima_ms"] != v["ultima_ms_antes"] else None

        os.makedirs(self.pasta, exist_ok=True)
        arq = os.path.join(self.pasta, f"volta_{v['volta']:02d}.csv")
        with open(arq, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(CAMPOS_AMOSTRA)
            w.writerows(v["amostras"])

        recorde = False
        frase = []
        if tempo_ms:
            frase.append(f"Volta {v['volta']}, {tempo_falado(tempo_ms)}.")
            if self.melhor_ms is None:
                self.melhor_ms = tempo_ms
            elif tempo_ms < self.melhor_ms:
                frase.append(f"Melhor volta! {delta_falado((self.melhor_ms - tempo_ms) / 1000)} mais rápido.")
                self.melhor_ms = tempo_ms
                recorde = True
            else:
                frase.append(f"{delta_falado((tempo_ms - self.melhor_ms) / 1000)} mais lento que a melhor.")
        else:
            frase.append(f"Volta {v['volta']} gravada, sem tempo oficial.")

        if v["comb_usado"] > 0.01:
            self.consumos.append(v["comb_usado"])
            media = sum(self.consumos[-3:]) / len(self.consumos[-3:])
            restam = p["combustivel"] / media
            if restam < 2:
                frase.append(f"Atenção ao combustível, só {restam:.1f}".replace(".", ",") + " voltas.")
            else:
                frase.append(f"Combustível para {int(restam)} voltas.")

        if p["total_voltas"] > 1 and p["volta"] == p["total_voltas"] and not self.aviso_ultima:
            self.aviso_ultima = True
            frase.append("Última volta! Traz pra casa.")

        self.voz.falar(" ".join(frase))

        vel_max = max((a[2] for a in v["amostras"]), default=0)
        pneu_max = max((max(a[9:13]) for a in v["amostras"]), default=0)
        linha = {
            "data_hora": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "sessao": self.sessao, "carro": v["carro"], "volta": v["volta"],
            "tempo": tempo_texto(tempo_ms), "tempo_ms": tempo_ms or "",
            "melhor_da_sessao": "sim" if recorde or (tempo_ms and tempo_ms == self.melhor_ms) else "",
            "combustivel_usado": round(v["comb_usado"], 2), "vel_max_kmh": vel_max,
            "pneu_max_c": pneu_max, "arquivo": os.path.relpath(arq, PASTA_DADOS),
        }
        for destino in (os.path.join(self.pasta, "resumo.csv"), os.path.join(PASTA_DADOS, "historico.csv")):
            novo = not os.path.exists(destino)
            with open(destino, "a", newline="", encoding="utf-8") as fh:
                w = csv.DictWriter(fh, fieldnames=CAMPOS_RESUMO)
                if novo:
                    w.writeheader()
                w.writerow(linha)


# ---------------------------------------------------------------- principal

def obter_ip(arg_ip):
    cfg = {}
    if os.path.exists(ARQ_CONFIG):
        with open(ARQ_CONFIG, encoding="utf-8") as fh:
            cfg = json.load(fh)
    ip = arg_ip or cfg.get("ip_ps")
    if not ip:
        print("No PS4: Configurações > Rede > Ver status da conexão > Endereço IP")
        ip = input("Digite o IP do PS4 (ex: 192.168.0.15): ").strip()
    if ip != "127.0.0.1":
        cfg["ip_ps"] = ip
        with open(ARQ_CONFIG, "w", encoding="utf-8") as fh:
            json.dump(cfg, fh)
    return ip


def main():
    ap = argparse.ArgumentParser(description="Engenheiro de corrida GT7")
    ap.add_argument("--ip", help="IP do PS4/PS5")
    ap.add_argument("--sessao", help="nome da sessão (pista, carro...)")
    ap.add_argument("--sem-voz", action="store_true", help="desliga a voz")
    ap.add_argument("--limite-pneu", type=float, default=100.0, help="temperatura de aviso do pneu (°C)")
    args = ap.parse_args()

    ip = obter_ip(args.ip)
    sessao = args.sessao
    if sessao is None:
        sessao = input("Nome da sessão (pista/carro, Enter para pular): ").strip()

    voz = Voz(not args.sem_voz)
    eng = Engenheiro(sessao, voz, args.limite_pneu)

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("0.0.0.0", PORTA_LOCAL))
    sock.settimeout(1.0)

    print(f"\nConectando no console {ip}... (Ctrl+C para encerrar)")
    print(f"As voltas serão salvas em: {PASTA_DADOS}\n")
    voz.falar("Engenheiro na escuta. Bom treino!")

    ultimo_oi = 0
    ultimo_print = 0
    conectado = False
    while True:
        agora = time.monotonic()
        if agora - ultimo_oi > 1.0:
            try:
                sock.sendto(b"A", (ip, PORTA_PS))
            except OSError as e:
                print(f"\rErro ao enviar para {ip}: {e}          ", end="")
            ultimo_oi = agora
        try:
            dados, _ = sock.recvfrom(4096)
        except socket.timeout:
            if conectado:
                print("\nSem sinal do console... (jogo fechado ou Wi-Fi caiu?)")
                conectado = False
            else:
                print("\rAguardando dados do GT7... (o jogo precisa estar aberto)", end="")
            continue
        except ConnectionResetError:
            continue

        d = decifrar(dados)
        if not d:
            continue
        if not conectado:
            print("\nRecebendo telemetria do GT7!                         ")
            conectado = True
        p = ler_pacote(d)
        eng.processar(p)

        if agora - ultimo_print > 0.25:
            ultimo_print = agora
            pn = "/".join(f"{t:.0f}" for t in p["pneus"])
            pos = f"P{p['posicao']}/{p['carros']} " if p["carros"] > 0 else ""
            voltas = f"{p['volta']}/{p['total_voltas']}" if p["total_voltas"] > 0 else str(p["volta"])
            print(f"\r{pos}Volta {voltas} | {p['vel_kmh']:5.0f} km/h | M{p['marcha']} | "
                  f"{p['rpm']:5.0f} rpm | Comb {p['combustivel']:5.1f} | Pneus {pn} | "
                  f"Melhor {tempo_texto(p['melhor_ms'])}   ", end="")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nEncerrado. Seus dados estão na pasta 'dados'.")
    except OSError as e:
        print(f"\nErro de rede: {e}")
        print("Se a porta 33740 estiver em uso, feche outros programas de telemetria.")
        input("Aperte Enter para sair...")
