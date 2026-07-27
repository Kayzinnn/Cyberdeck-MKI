# Criar uma tela anterior de boot para falar da inicialização do sistema, e depois ir para a tela de relógio.
import time
import os

BOOT_STEEPS = [
    "Inicializando módulos...",
    "Carregando configurações...",
    "Verificando hardware...",
    "Conectando à rede...",
    "Iniciando serviços...",
    "Preparando interface...",
    "Finalizando inicialização...",
]

def clear():
    os.system('cls' if os.name == 'nt' else 'clear') # Limpa a tela do terminal


def boot_screen(): # aqui cria uma tela de boot que simula a inicialização do sistema
    clear()
    print("---------------------------")
    print("----- Monitor Deck --------")
    print("---------------------------")

    for step in BOOT_STEEPS:
        print(f"[ ] {step}", end="", flush=True)
        time.sleep(0.35)

        print("\r", end="")
        print(f"[✓] {step}")

        time.sleep(0.15)

    print("\nSystem Ready.\n")

    input("Press ENTER to continue...")