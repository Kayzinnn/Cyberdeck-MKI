"""
modules/spotify.py

Música atual tocando no Spotify (ou qualquer player compatível com MPRIS:
Spotify, VLC, Chrome, etc). Usa o `playerctl`, que fala com o DBus por
baixo dos panos — mais simples e estável do que integrar a API oficial
do Spotify (que exige OAuth).

Instalar no Linux:  sudo apt install playerctl
"""

import subprocess


def _playerctl(*args):
    try:
        result = subprocess.run(
            ["playerctl", *args],
            capture_output=True,
            text=True,
            timeout=2,
        )
        if result.returncode != 0:
            return None
        output = result.stdout.strip()
        return output if output else None
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return None


def get_now_playing():
    """Retorna {'title': ..., 'artist': ...} ou None se nada estiver tocando
    (ou se playerctl não estiver instalado)."""
    title = _playerctl("metadata", "title")
    artist = _playerctl("metadata", "artist")

    if title is None and artist is None:
        return None

    return {"title": title, "artist": artist}


def get_playback_status():
    """Retorna 'Playing', 'Paused', 'Stopped' ou None."""
    return _playerctl("status")
