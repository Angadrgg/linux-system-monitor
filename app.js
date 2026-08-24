const el = id => document.getElementById(id);
const bytes = n => n < 1024 ** 2 ? `${Math.round(n / 1024)} KB` : `${(n / 1024 ** 3).toFixed(1)} GB`;
const row = (a, b) => `<div class="row"><span>${a}</span><b>${b}</b></div>`;

async function refresh() {
  try {
    const s = await fetch('/api/stats').then(r => r.json());
    el('cpu').textContent = `${s.cpu}%`;
    el('cpu-bar').style.width = `${s.cpu}%`;
    const mem = Math.round(s.memory.used / s.memory.total * 100);
    el('memory').textContent = `${mem}%`;
    el('memory-detail').textContent = `${bytes(s.memory.used)} of ${bytes(s.memory.total)}`;
    el('memory-bar').style.width = `${mem}%`;
    const temps = s.temperatures;
    el('temperature').textContent = temps.length ? `${temps[0].celsius}°C` : '—';
    el('temperature-detail').textContent = temps.length ? temps.map(t => t.label).join(', ') : 'Sensor unavailable';
    el('disks').innerHTML = s.disks.map(d => row(d.mount, `${Math.round(d.used / d.total * 100)}% · ${bytes(d.used)} / ${bytes(d.total)}`)).join('') || '<p>No disks found.</p>';
    el('network').innerHTML = s.network.map(n => row(n.interface, `↓ ${bytes(n.received)}  ↑ ${bytes(n.sent)}`)).join('');
    el('processes').innerHTML = s.processes.map(p => row(`${p.name} <small>PID ${p.pid}</small>`, `${p.cpu_ticks} ticks`)).join('');
    el('updated').textContent = `Updated ${s.updated} · every 2 seconds`;
  } catch { el('updated').textContent = 'Could not reach local server'; }
}
refresh(); setInterval(refresh, 2000);
