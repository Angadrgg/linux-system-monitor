#!/usr/bin/env bash
# A dependency-light Linux system monitor. Press Ctrl+C to stop.

set -u

INTERVAL="${1:-2}"

if ! [[ "$INTERVAL" =~ ^[0-9]+([.][0-9]+)?$ ]]; then
  echo "Usage: $0 [refresh-seconds]" >&2
  exit 1
fi

command -v free >/dev/null || { echo "Missing required command: free" >&2; exit 1; }
command -v df >/dev/null || { echo "Missing required command: df" >&2; exit 1; }
command -v ps >/dev/null || { echo "Missing required command: ps" >&2; exit 1; }

read_cpu() {
  local line user nice system idle iowait irq softirq steal guest guest_nice total active
  read -r line user nice system idle iowait irq softirq steal guest guest_nice < /proc/stat
  total=$((user + nice + system + idle + iowait + irq + softirq + steal))
  active=$((total - idle - iowait))
  printf '%s %s\n' "$total" "$active"
}

read_network() {
  awk -F: 'NR>2 { gsub(/^[ \t]+/, "", $1); split($2, v, /[ \t]+/); printf "%-10s RX %-10s TX %-10s\n", $1, v[2], v[10] }' /proc/net/dev
}

read_temperature() {
  local found=0 zone value name
  for zone in /sys/class/thermal/thermal_zone*/temp; do
    [[ -r "$zone" ]] || continue
    value=$(<"$zone")
    name=$(<"${zone%/temp}/type" 2>/dev/null || true)
    name=${name:-thermal}
    awk -v n="$name" -v v="$value" 'BEGIN { printf "%-16s %.1f°C\n", n, v / 1000 }'
    found=1
  done
  [[ $found -eq 1 ]] || echo "No readable thermal sensors found."
}

prev_cpu=$(read_cpu)
while :; do
  sleep "$INTERVAL"
  clear
  now=$(date '+%Y-%m-%d %H:%M:%S %Z')
  current_cpu=$(read_cpu)
  read -r prev_total prev_active <<< "$prev_cpu"
  read -r total active <<< "$current_cpu"
  delta_total=$((total - prev_total))
  delta_active=$((active - prev_active))
  cpu=$(awk -v a="$delta_active" -v t="$delta_total" 'BEGIN { if (t) printf "%.1f", 100 * a / t; else print "0.0" }')
  prev_cpu=$current_cpu

  echo "Linux System Monitor — $now (refresh: ${INTERVAL}s)"
  printf '=%.0s' {1..68}; echo
  printf '\nCPU usage:     %s%%\n' "$cpu"
  printf '\nMemory usage:\n'
  free -h | sed 's/^/  /'
  printf '\nDisk usage:\n'
  df -h -x tmpfs -x devtmpfs --output=source,size,used,avail,pcent,target | head -12 | sed 's/^/  /'
  printf '\nTop running processes (by CPU):\n'
  ps -eo pid,user,comm,%cpu,%mem --sort=-%cpu | head -8 | sed 's/^/  /'
  printf '\nNetwork statistics (total bytes since boot):\n'
  read_network | sed 's/^/  /'
  printf '\nTemperature:\n'
  read_temperature | sed 's/^/  /'
  printf '\nPress Ctrl+C to stop.\n'
done
