import os
import shutil
import socket
import subprocess
from datetime import datetime


def run_cmd(cmd):
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, check=False)
        return res.stdout.strip().splitlines(), res.stderr.strip()
    except Exception as e:
        return [], str(e)


def list_used_ports():
    print("\n=== [1] PORTAS EM USO (LISTEN / CONEXÕES ATIVAS) ===")
    if shutil.which("ss"):
        lines, err = run_cmd(["ss", "-tupna"])
        if lines:
            for line in lines[:50]:
                print(line)
            if len(lines) > 50:
                print(f"... ({len(lines) - 50} linhas adicionais omitidas)")
            return
        if err:
            print(f"Aviso ao rodar ss: {err}")

    if shutil.which("netstat"):
        lines, _ = run_cmd(["netstat", "-tupna"])
        for line in lines[:50]:
            print(line)
        return

    print("ss/netstat não encontrados; lendo /proc/net/tcp e /proc/net/udp:")
    for proto, path in [("TCP", "/proc/net/tcp"), ("UDP", "/proc/net/udp")]:
        if os.path.exists(path):
            with open(path, "r") as f:
                next(f, None)
                for raw in f:
                    cols = raw.split()
                    if len(cols) >= 4:
                        ip_hex, port_hex = cols[1].split(":")
                        port = int(port_hex, 16)
                        ip_bytes = bytes.fromhex(ip_hex)[::-1]
                        ip_str = socket.inet_ntoa(ip_bytes)
                        print(f"{proto:3s} | {ip_str}:{port} | estado_hex={cols[3]}")


def show_network_logs(lines_limit=30):
    print(f"\n=== [2] LOGS DE REDE (ÚLTIMAS {lines_limit} LINHAS) ===")
    found_any = False

    if shutil.which("journalctl"):
        units = ["NetworkManager", "systemd-networkd", "ssh", "sshd", "ufw", "firewalld"]
        cmd = ["journalctl", "-n", str(lines_limit), "--no-pager"]
        for u in units:
            cmd.extend(["-u", u])
        lines, _ = run_cmd(cmd)
        if lines and not (len(lines) == 1 and lines[0].startswith("-- No entries")):
            print("-- via journalctl (unidades de rede/firewall/ssh) --")
            for line in lines:
                print(line)
            found_any = True

    log_candidates = [
        "/var/log/ufw.log",
        "/var/log/syslog",
        "/var/log/messages",
        "/var/log/auth.log",
        "/var/log/secure",
    ]
    keywords = ("dhcp", "network", "nm-dispatcher", "link", "wlan", "eth", "enp", "wlp", "ufw", "ssh", "firewall", "port")

    for path in log_candidates:
        if os.path.isfile(path) and os.access(path, os.R_OK):
            try:
                with open(path, "r", errors="ignore") as f:
                    all_lines = f.readlines()
                matched = [
                    ln.rstrip()
                    for ln in all_lines[-600:]
                    if any(k in ln.lower() for k in keywords)
                ]
                if matched:
                    print(f"\n-- {path} --")
                    for ln in matched[-lines_limit:]:
                        print(ln)
                    found_any = True
            except PermissionError:
                print(f"Sem permissão para ler {path} (tente executar com sudo).")

    if not found_any:
        print("Nenhum log de rede encontrado nos caminhos padrão ou sem permissão de leitura.")


def main():
    print(f"Varredura de rede iniciada em {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Host: {socket.gethostname()}")
    list_used_ports()
    show_network_logs(lines_limit=30)
    print("\nConcluído.")


if __name__ == "__main__":
    main()
