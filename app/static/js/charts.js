/* Tiny dependency-free SVG line chart.
   cfg: { labels, ticks[], yMax, yTicks[], series[{values,color,width,dash}],
          bands[{hi,lo,color}], shadeFrom, vline{index,text}, marker{index,text} }
   null values leave gaps. Re-renders on resize. */
function lineChart(el, cfg) {
  el._cfg = cfg;
  if (!el._ro) { el._ro = new ResizeObserver(() => drawChart(el)); el._ro.observe(el); }
  drawChart(el);
}

function drawChart(el) {
  const c = el._cfg, W = el.clientWidth;
  if (!W) return;
  const H = +el.dataset.height || 300, m = { l: 44, r: 16, t: 30, b: 30 };
  const n = c.labels.length, iw = W - m.l - m.r, ih = H - m.t - m.b;
  const X = i => m.l + iw * i / (n - 1), Y = v => m.t + ih * (1 - v / c.yMax);
  const line = vals => {
    let d = "", pen = false;
    vals.forEach((v, i) => {
      if (v == null) { pen = false; return; }
      d += (pen ? "L" : "M") + X(i).toFixed(1) + "," + Y(v).toFixed(1); pen = true;
    });
    return d;
  };
  const band = (hi, lo) => {
    const idx = hi.map((v, i) => v == null ? -1 : i).filter(i => i >= 0);
    const up = idx.map(i => X(i).toFixed(1) + "," + Y(hi[i]).toFixed(1));
    const dn = idx.slice().reverse().map(i => X(i).toFixed(1) + "," + Y(lo[i]).toFixed(1));
    return up.concat(dn).join(" ");
  };

  let s = `<svg width="${W}" height="${H}" role="img" aria-label="Line chart">`;
  c.yTicks.forEach(t => {
    s += `<line class="grid" x1="${m.l}" x2="${W - m.r}" y1="${Y(t)}" y2="${Y(t)}"/>` +
         `<text class="tick" x="${m.l - 10}" y="${Y(t) + 4}" text-anchor="end">${t}</text>`;
  });
  if (c.shadeFrom != null)
    s += `<rect class="shade" x="${X(c.shadeFrom)}" y="${m.t}" width="${W - m.r - X(c.shadeFrom)}" height="${ih}"/>`;
  (c.bands || []).forEach(b => s += `<polygon points="${band(b.hi, b.lo)}" fill="${b.color}"/>`);
  (c.series || []).forEach(se => {
    s += `<path d="${line(se.values)}" fill="none" stroke="${se.color}" stroke-width="${se.width || 2}"` +
         `${se.dash ? ` stroke-dasharray="${se.dash}"` : ""} stroke-linejoin="round" stroke-linecap="round"/>`;
  });
  c.ticks.forEach((i, k) => {
    const anchor = i === 0 ? "start" : i === n - 1 ? "end" : "middle";
    s += `<text class="tick" x="${X(i)}" y="${H - 8}" text-anchor="${anchor}">${c.labels[i]}</text>`;
  });
  if (c.vline) {
    const x = X(c.vline.index);
    s += `<line class="vline" x1="${x}" x2="${x}" y1="${m.t - 6}" y2="${H - m.b}"/>` +
         `<text class="vl-txt" x="${x + 6}" y="${m.t - 12}">${c.vline.text}</text>`;
  }
  if (c.marker) {
    const i = c.marker.index, x = X(i), w = c.marker.text.length * 7 + 20;
    const bx = Math.min(Math.max(x - w / 2, m.l), W - m.r - w);
    const v = c.series[c.series.length - 1].values[i];
    s += `<rect class="mk-box" x="${bx}" y="2" width="${w}" height="22" rx="4"/>` +
         `<text class="mk-txt" x="${bx + 10}" y="17">${c.marker.text}</text>` +
         `<circle cx="${x}" cy="${Y(v)}" r="4" fill="#fff" stroke="#2F6FBE" stroke-width="2"/>`;
  }
  el.innerHTML = s + "</svg>";
}
