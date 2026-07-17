"""
modules/battery.py

Nível de bateria do netbook. Usa psutil, que já lê a bateria via
/sys/class/power_supply no Linux (funciona bem em laptops/netbooks).
Retorna None se não houver bateria (ex: rodando num desktop).
"""

import psutil


def get_battery_level():
    battery = psutil.sensors_battery()
    if battery is None:
        return None
    return round(battery.percent)


def is_charging():
    battery = psutil.sensors_battery()
    if battery is None:
        return None
    return battery.power_plugged
