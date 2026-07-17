# 🖥️ Cyberdeck MK.I

> Reaproveitando um netbook HP Mini 210-1000 como um terminal de campo dedicado: monitoramento do próprio sistema, ambiente de programação, leitura e música — com um painel OLED físico embutido na moldura, controlado por um ESP32.

Estética de referência: *Ghost in the Shell* — peças impressas em 3D em PETG preto fosco, terminal `zsh` + `kitty`, visual limpo, sem nada supérfluo.

---

## 📸 Conceito

- **Hardware:** HP Mini 210-1000 (Intel Atom N450/N455) + SSD
- **Painel físico:** OLED 1.3" 128x64 (I²C) embutida na moldura da tela
- **Cérebro do painel:** ESP32, escondido dentro do gabinete, alimentado via USB
- **4 telas rotativas no OLED:** Sistema · Rede · Dev · Relógio

```
LINUX (HP Mini) --USB (interno)--> ESP32 --I²C--> OLED 1.3" 128x64
                                     ↑
                              Alimentação 5V
```

O netbook nunca fala diretamente com o display — ele manda o estado completo
do sistema pro ESP32 via serial, e o ESP32 decide sozinho qual tela mostrar
e quando rotacionar.

---

## 📁 Estrutura do projeto

```
├── main.py                  # Loop principal: coleta + envio
├── config.py                # Modo emulador/serial, portas, intervalos
├── modules/
│   ├── cpu.py                # Uso de CPU
│   ├── ram.py                # Uso de RAM
│   ├── disk.py                # Uso de disco
│   ├── network.py              # IP, sinal wifi, velocidade de rede
│   ├── clock.py                # Hora e data
│   ├── battery.py               # Nível de bateria
│   ├── temperature.py            # Temperatura da CPU
│   ├── git_status.py              # Branch git atual
│   ├── system.py                   # Containers Docker, versão do Python
│   └── spotify.py                    # Música atual (via MPRIS/playerctl)
├── display/
│   ├── oled_protocol.py        # Formato da mensagem enviada ao ESP32
│   ├── serial_sender.py         # Envio via USB serial (com reconexão automática)
│   └── emulator.py               # Simulação das 4 telas no terminal
└── assets/
```

---

## 🚀 Rodando o projeto

```bash
python3 -m venv venv
source venv/bin/activate
pip install psutil pyserial

python main.py
```

Por padrão, `USE_EMULATOR = True` em `config.py` — o programa roda num modo
emulador, desenhando as 4 telas no próprio terminal, útil enquanto o
hardware físico (ESP32 + OLED) ainda não está pronto.

Quando o ESP32 estiver conectado, basta:
1. Ajustar `SERIAL_PORT` em `config.py` pra porta real (ex: `/dev/ttyUSB0`)
2. Trocar `USE_EMULATOR` pra `False`

---

## 🔌 Protocolo de comunicação

O netbook manda **uma linha JSON por segundo** pro ESP32, com o estado
completo do sistema:

```json
{"cpu":18,"ram":42,"disk":55,"temp":48,"battery":87,"ip":"192.168.0.15","wifi_dbm":-70,"net_up_kbps":120,"net_down_kbps":80,"git_branch":"main","docker_up":2,"python_version":"3.11.2","time":"13:45","date":"14/07/2025"}
```

O ESP32 escolhe qual tela desenhar com esses dados — o Python nunca manda
"comando de tela", só dados.

---

## ✅ Status atual

| Área | Status |
|---|---|
| Módulos de coleta (Python) | ✅ Implementados e testados |
| Protocolo de comunicação | ✅ Definido |
| Emulador de terminal | ✅ Funcionando |
| Envio serial real | ✅ Escrito, aguardando hardware pra testar |
| Firmware do ESP32 | ⏳ Não iniciado |
| Moldura 3D da OLED | ⏳ Não iniciado |
| Sistema operacional definitivo (Debian 12) | ⏳ Pendente |

---

## 🗺️ Roadmap

- [ ] Resolver bateria do HP Mini e instalar o SSD
- [ ] Instalar Debian 12 + ambiente mínimo (Xfce ou i3wm)
- [ ] Comprar ESP32 + OLED 1.3" 128x64
- [ ] Modelar e imprimir a moldura em 3D
- [ ] Escrever o firmware do ESP32 (leitura serial + desenho das 4 telas)
- [ ] Testar `serial_sender.py` com o hardware real
- [ ] Configurar boot automático (`systemd`/`crontab`)

---

## 🛠️ Ambiente de trabalho

| Necessidade | Ferramenta |
|---|---|
| Editor de código | Neovim (ou VS Code remoto via SSH, pro hardware não sofrer) |
| Controle de versão | Git |
| Dashboard extra no terminal | `btop` / `glances` |
| Música (arquivos locais) | `cmus` |
| Música (Spotify Premium) | `ncspot` |

---

## 📄 Licença

Projeto pessoal — sinta-se livre pra usar como referência pro seu próprio cyberdeck.
