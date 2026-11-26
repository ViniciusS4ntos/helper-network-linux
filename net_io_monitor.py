import time
from datetime import datetime


def read_net_dev():
    stats = {}
    with open("/proc/net/dev", "r") as f:
        lines = f.readlines()[2:]

    for line in lines:
        if ":" not in line:
            continue
        iface, data = line.split(":", 1)
        iface = iface.strip()
        fields = data.split()
        if len(fields) >= 10:
            rx_bytes = int(fields[0])
            rx_pkts = int(fields[1])
            tx_bytes = int(fields[8])
            tx_pkts = int(fields[9])
            stats[iface] = {
                "rx_bytes": rx_bytes,
                "rx_pkts": rx_pkts,
                "tx_bytes": tx_bytes,
                "tx_pkts": tx_pkts,
            }
    return stats


def fmt_rate(bps):
    if bps >= 1024 * 1024:
        return f"{bps / (1024 * 1024):6.2f} MB/s"
    if bps >= 1024:
        return f"{bps / 1024:6.2f} KB/s"
    return f"{bps:6.0f} B/s"


def fmt_total(num_bytes):
    if num_bytes >= 1024**3:
        return f"{num_bytes / (1024**3):6.2f} GB"
    if num_bytes >= 1024**2:
        return f"{num_bytes / (1024**2):6.2f} MB"
    if num_bytes >= 1024:
        return f"{num_bytes / 1024:6.2f} KB"
    return f"{num_bytes:6.0f} B"


def monitor(interval=1.0, include_lo=False):
    prev = read_net_dev()
    prev_t = time.monotonic()
    print(f"Monitorando entrada (RX) e saída (TX) a cada {interval:.1f}s (Ctrl+C para parar)...")

    try:
        while True:
            time.sleep(interval)
            curr = read_net_dev()
            curr_t = time.monotonic()
            dt = max(curr_t - prev_t, 1e-6)

            now_str = datetime.now().strftime("%H:%M:%S")
            print(f"\n[{now_str}]")
            print(f"{'INTERFACE':<14} {'ENTRADA (RX)':>12} {'SAÍDA (TX)':>12} {'TOTAL RX':>10} {'TOTAL TX':>10}")
            print("-" * 64)

            for iface, c in sorted(curr.items()):
                if not include_lo and iface == "lo":
                    continue
                if iface not in prev:
                    continue
                p = prev[iface]
                rx_rate = max(0.0, (c["rx_bytes"] - p["rx_bytes"]) / dt)
                tx_rate = max(0.0, (c["tx_bytes"] - p["tx_bytes"]) / dt)
                print(
                    f"{iface:<14} "
                    f"{fmt_rate(rx_rate):>12} "
                    f"{fmt_rate(tx_rate):>12} "
                    f"{fmt_total(c['rx_bytes']):>10} "
                    f"{fmt_total(c['tx_bytes']):>10}"
                )

            prev = curr
            prev_t = curr_t
    except KeyboardInterrupt:
        print("\nMonitoramento encerrado.")


if __name__ == "__main__":
    monitor(interval=1.0, include_lo=False)
