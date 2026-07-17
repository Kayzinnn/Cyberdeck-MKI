# config.py — configurações centrais do KSYRO DECK

# --- Modo de execução ---
# True  -> roda o emulador no terminal (útil enquanto o ESP32/OLED não chegam)
# False -> tenta enviar os dados de verdade pela serial pro ESP32
USE_EMULATOR = True

# --- Comunicação serial (usada quando USE_EMULATOR = False) ---
SERIAL_PORT = "/dev/ttyUSB0"   # no Windows seria algo como "COM5"
BAUD_RATE = 115200
SERIAL_TIMEOUT = 2             # segundos

# --- Timing ---
REFRESH_INTERVAL = 1.0         # segundos entre cada leitura/envio
SCREEN_ROTATE_INTERVAL = 4     # segundos que cada tela fica visível no emulador

# --- Ordem das telas (o ESP32 vai seguir essa mesma ordem/nomes) ---
SCREENS = ["system", "network", "dev", "clock"]
