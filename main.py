"""
main.py — KAYRO DECK Mk.I

Loop principal: coleta os dados dos módulos, monta o "estado" com o
protocolo padrão, e manda pro emulador (terminal) ou pro ESP32 (serial),
conforme USE_EMULATOR em config.py.
"""
from boot import boot_screen
boot_screen()  # exibe a tela de boot antes de iniciar o loop principal

import time

from config import (
    USE_EMULATOR, REFRESH_INTERVAL, SCREEN_ROTATE_INTERVAL,
)
from display import oled_protocol

from modules.cpu import get_cpu_usage
from modules.ram import get_ram_usage
from modules.disk import get_disk_usage
from modules.network import get_ip
from modules.clock import get_time, get_date

# --- Módulos opcionais: ainda não implementados no seu projeto.
# O try/except evita que o programa quebre enquanto você não cria cada um.
# Quando criar modules/battery.py etc., é só o import funcionar normal.
try:
    from modules.battery import get_battery_level
except ImportError:
    get_battery_level = lambda: None

try:
    from modules.temperature import get_cpu_temp
except ImportError:
    get_cpu_temp = lambda: None

try:
    from modules.network import get_wifi_signal, get_network_speed
except ImportError:
    get_wifi_signal = lambda: None
    get_network_speed = lambda: (None, None)

try:
    from modules.git_status import get_git_branch
except ImportError:
    get_git_branch = lambda: None

try:
    from modules.system import get_docker_containers, get_python_version
except ImportError:
    get_docker_containers = lambda: None
    get_python_version = lambda: None

try:
    from modules.clock import get_date
except ImportError:
    get_date = lambda: None


def collect_state() -> dict:
    """Chama todos os módulos e monta o dicionário de estado padrão."""
    net_up, net_down = get_network_speed()

    return oled_protocol.build_state(
        cpu=get_cpu_usage(),
        ram=get_ram_usage(),
        disk=get_disk_usage(),
        temp=get_cpu_temp(),
        battery=get_battery_level(),
        ip=get_ip(),
        wifi_dbm=get_wifi_signal(),
        net_up_kbps=net_up,
        net_down_kbps=net_down,
        git_branch=get_git_branch(),
        docker_up=get_docker_containers(),
        python_version=get_python_version(),
        time_str=get_time(),
        date_str=get_date(),
    )


def run_emulator():
    from display.emulator import Emulator

    emu = Emulator()
    last_rotate = time.time()

    while True:
        state = collect_state()

        print("\033c", end="")  # limpa o terminal
        print("KAYRO DECK Mk.I — [modo emulador]\n")
        print(emu.render(state))

        if time.time() - last_rotate >= SCREEN_ROTATE_INTERVAL:
            emu.advance()
            last_rotate = time.time()

        time.sleep(REFRESH_INTERVAL)


def run_serial():
    from display.serial_sender import SerialSender

    sender = SerialSender()
    try:
        while True:
            state = collect_state()
            ok = sender.send(state)

            print("\033c", end="")
            print("KAYRO DECK Mk.I — [modo serial]\n")
            status = "ESP32 conectado" if ok else "ESP32 não encontrado, tentando..."
            print(f"Status: {status}")
            print(state)

            time.sleep(REFRESH_INTERVAL)
    finally:
        sender.close()


if __name__ == "__main__":
    if USE_EMULATOR:
        run_emulator()
    else:
        run_serial()
