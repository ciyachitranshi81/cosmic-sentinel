(() => {
  const old = document.getElementById("anomaly-status");
  old.style.display = "none";
  const COLORS = { NORMAL: "#A78BFA", WARNING: "#FBBF24", ANOMALY: "#FB5C6C" };
  const ANGLES = { CPU: -135, Memory: -45, Upload: 135, Download: 45 };
  const RING = 40;

  const style = document.createElement("style");
  style.textContent = `
    .radar-wrap{display:flex;flex-wrap:wrap;gap:24px}
    .radar-wrap svg{flex:1 1 300px;max-width:380px}
    .radar-log{flex:1 1 240px;list-style:none;padding:0;max-height:320px;overflow:auto}
    .radar-log li{border-left:3px solid;padding:6px 10px;margin-bottom:8px}
    .planet{transition:transform .8s}`;
  document.head.appendChild(style);

  const planets = Object.keys(ANGLES).map(n => `
    <g class="planet" id="p-${n}">
      <circle r="10" fill="#6b6880"/>
      <text y="28" text-anchor="middle" fill="#e8e6f5" font-size="12">${n}</text>
    </g>`).join("");

  const box = document.createElement("div");
  box.className = "radar-wrap";
  box.innerHTML = `
    <p id="radar-note" style="width:100%">Radar warming up...</p>
    <svg viewBox="-170 -170 340 340">
      <circle r="${RING * 2}" fill="none" stroke="#FBBF24" stroke-dasharray="4 6"/>
      <circle r="${RING * 3}" fill="none" stroke="#FB5C6C" stroke-dasharray="4 6"/>
      <circle r="14" fill="#7C3AED"/>
      ${planets}
    </svg>
    <ul class="radar-log" id="radar-log"></ul>`;
  old.after(box);

  const note = document.getElementById("radar-note");
  const log = document.getElementById("radar-log");
  const last = {};

  async function poll() {
    try {
      const res = await fetch("/api/detection");
      if (!res.ok) throw new Error(res.status);
      const results = Object.values(await res.json());

      results.forEach(r => {
        const p = document.getElementById("p-" + r.metric);
        const d = Math.max(28, Math.min(Math.abs(r.z_score || 0), 3.6) * RING);
        const a = ANGLES[r.metric] * Math.PI / 180;
        p.style.transform = `translate(${d * Math.cos(a)}px, ${d * Math.sin(a)}px)`;
        p.querySelector("circle").setAttribute("fill", COLORS[r.status] || "#6b6880");

        if ((r.status === "WARNING" || r.status === "ANOMALY") && last[r.metric] !== r.status) {
          const li = document.createElement("li");
          li.style.borderColor = COLORS[r.status];
          li.textContent = `${new Date().toLocaleTimeString()}  ${r.metric} ${r.status} (z = ${r.z_score})`;
          log.prepend(li);
          if (log.children.length > 20) log.lastElementChild.remove();
        }
        last[r.metric] = r.status;
      });

      note.textContent = results.some(r => r.z_score === null)
        ? "Learning your baseline..."
        : "Inner ring = warning, outer ring = anomaly.";
    } catch (e) {
      note.textContent = "Cannot reach the detection API.";
    }
    setTimeout(poll, 1000);
  }
  poll();
})();
