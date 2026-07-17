# KAYRO DECK Mk.I — Documentação do Projeto

> Cyberdeck baseado num HP Mini 210-1000, com SSD novo, monitor de sistema em Python
> integrado a um display OLED físico embutido na moldura, controlado por um ESP32.

---

## 1. Visão geral

O projeto transforma um netbook HP Mini 210-1000 (Intel Atom N450/N455) num
"terminal de campo": uma máquina dedicada pra programar, treinar, ler, ouvir
música e monitorar seus próprios indicadores (CPU, RAM, disco, rede, bateria,
temperatura), com um painel OLED físico embutido na moldura da tela mostrando
esses dados em tempo real — sem depender do monitor principal estar ligado.

**Estética de referência:** visual "Ghost in the Shell" — peças impressas em
3D em PETG preto fosco, OLED nivelada com a moldura, terminal em `zsh` +
`kitty`, sem nada supérfluo na tela.

---

## 2. Hardware

| Item | Status | Observações |
|---|---|---|
| HP Mini 210-1000 (Atom N450, ~1-2GB RAM) | ✅ Adquirido | Bateria com problema — precisa diagnosticar/trocar |
| SSD (substituindo HD original) | ✅ Comprado | Ainda não instalado |
| ESP32 DevKit | ⏳ Pendente | Vai ficar escondido dentro do gabinete |
| Display OLED 1.3" 128x64 (I²C, tipo SH1106/SSD1306) | ⏳ Pendente | Embutido na moldura da tela, nivelado |
| Moldura de encaixe da OLED | ⏳ Pendente | Peça impressa em 3D (PETG preto fosco) |

**Esquema de conexão definido:**

```
LINUX (HP Mini) --USB (interno)--> ESP32 --I²C--> OLED 1.3" 128x64
                                     ↑
                              Alimentação 5V
```

O ESP32 conversa com o netbook via cabo USB (que também o alimenta) e com o
display via I²C. O netbook nunca fala diretamente com o OLED — tudo passa
pelo ESP32.

---

## 3. Sistema Operacional

**Decisão:** Debian 12 (bookworm), com ambiente gráfico mínimo.

Comparativo feito durante o projeto:

| Distro | Perfil | Quando escolher |
|---|---|---|
| **Debian 12 + Xfce** | Leve, repositório enorme, muito estável | Equilíbrio entre leveza e facilidade — escolha atual |
| **MX Linux** | Base Debian, otimizado pra PC antigo | Se quiser ferramentas de config prontas |
| **antiX** | Extremamente leve, visual cru | Se a RAM for muito curta (≤1GB) |
| **Q4OS** | Leve, visual parecido com Windows | Se quiser estranhar menos a navegação |
| **i3wm** (window manager, não distro) | Tiling, 100% teclado, quase zero overhead | Combina mais com a estética do projeto; curva de aprendizado |

**Recomendação final combinada:** Debian 12 + i3wm (no lugar do Xfce) +
Neovim + tmux + cmus/ncspot — deixa a RAM quase toda livre pra
compilar/programar, sem o peso de um desktop environment completo.

⚠️ Na instalação do Debian: **não marcar nenhum ambiente de desktop** na tela
de seleção de pacotes do instalador. Instalar só "standard system utilities"
e configurar o Xfce/i3 manualmente depois, pra evitar que o instalador puxe
GNOME por padrão (pesado demais pro Atom).

### Ferramentas de trabalho decididas

| Necessidade | Ferramenta | Observação |
|---|---|---|
| Editor de código | Neovim | Leve, roda bem no Atom. VS Code funciona mas é pesado (Electron) — alternativa: usar VS Code no PC principal via extensão *Remote-SSH*, com o netbook só como servidor |
| Controle de versão | Git | Roda liso em qualquer hardware |
| Dashboard de sistema no terminal | `btop` ou `glances` | Complementa o OLED físico |
| Leitura de ebooks | `epr` / `fbreader` (leve) ou Calibre (mais pesado) | — |
| Música (arquivos locais) | `cmus` | Testado no Ubuntu como ambiente de prova |
| Música (Spotify Premium) | `ncspot` | Cliente de terminal completo — testado, conta é Premium |

---

## 4. Estrutura do projeto de software

```
ksyro_deck/  (nome do projeto no código: "KAYRO DECK Mk.I")
├── main.py                  # Orquestrador principal (loop de coleta + envio)
├── config.py                # Configurações (modo emulador/serial, portas, intervalos)
├── modules/
│   ├── cpu.py                # get_cpu_usage()
│   ├── ram.py                # get_ram_usage()
│   ├── disk.py                # get_disk_usage()
│   ├── network.py             # get_ip(), get_wifi_signal(), get_network_speed()
│   ├── clock.py                # get_time(), get_date()
│   ├── battery.py              # get_battery_level(), is_charging()
│   ├── temperature.py          # get_cpu_temp()
│   ├── git_status.py           # get_git_branch(), has_uncommitted_changes()
│   ├── system.py                # get_docker_containers(), get_python_version()
│   └── spotify.py                # get_now_playing(), get_playback_status() (via playerctl/MPRIS)
├── display/
│   ├── oled_protocol.py        # Formato da mensagem enviada ao ESP32
│   ├── serial_sender.py         # Envio via USB serial (com reconexão automática)
│   └── emulator.py               # Simulação das 4 telas no terminal
└── assets/
```

### Status de cada peça

| Peça | Status |
|---|---|
| Todos os módulos de coleta de dados (`modules/`) | ✅ Implementados e testados |
| Protocolo de comunicação (JSON por linha) | ✅ Definido |
| Emulador de terminal (4 telas rotativas) | ✅ Funcionando |
| `serial_sender.py` (envio real pro ESP32) | ✅ Escrito, mas não testado com hardware (ESP32 ainda não chegou) |
| Firmware do ESP32 | ⏳ Não iniciado — depende da compra do ESP32/OLED |

---

## 5. Arquitetura de software (como os dados fluem)

1. `main.py` chama todos os módulos em `modules/` a cada ciclo (`REFRESH_INTERVAL`, hoje 1s)
2. Os dados viram um dicionário único via `oled_protocol.build_state(...)`
3. Esse dicionário é serializado como **uma linha JSON** (`oled_protocol.encode`)
4. Dependendo de `USE_EMULATOR` em `config.py`:
   - **Emulador** → `display/emulator.py` desenha uma das 4 telas no terminal, rotacionando sozinho a cada `SCREEN_ROTATE_INTERVAL` (hoje 4s)
   - **Serial** → `display/serial_sender.py` manda a linha JSON pro ESP32 via USB, com reconexão automática se o cabo for desconectado

**Exemplo de linha enviada:**
```json
{"cpu":18,"ram":42,"disk":55,"temp":48,"battery":87,"ip":"192.168.0.15","wifi_dbm":-70,"net_up_kbps":120,"net_down_kbps":80,"git_branch":"main","docker_up":2,"python_version":"3.11.2","time":"13:45","date":"14/07/2025"}
```

**Decisão de design importante:** o Python nunca manda "comando de tela" — ele
sempre manda o estado inteiro, e é o **ESP32 quem decide** qual das 4 telas
mostrar e quando rotacionar. Isso mantém o protocolo simples e desacopla
coleta de dados de lógica de exibição.

As 4 telas definidas (mesmas do mockup original):
1. **Sistema** — CPU, RAM, disco, temperatura, bateria
2. **Rede** — IP, sinal wifi, upload/download
3. **Dev** — branch do git, containers Docker ativos, versão do Python
4. **Relógio** — hora e data

---

## 6. Decisões e correções ao longo do projeto

- Docker: módulo já implementado (`system.py`), mas retorna `None`
  graciosamente se o Docker não estiver instalado — não é bloqueante, o
  usuário ainda vai aprender a usar Docker.
- `get_network_speed()` inicialmente travava o loop principal por 0.5s
  (necessário pra medir a taxa de tráfego). Corrigido rodando a amostragem
  numa **thread em background**, então a leitura no loop principal é sempre
  instantânea.
- Bug corrigido: import duplicado/conflitante entre `modules/network.py` e um
  arquivo temporário `modules/network_extra.py` — consolidado tudo em um
  único `modules/network.py` com `get_ip`, `get_wifi_signal` e
  `get_network_speed` juntos.

---

## 7. O que falta fazer (pendências)

### Hardware
- [ ] Diagnosticar/resolver o problema de bateria do HP Mini
- [ ] Instalar o SSD novo no netbook
- [ ] Comprar ESP32 DevKit
- [ ] Comprar display OLED 1.3" 128x64 (I²C)
- [ ] Modelar e imprimir em 3D a moldura de encaixe da OLED (PETG preto fosco)
- [ ] Montagem física: OLED embutida e nivelada na moldura, ESP32 escondido internamente, fiação de alimentação 5V

### Sistema Operacional
- [ ] Instalar Debian 12 (netinstall, sem ambiente de desktop marcado)
- [ ] Instalar e configurar Xfce mínimo (ou i3wm, se decidir migrar)
- [ ] Instalar pacotes base: `python3`, `pip`, `git`, `cargo`/build tools
- [ ] Instalar e configurar Neovim
- [ ] Instalar `cmus` e/ou `ncspot` (testado antes no Ubuntu, replicar no Debian)
- [ ] Instalar `btop`/`glances` pra dashboard de terminal complementar
- [ ] Configurar o projeto pra rodar automaticamente no boot (`systemd` ou `crontab @reboot`)

### Software (ESP32)
- [ ] Escrever o firmware do ESP32 (Arduino/PlatformIO):
  - Ler linha JSON da serial USB (usar `ArduinoJson`)
  - Desenhar as 4 telas na OLED (biblioteca tipo `Adafruit_SSD1306`/`U8g2`)
  - Lógica de rotação automática entre as 4 telas
- [ ] Testar `serial_sender.py` com o ESP32 real (hoje só testado em modo emulador)
- [ ] Ajustar `SERIAL_PORT` em `config.py` pra porta real do ESP32 no Linux (ex: `/dev/ttyUSB0`)
- [ ] Trocar `USE_EMULATOR = True` para `False` em `config.py` quando o hardware estiver pronto

### Módulos que dependem de configuração adicional
- [ ] `playerctl` instalado, pra `modules/spotify.py` funcionar de verdade
- [ ] `iwconfig`/`wireless-tools` instalado, pra `modules/network.py` (sinal wifi) funcionar
- [ ] Verificar se o sensor de temperatura do Atom N450 aparece no `psutil.sensors_temperatures()` — alguns Atom antigos não expõem isso, pode precisar de um sensor alternativo

### Branding
- [ ] Padronizar o nome do projeto — o mockup visual usa "KSYRO DECK Mk.I", mas o código atual (`main.py`) usa "KAYRO DECK Mk.I". Decidir um e ajustar o outro.

---

## 8. Resumo rápido do estado atual

✅ **Pronto e testado:** toda a parte Python (módulos de coleta, protocolo,
emulador de terminal) — roda hoje no notebook principal via `python main.py`
em modo emulador, mostrando as 4 telas rotativas com dados reais da máquina.

⏳ **Esperando hardware:** ESP32, OLED e a moldura 3D. Assim que chegarem, o
próximo passo é escrever o firmware do ESP32 e testar o `serial_sender.py`
com o hardware de verdade.

⏳ **Esperando decisão/tempo:** reinstalação do sistema operacional no HP
Mini (Debian 12), resolver a bateria, e configurar o ambiente de trabalho
(editor, música, dashboards de terminal).
