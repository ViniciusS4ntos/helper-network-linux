# Scripts de Monitoramento e Varredura Linux (Python)

Conjunto de três scripts em Python (utilizando apenas a biblioteca padrão, sem dependências externas) para inspecionar processos, portas, logs e tráfego de rede no Linux.

## O que cada script faz

* **`audit_linux.py`:** lista processos com maior uso de CPU e memória, aponta processos iniciados em diretórios como `/tmp`, `/var/tmp`, `/dev/shm` ou `/home`, mostra portas e conexões, busca arquivos modificados nas últimas 24 horas em pastas críticas e lista contas com shell interativo além de tarefas `cron`.
* **`net_ports_logs.py`:** exibe portas em escuta e conexões de rede ativas (via `ss`, `netstat` ou `/proc/net`) e reúne registros recentes de rede vindos do `journalctl` e de arquivos em `/var/log`.
* **`net_io_monitor.py`:** acompanha em tempo real a taxa de entrada (`RX`) e saída (`TX`) por interface de rede e o total acumulado a partir de `/proc/net/dev`.

## Como usar

```bash
# Varredura geral do sistema (recomendado usar sudo para maior visibilidade)
sudo python3 audit_linux.py

# Portas em uso e logs de rede (sudo ajuda a ler logs restritos e PIDs)
sudo python3 net_ports_logs.py

# Monitoramento contínuo de entrada (RX) e saída (TX) — Ctrl+C encerra
python3 net_io_monitor.py
```

## Observações

* Desenvolvidos para sistemas **Linux** (dependem de arquivos e utilitários do sistema como `/proc/net/dev`, `ss` e `journalctl`).
* Executar com `sudo` amplia a visibilidade sobre processos de outros usuários e arquivos de log protegidos; sem `sudo`, os scripts ainda funcionam, mas podem omitir informações restritas.