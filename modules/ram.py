import psutil

def get_ram_usage():
    ram = psutil.virtual_memory()
    return ram.percent