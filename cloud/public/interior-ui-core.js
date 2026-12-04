/* Shared read-only view-model: Room / Home / House use one measurement policy.
   No DOM, network, global credentials, geometry mutation, or compatibility shim. */
(function (root) {
  "use strict";
  const isPoint = p => Array.isArray(p) && p.length >= 2 &&
    Number.isFinite(p[0]) && Number.isFinite(p[1]);
  const length = (a, b) => Math.hypot(b[0] - a[0], b[1] - a[1]);
  const cm = n => Number(n.toFixed(1)).toLocaleString("zh-CN", {maximumFractionDigits: 1});
  const metres = n => (n / 100).toFixed(2) + " m";
  function perimeterSegments(outline, walls = []) {
    let rows = [];
    // WallGraph exterior segments are authoritative; no room partitions.
    if (Array.isArray(walls) && walls.some(w => w.kind === "exterior")) {
      rows = walls.filter(w => w.kind === "exterior" && isPoint(w.start_cm) && isPoint(w.end_cm))
        .map(w => ({id: String(w.id), a: w.start_cm, b: w.end_cm,
          length_cm: Number.isFinite(w.length_cm) ? w.length_cm : length(w.start_cm, w.end_cm),
          curve: w.curve || null, mid: w.mid_cm || null}));
    } else if (Array.isArray(outline)) {
      const coords = outline.filter(isPoint);
      if (coords.length > 2 && length(coords[0], coords[coords.length - 1]) < 0.01)
        coords.pop();
      const twiceArea=coords.reduce((sum,p,i)=>{const q=coords[(i+1)%coords.length];return sum+p[0]*q[1]-q[0]*p[1];},0);
      rows = coords.length > 2 && Math.abs(twiceArea)>1
        ? coords.map((p, i) => ({id: "outer_" + i, a: p, b: coords[(i + 1) % coords.length],
          length_cm: length(p, coords[(i + 1) % coords.length]), curve: null}))
        : [];
    }
    return rows.filter(s => Number.isFinite(s.length_cm) && s.length_cm >= 10);
  }
  function perimeterLabels(outline, walls, project, opts = {}) {
    if (typeof project !== "function") return [];
    const segments = perimeterSegments(outline, walls);
    if (!segments.length) return [];
    const points = Array.isArray(outline) && outline.length > 2 && outline.every(isPoint)
      ? outline : segments.flatMap(s => [s.a, s.b]);
    const center = [points.reduce((a, p) => a + p[0], 0) / points.length,
      points.reduce((a, p) => a + p[1], 0) / points.length];
    const offset = opts.offsetPx ?? 22;
    const minPixels = opts.minPixels ?? 21;
    return segments.map(s => {
      const a = project(s.a), b = project(s.b), c = project(center);
      if (!Array.isArray(a) || !Array.isArray(b)) return null;
      const dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy);
      if (d < minPixels && (!s.curve || !isPoint(s.mid))) return null;
      let nx = d ? -dy / d : 0, ny = d ? dx / d : 0;
      let mid = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
      if (s.curve && isPoint(s.mid)) {
        mid = project(s.mid);
        if (!Array.isArray(mid) || mid.length!==2) return null;
        const away=[mid[0]-c[0],mid[1]-c[1]],dist=Math.hypot(...away);
        if(dist>1){nx=away[0]/dist;ny=away[1]/dist;}
      } else if ((mid[0] - c[0]) * nx + (mid[1] - c[1]) * ny < 0) {
        nx = -nx; ny = -ny;
      }
      const p = [mid[0] + nx * offset, mid[1] + ny * offset];
      const text = s.curve?.radius_cm != null
        ? "R " + metres(s.curve.radius_cm) + " · " + metres(s.length_cm)
        : s.curve?.radius_x_cm != null && s.curve?.radius_y_cm != null
          ? "Rx " + metres(s.curve.radius_x_cm) +
            " Ry " + metres(s.curve.radius_y_cm) + " · " + metres(s.length_cm)
          : metres(s.length_cm);
      return {id: s.id, text, mid, pos: p,
        from: [a, b],
        line: [[a[0] + nx * offset, a[1] + ny * offset],
               [b[0] + nx * offset, b[1] + ny * offset]],
        labelSource: s.curve ? "analytic-curve" : "wall-length"};
    }).filter(Boolean);
  }
  function itemKey(room, id) {
    return String(room || "") + "|" + String(id);
  }
  function toggleItem(currentKey, nextKey) {
    return currentKey === nextKey ? "" : nextKey;
  }
  function itemSize(item) {
    const value = item?.measured_bbox_cm || item?.dimensions_cm;
    if (value && typeof value === "object") {
      const w = Number(value.width_cm ?? value.width), d = Number(value.depth_cm ?? value.depth);
      if (w > 0 && d > 0 && Number.isFinite(w) && Number.isFinite(d))
        return {width_cm: w, depth_cm: d, source: "measured"};
    }
    const extent = item?.extent_xy_cm;
    if (Array.isArray(extent) && extent.length >= 2 &&
      extent.every(v => Number.isFinite(Number(v)) && Number(v) > 0))
      return {width_cm: Number(extent[0]), depth_cm: Number(extent[1]), source: "footprint"};
    return null; // unknown dimensions: no invented defaults
  }
  function drawCanvasCallouts(ctx, projection, outline, walls, selectedItem, {
    background = "#fffcf6", ink = "#354f41",
  } = {}) {
    const labels = perimeterLabels(outline, walls, p => projection.pos(p), {offsetPx: 18, minPixels: 20});
    ctx.save();
    ctx.textAlign = "center";
    ctx.font = "11px system-ui";
    const placed = [];
    // On narrow viewports preserve the real walls but defer overlapping
    // labels until zoomed in; dimensions must remain legible.
    for (const entry of labels.sort((a,b)=>
      Math.hypot(...[b.from[1][0]-b.from[0][0],b.from[1][1]-b.from[0][1]])-
      Math.hypot(...[a.from[1][0]-a.from[0][0],a.from[1][1]-a.from[0][1]]))) {
      const tw = ctx.measureText(entry.text).width + 10;
      const box = {l:entry.pos[0]-tw/2,r:entry.pos[0]+tw/2,
                   t:entry.pos[1]-10,b:entry.pos[1]+8};
      if (placed.some(p=>p.l<box.r+5&&p.r+5>box.l&&p.t<box.b+5&&p.b+5>box.t))continue;
      placed.push(box);
      ctx.strokeStyle = "#6d7d74"; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(...entry.line[0]); ctx.lineTo(...entry.line[1]); ctx.stroke();
      ctx.fillStyle = background;
      ctx.fillRect(box.l,box.t,tw,18);
      ctx.fillStyle = ink; ctx.fillText(entry.text, ...entry.pos);
    }
    const segments=perimeterSegments(outline,walls);
    if(segments.length) {
      const points=segments.flatMap(s=>[s.a,s.b]);
      const xs=points.map(p=>p[0]), ys=points.map(p=>p[1]);
      const xmin=Math.min(...xs),xmax=Math.max(...xs),
            ymin=Math.min(...ys),ymax=Math.max(...ys);
      const lower=projection.pos([(xmin+xmax)/2,ymin]);
      const side=projection.pos([xmin,(ymin+ymax)/2]);
      const totals=[{text:metres(xmax-xmin),x:lower[0],y:Math.min(projection.h-6,lower[1]+38)},
                    {text:metres(ymax-ymin),x:Math.max(35,side[0]-36),y:side[1]}];
      for(const t of totals){
        const tw=ctx.measureText(t.text).width+8;
        ctx.fillStyle=background;ctx.fillRect(t.x-tw/2,t.y-12,tw,17);
        ctx.fillStyle=ink;ctx.fillText(t.text,t.x,t.y);
      }
    }
    if (selectedItem?.position_cm) {
      const size = itemSize(selectedItem);
      if (size) {
        const center = projection.pos(selectedItem.position_cm);
        const txt = (size.source === "footprint" ? "占用 " : "") +
          cm(size.width_cm) + " × " + cm(size.depth_cm) + " cm";
        const tw = ctx.measureText(txt).width + 17;
        const bx = Math.max(7, Math.min(projection.w - tw - 7, center[0] + 16));
        const by = Math.max(20, Math.min(projection.h - 14, center[1] - 20));
        ctx.strokeStyle = ink; ctx.beginPath(); ctx.moveTo(...center);
        ctx.lineTo(bx, by + 3); ctx.stroke();
        ctx.fillStyle = background; ctx.fillRect(bx, by - 12, tw, 20);
        ctx.strokeRect(bx, by - 12, tw, 20); ctx.fillStyle = ink;
        ctx.fillText(txt, bx + tw / 2, by + 2);
      }
    }
    ctx.restore();
    return labels.length;
  }
  root.InteriorUiCore = Object.freeze({
    perimeterSegments, perimeterLabels, itemKey, toggleItem, itemSize,
    drawCanvasCallouts,
  });
})(globalThis);
