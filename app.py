#!/usr/bin/env python3
"""Minimal local web app for Linux system statistics."""

from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import os
import shutil
import time

ROOT = Path(__file__).parent
PREVIOUS_CPU = None


def cpu_usage():
    global PREVIOUS_CPU
    values = [int(value) for value in Path("/proc/stat").read_text().splitlines()[0].split()[1:8]]
    total = sum(values)
    idle = values[3] + values[4]
    if PREVIOUS_CPU is None:
        PREVIOUS_CPU = (total, idle)
        return 0.0
    old_total, old_idle = PREVIOUS_CPU
    PREVIOUS_CPU = (total, idle)
    return round(100 * (1 - (idle - old_idle) / max(total - old_total, 1)), 1)


def memory():
    data = {}
    for line in Path("/proc/meminfo").read_text().splitlines():
        name, value = line.split(":", 1)
        data[name] = int(value.split()[0]) * 1024
    total, available = data["MemTotal"], data["MemAvailable"]
    return {"total": total, "used": total - available, "available": available}


def disks():
    seen, result = set(), []
    for mount in Path("/proc/mounts").read_text().splitlines():
        device, target, kind = mount.split()[:3]
        if target in seen or kind in {"tmpfs", "devtmpfs", "proc", "sysfs", "cgroup2", "overlay"}:
            continue
        try:
            usage = shutil.disk_usage(target)
            result.append({"mount": target, "used": usage.used, "total": usage.total})
            seen.add(target)
        except OSError:
            pass
    return result[:8]


def processes():
    rows = []
    for pid in filter(str.isdigit, os.listdir("/proc")):
        try:
            stat = Path(f"/proc/{pid}/stat").read_text().split()
            name = stat[1].strip("()")
            ticks = int(stat[13]) + int(stat[14])
            rows.append((ticks, {"pid": int(pid), "name": name, "cpu_ticks": ticks}))
        except (OSError, ValueError, IndexError):
            pass
    return [row for _, row in sorted(rows, key=lambda item: item[0], reverse=True)[:6]]


def network():
    result = []
    for line in Path("/proc/net/dev").read_text().splitlines()[2:]:
        name, values = line.split(":", 1)
        fields = values.split()
        result.append({"interface": name.strip(), "received": int(fields[0]), "sent": int(fields[8])})
    return result


def temperatures():
    readings = []
    for sensor in Path("/sys/class/thermal").glob("thermal_zone*/temp"):
        try:
            label = (sensor.parent / "type").read_text().strip() or "thermal"
            readings.append({"label": label, "celsius": round(int(sensor.read_text()) / 1000, 1)})
        except (OSError, ValueError):
            pass
    return readings


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    def do_GET(self):
        if self.path == "/api/stats":
            payload = {"cpu": cpu_usage(), "memory": memory(), "disks": disks(), "processes": processes(),
                       "network": network(), "temperatures": temperatures(), "updated": time.strftime("%H:%M:%S")}
            body = json.dumps(payload).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
            return
        super().do_GET()


if __name__ == "__main__":
    print("Linux Monitor running at http://localhost:8000")
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
