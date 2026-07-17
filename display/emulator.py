"""
emulator.py

Simula no terminal as 4 telas que um dia vão aparecer no OLED físico,
seguindo o mesmo layout do mockup (Sistema / Rede / Dev / Relógio).

Isso permite desenvolver e testar TODO o fluxo (coleta -> protocolo -> exibição)
sem precisar do ESP32 em mãos. Quando o hardware chegar, o firmware do ESP32
vai ler a mesma linha JSON que esse emulador está simulando aqui.
"""

from config import SCREENS


def _bar(pct, width=10):
    """Gera uma barra tipo [████░░░░░░] a partir de uma porcentagem."""
    if pct is None:
        return "░" * width
    filled = int((pct / 100) * width)
    filled = max(0, min(width, filled))
    return "█" * filled + "░" * (width - filled)


def _box(lines, width=26):
    top = "┌" + "─" * width + "┐"
    bottom = "└" + "─" * width + "┘"
    body = [f"│ {line.ljust(width - 1)}│" for line in lines]
    return "\n".join([top, *body, bottom])


def render_system(state):
    lines = [
        f"CPU  {str(state.get('cpu', '--')).rjust(3)}% {_bar(state.get('cpu'))}",
        f"RAM  {str(state.get('ram', '--')).rjust(3)}% {_bar(state.get('ram'))}",
        f"DISK {str(state.get('disk', '--')).rjust(3)}% {_bar(state.get('disk'))}",
        f"{state.get('temp', '--')}°C        BAT {state.get('battery', '--')}%",
    ]
    return _box(["Tela 1 - Sistema", "", *lines])


def render_network(state):
    lines = [
        f"IP    {state.get('ip', '--')}",
        f"WIFI  {state.get('wifi_dbm', '--')} dBm",
        f"UP    {state.get('net_up_kbps', '--')} KB/s",
        f"DOWN  {state.get('net_down_kbps', '--')} KB/s",
    ]
    return _box(["Tela 2 - Rede", "", *lines])


def render_dev(state):
    lines = [
        f"GIT     {state.get('git_branch', '--')}",
        f"DOCKER  {state.get('docker_up', '--')} up",
        f"PYTHON  {state.get('python_version', '--')}",
    ]
    return _box(["Tela 3 - Dev", "", *lines])


def render_clock(state):
    lines = [
        f"{state.get('time', '--:--')}",
        f"{state.get('date', '--/--/----')}",
    ]
    return _box(["Tela 4 - Relógio", "", *lines])


_RENDERERS = {
    "system": render_system,
    "network": render_network,
    "dev": render_dev,
    "clock": render_clock,
}


class Emulator:
    def __init__(self, screens=SCREENS):
        self.screens = screens
        self._index = 0

    def current_screen_name(self):
        return self.screens[self._index % len(self.screens)]

    def advance(self):
        self._index = (self._index + 1) % len(self.screens)

    def render(self, state: dict) -> str:
        screen = self.current_screen_name()
        renderer = _RENDERERS.get(screen)
        if renderer is None:
            return f"[emulator] tela desconhecida: {screen}"
        return renderer(state)
