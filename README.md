# Linux Monitoring & Audit Scripts (Python)

[PT-BR](README-pt-br.md)

A set of three standalone Python scripts (using only the Python standard library, with no external dependencies) to inspect processes, ports, logs, and network traffic on Linux.

## What each script does

* **`audit_linux.py`:** lists processes with the highest CPU and memory usage, flags processes started from directories such as `/tmp`, `/var/tmp`, `/dev/shm`, or `/home`, displays ports and connections, searches for files modified in the last 24 hours in critical folders, and lists accounts with interactive shells as well as `cron` jobs.
* **`net_ports_logs.py`:** displays listening ports and active network connections (via `ss`, `netstat`, or `/proc/net`) and gathers recent network log entries from `journalctl` and `/var/log` files.
* **`net_io_monitor.py`:** monitors real-time ingress (`RX`) and egress (`TX`) rates per network interface along with cumulative totals from `/proc/net/dev`.

## Usage

```bash
# General system audit (sudo recommended for full visibility)
sudo python3 audit_linux.py

# Active ports and network logs (sudo helps read restricted logs and PIDs)
sudo python3 net_ports_logs.py

# Continuous ingress (RX) and egress (TX) monitoring — press Ctrl+C to stop
python3 net_io_monitor.py
```

## Notes

* Built for **Linux** environments (relies on kernel files and system utilities such as `/proc/net/dev`, `ss`, and `journalctl`).
* Running with `sudo` grants visibility into processes owned by other users and protected log files; without `sudo`, the scripts still run but may omit restricted details.