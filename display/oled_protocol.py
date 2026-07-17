"""
oled_protocol.py

Define o FORMATO da mensagem trocada entre o netbook (Python) e o ESP32.

Protocolo escolhido: 1 objeto JSON por linha (newline-delimited JSON).
Motivo: simples de gerar no Python, simples de parsear no ESP32
(com a lib ArduinoJson), fácil de debugar (dá pra ler no Serial Monitor
a olho nu) e fácil de estender (novo campo = não quebra nada).

O netbook manda o estado INTEIRO a cada ciclo. O ESP32 decide sozinho
qual tela mostrar e quando rotacionar — o Python não manda "comando de
tela", só dados.

Exemplo de linha enviada:
{"cpu":18,"ram":42,"disk":55,"temp":48,"battery":87,"ip":"192.168.0.15",
"wifi_dbm":-70,"net_up_kbps":120,"net_down_kbps":80,"git_branch":"main",
"docker_up":2,"python_version":"3.11.2","time":"13:45","date":"14/07/2025"}
"""

import json


def build_state(
    cpu=None, ram=None, disk=None, temp=None, battery=None,
    ip=None, wifi_dbm=None, net_up_kbps=None, net_down_kbps=None,
    git_branch=None, docker_up=None, python_version=None,
    time_str=None, date_str=None,
):
    """Monta o dicionário padrão de estado. Campos não informados viram None
    (o ESP32 deve tratar None/ausente mostrando '--' ou similar)."""
    return {
        "cpu": cpu,
        "ram": ram,
        "disk": disk,
        "temp": temp,
        "battery": battery,
        "ip": ip,
        "wifi_dbm": wifi_dbm,
        "net_up_kbps": net_up_kbps,
        "net_down_kbps": net_down_kbps,
        "git_branch": git_branch,
        "docker_up": docker_up,
        "python_version": python_version,
        "time": time_str,
        "date": date_str,
    }


def encode(state: dict) -> bytes:
    """Serializa o estado pra uma linha JSON + \n, pronta pra mandar na serial."""
    return (json.dumps(state, separators=(",", ":")) + "\n").encode("utf-8")


def decode(line: str) -> dict:
    """Inverso do encode — útil pra testes/emulador lendo uma linha já enviada."""
    return json.loads(line.strip())
