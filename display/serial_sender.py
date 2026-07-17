"""
serial_sender.py

Responsável por enviar os dados pro ESP32 via cabo USB (serial).
Feito pra não quebrar o programa se o ESP32 ainda não estiver plugado —
ele tenta reconectar sozinho a cada ciclo.

Precisa de: pip install pyserial
"""

import time

try:
    import serial
except ImportError:
    serial = None  # deixa o programa rodar mesmo sem pyserial instalado

from display import oled_protocol
from config import SERIAL_PORT, BAUD_RATE, SERIAL_TIMEOUT


class SerialSender:
    def __init__(self, port=SERIAL_PORT, baud=BAUD_RATE, timeout=SERIAL_TIMEOUT):
        self.port = port
        self.baud = baud
        self.timeout = timeout
        self.conn = None
        self._last_attempt = 0
        self._retry_interval = 3  # segundos entre tentativas de reconexão

    def _try_connect(self):
        if serial is None:
            print("[serial_sender] pyserial não instalado. Rode: pip install pyserial")
            return

        now = time.time()
        if now - self._last_attempt < self._retry_interval:
            return  # evita martelar tentativas de conexão a cada loop
        self._last_attempt = now

        try:
            self.conn = serial.Serial(self.port, self.baud, timeout=self.timeout)
            print(f"[serial_sender] Conectado ao ESP32 em {self.port}")
        except Exception as e:
            self.conn = None
            print(f"[serial_sender] ESP32 não encontrado em {self.port} ({e})")

    def send(self, state: dict):
        """Envia o estado atual. Se não tiver conexão, tenta reconectar."""
        if self.conn is None or not self.conn.is_open:
            self._try_connect()
            if self.conn is None:
                return False

        try:
            payload = oled_protocol.encode(state)
            self.conn.write(payload)
            return True
        except Exception as e:
            print(f"[serial_sender] Erro ao enviar, desconectando: {e}")
            self.conn = None
            return False

    def close(self):
        if self.conn and self.conn.is_open:
            self.conn.close()
