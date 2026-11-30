/* HEARTLAB landing atlas: the 51 jurisdictions of the loaded dataset as a tile map, one square per state in roughly
   its geographic place. Each tile is coloured by the chosen variable (the 1998 CHD death rate or one of the four risk
   factors) on one sequential scale from the lowest to the highest state. Hovering or focusing a tile reads out that
   state's observed values; clicking it opens the simulator from that state. Everything shown is observed data from
   /api/states; no model estimate appears here. */
(function () {
  /* Tile positions [column, row] on a 12 x 8 grid. The empty cells are left free on purpose: the plate sets the
     description (rows 6-7, columns 0-3), the variable switch (row 0) and the readout (rows 5-7, columns 10-11) in them. */
  const GRID = {
    AK: [0, 0], ME: [11, 0],
    WI: [6, 1], VT: [10, 1], NH: [11, 1],
    WA: [1, 2], ID: [2, 2], MT: [3, 2], ND: [4, 2], MN: [5, 2], IL: [6, 2], MI: [7, 2], NY: [9, 2], MA: [10, 2],
    OR: [1, 3], NV: [2, 3], WY: [3, 3], SD: [4, 3], IA: [5, 3], IN: [6, 3], OH: [7, 3], PA: [8, 3], NJ: [9, 3], CT: [10, 3], RI: [11, 3],
    CA: [1, 4], UT: [2, 4], CO: [3, 4], NE: [4, 4], MO: [5, 4], KY: [6, 4], WV: [7, 4], VA: [8, 4], MD: [9, 4], DE: [10, 4],
    HI: [0, 5], AZ: [2, 5], NM: [3, 5], KS: [4, 5], AR: [5, 5], TN: [6, 5], NC: [7, 5], SC: [8, 5], DC: [9, 5],
    OK: [4, 6], LA: [5, 6], MS: [6, 6], AL: [7, 6], GA: [8, 6],
    TX: [4, 7], FL: [9, 7],
  };
  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)");

  function mount(o) {
    const { grid, chips, legend, readout, states, metrics, onPick, fmt } = o;
    const byCode = Object.fromEntries(states.map((s) => [s.state, s]));
    const placed = Object.keys(GRID).filter((c) => byCode[c]);
    let metric = metrics[0].key, hot = null;

    /* tiles: one button per placed state, in reading order so Tab and the arrow keys move sensibly */
    const order = placed.sort((a, b) => GRID[a][1] - GRID[b][1] || GRID[a][0] - GRID[b][0]);
    grid.insertAdjacentHTML("beforeend", order.map((c, i) => {
      const [x, y] = GRID[c];
      return `<button type="button" class="tile" data-code="${c}" style="--x:${x};--y:${y};--i:${i}" tabindex="${i === 0 ? 0 : -1}"><span>${c}</span></button>`;
    }).join(""));
    const tiles = Object.fromEntries([...grid.querySelectorAll(".tile")].map((t) => [t.dataset.code, t]));

    chips.innerHTML = metrics.map((m) => `<button type="button" class="chip" data-key="${m.key}" aria-pressed="${m.key === metric}">${m.label}</button>`).join("");

    const ext = (k) => { const v = states.map((s) => s[k]); return [Math.min(...v), Math.max(...v)]; };
    const median = (k) => { const v = states.map((s) => s[k]).sort((a, b) => a - b), n = v.length; return n % 2 ? v[(n - 1) / 2] : (v[n / 2 - 1] + v[n / 2]) / 2; };
    const M = (k) => metrics.find((m) => m.key === k);
    const share = (k, x) => { const [lo, hi] = ext(k); return hi > lo ? (x - lo) / (hi - lo) : 0.5; };

    function paint() {
      const m = M(metric), [lo, hi] = ext(metric);
      order.forEach((c) => {
        const s = byCode[c], t = share(metric, s[metric]), tile = tiles[c];
        tile.style.setProperty("--t", t.toFixed(3));
        tile.classList.toggle("dark", t > 0.62);
        tile.setAttribute("aria-label", `${s.state_name}: ${m.label.toLowerCase()} ${fmt(s[metric], 1)}${m.unit === "%" ? "%" : ` ${m.unit}`} in 1998. Open the simulator from ${s.state_name}.`);
      });
      chips.querySelectorAll(".chip").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.key === metric)));
      const lowS = states.reduce((a, s) => (s[metric] < a[metric] ? s : a)), highS = states.reduce((a, s) => (s[metric] > a[metric] ? s : a));
      legend.innerHTML = `<span class="lg-cap">${m.long}, 1998</span>
        <span class="lg-end">${fmt(lo, 1)}${m.unit === "%" ? "%" : ""}<small>${lowS.state_name}</small></span>
        <span class="lg-scale"><i></i><b id="lgMark"></b></span>
        <span class="lg-end hi">${fmt(hi, 1)}${m.unit === "%" ? "%" : ""}<small>${highS.state_name}</small></span>`;
      read();
    }

    function bar(k, x) {
      const p = (v) => `${(share(k, v) * 100).toFixed(1)}%`;
      return `<span class="rb-track"><i class="rb-med" style="left:${p(median(k))}"></i><b style="left:${p(x)}"></b></span>`;
    }

    function read() {
      const mark = legend.querySelector("#lgMark");
      if (!hot) {
        mark.style.opacity = 0;
        readout.classList.remove("on");
        readout.innerHTML = `<p class="rd-idle">Point at a state to read its 1998 figures.</p>`;
        return;
      }
      const s = byCode[hot];
      mark.style.opacity = 1; mark.style.left = `${(share(metric, s[metric]) * 100).toFixed(1)}%`;
      readout.classList.add("on");
      readout.innerHTML = `<h2 class="rd-name">${s.state_name}</h2>
        <dl class="rd-list">${metrics.map((m) => `<div class="${m.key === metric ? "cur" : ""}"><dt>${m.label}</dt>
          <dd>${fmt(s[m.key], 1)}${m.unit === "%" ? "%" : ""}</dd>${bar(m.key, s[m.key])}</div>`).join("")}</dl>
        <p class="rd-go">Click to start here</p>`;
    }

    function setHot(c) {
      if (hot === c) return;
      if (hot) tiles[hot].classList.remove("hot");
      hot = c;
      if (hot) tiles[hot].classList.add("hot");
      grid.classList.toggle("has-hot", !!hot);
      read();
    }

    let off = 0;
    grid.addEventListener("pointerover", (e) => {
      const t = e.target.closest(".tile");
      clearTimeout(off);
      if (t) setHot(t.dataset.code);
      else if (!grid.contains(document.activeElement) || !document.activeElement.closest(".tile")) off = setTimeout(() => setHot(null), 140);
    });
    grid.addEventListener("pointerleave", () => { clearTimeout(off); if (!document.activeElement?.closest?.(".tile")) setHot(null); });
    grid.addEventListener("focusin", (e) => { const t = e.target.closest(".tile"); if (t) setHot(t.dataset.code); });
    grid.addEventListener("focusout", (e) => { if (!grid.contains(e.relatedTarget)) setHot(null); });
    grid.addEventListener("click", (e) => { const t = e.target.closest(".tile"); if (t) onPick(t.dataset.code); });

    /* arrow keys move to the nearest tile in that direction (a roving tab stop: the map is one Tab stop) */
    grid.addEventListener("keydown", (e) => {
      const d = { ArrowRight: [1, 0], ArrowLeft: [-1, 0], ArrowDown: [0, 1], ArrowUp: [0, -1] }[e.key];
      const cur = e.target.closest(".tile"); if (!d || !cur) return;
      e.preventDefault();
      const [x, y] = GRID[cur.dataset.code];
      let best = null, bd = Infinity;
      order.forEach((c) => {
        const [cx, cy] = GRID[c], dx = cx - x, dy = cy - y;
        if (dx * d[0] + dy * d[1] <= 0) return;                         // must lie ahead
        const dist = Math.abs(dx * d[0] + dy * d[1]) + 2 * Math.abs(dx * d[1] + dy * d[0]);
        if (dist < bd) { bd = dist; best = c; }
      });
      if (!best) return;
      cur.tabIndex = -1; tiles[best].tabIndex = 0; tiles[best].focus();
    });

    chips.addEventListener("click", (e) => { const b = e.target.closest(".chip"); if (b) { metric = b.dataset.key; paint(); } });

    paint();
    if (!reduce.matches) grid.classList.add("arriving");
    return { set(k) { metric = k; paint(); } };
  }

  window.Atlas = { mount };
})();
