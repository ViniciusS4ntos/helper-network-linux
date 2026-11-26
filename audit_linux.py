import os
import pwd
import socket
import subprocess
from datetime import datetime, timedelta


def run_cmd(cmd):
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, check=False)
        return res.stdout.strip().splitlines()
    except Exception as e:
        return [f"Erro ao executar {' '.join(cmd)}: {e}"]


def check_processes():
    print("\n=== [1] PROCESSOS EM EXECUÇÃO (TOP CPU / MEM) ===")
    lines = run_cmd(["ps", "-eo", "pid,user,%cpu,%mem,comm,args", "--sort=-%cpu"])
    for line in lines[:21]:
        print(line)

    print("\n=== [2] PROCESSOS RODANDO FORA DE CAMINHOS PADRÃO ===")
    suspicious_prefixes = ("/tmp/", "/var/tmp/", "/dev/shm/", "/home/")
    all_procs = run_cmd(["ps", "-eo", "pid,user,comm,args"])
    found = False
    for line in all_procs[1:]:
        parts = line.split(None, 3)
        if len(parts) < 4:
            continue
        pid, user, comm, args = parts
        exe_path = args.split()[0] if args.split() else ""
        if exe_path.startswith(suspicious_prefixes):
            print(f"PID {pid} | user={user} | cmd={args}")
            found = True
    if not found:
        print("Nenhum executável iniciado diretamente de /tmp, /var/tmp, /dev/shm ou /home.")


def check_network():
    print("\n=== [3] PORTAS EM ESCUTA E CONEXÕES ATIVAS ===")
    lines = run_cmd(["ss", "-tupn"])
    for line in lines[:35]:
        print(line)


def check_recent_files(hours=24):
    print(f"\n=== [4] ARQUIVOS ALTERADOS NOS ÚLTIMOS {hours}H (/etc, /tmp, /var/tmp, /dev/shm) ===")
    cutoff = datetime.now().timestamp() - (hours * 3600)
    targets = ["/etc", "/tmp", "/var/tmp", "/dev/shm"]
    count = 0

    for base in targets:
        if not os.path.exists(base):
            continue
        for root, _, files in os.walk(base):
            for name in files:
                path = os.path.join(root, name)
                try:
                    st = os.lstat(path)
                    if st.st_mtime >= cutoff:
                        dt = datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
                        print(f"{dt} | {path}")
                        count += 1
                        if count >= 40:
                            print("Limite de 40 arquivos exibidos. Refine o escopo se necessário.")
                            return
                except (PermissionError, FileNotFoundError, OSError):
                    continue
    if count == 0:
        print("Nenhum arquivo recente encontrado nos diretórios monitorados.")


def check_users_and_cron():
    print("\n=== [5] CONTAS COM SHELL INTERATIVO ===")
    for p in pwd.getpwall():
        if p.pw_shell not in ("/usr/sbin/nologin", "/bin/false", "/usr/bin/nologin"):
            print(f"user={p.pw_name} | uid={p.pw_uid} | home={p.pw_dir} | shell={p.pw_shell}")

    print("\n=== [6] CRON JOBS DO SISTEMA (/etc/cron*) ===")
    for path in ["/etc/crontab"]:
        if os.path.isfile(path):
            print(f"-- {path} --")
            with open(path, "r", errors="ignore") as f:
                for line in f:
                    s = line.strip()
                    if s and not s.startswith("#"):
                        print(s)

    for d in ["/etc/cron.d", "/etc/cron.daily", "/etc/cron.hourly"]:
        if os.path.isdir(d):
            items = sorted(os.listdir(d))
            if items:
                print(f"{d}: {', '.join(items)}")


def main():
    print(f"Varredura iniciada em {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Host: {socket.gethostname()}")
    check_processes()
    check_network()
    check_recent_files(hours=24)
    check_users_and_cron()
    print("\nVarredura concluída.")


if __name__ == "__main__":
    main()
