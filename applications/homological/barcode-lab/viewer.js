"use strict";

const $ = id => document.getElementById(id);

const episodes = {
  grid: {
    kicker: "01 / Cubical filtration · 15 sites on a 13 × 10 grid · ℝ²",
    title: "When does a gap become a hole?",
    intro: "Each grid square enters when its center reaches a site’s disk. Switch to “Horn moves” to see the 181 equal-grade free pairs glow in rose while the emerald spine holds every one of the 16 H₀ and H₁ bars fixed.",
    lesson: "Peel 362 cells without moving a single bar",
    conclusion: "Of 567 cubical cells (vertices, edges and squares), TopoSpine deletes 181 equal-grade free-face/coface pairs—63.8% of the complex—leaving a 205-cell emerald spine. Drag the “Peel pairs” slider in Horn moves mode to watch the rose cells vanish pair by pair while gaps A, B and C never budge.",
    credit: "Local cubical calibration (15 synthetic sites on a 13 × 10 lattice), cross-checked against GUDHI CubicalComplex over 𝔽₂ before and after all 181 equal-grade Horn moves.",
    unit: "grid", digits: 3, start: 1.55, moment: "Show gaps A & B (1.55)", names: ["13 × 10 Cubical Grid"],
    keys: ["grid"], next: "transit", link: "02 · Transit gaps →",
    legend: "Dots are the 15 sites. Top mini-rows show all 13 H₀ bars; clickable rows A, B and C trace the three enclosed H₁ gaps in amber. Try “Horn moves” + “Peel pairs” to watch the 181 reductions in color."
  },
  transit: {
    kicker: "02 / San Francisco · 513 stop records · ℝ²",
    title: "How far is the nearest stop?",
    intro: "Grow a disk around every stop. A gap becomes a hole when the disks surround it. Compare adding one hypothetical stop (which destroys the gap) against Horn-move reduction (which strips redundant cells in rose while keeping the gap intact).",
    lesson: "A hole in the map, not necessarily a service failure",
    conclusion: "The longest-lived loop in this window surrounds part of Golden Gate Park. At 350 m there is one enclosed gap. Place a hypothetical stop at its deepest point and the loop disappears. Switch to “Horn moves” instead: 80 equal-grade pairs turn rose and vanish in the emerald spine, yet the park loop and all 598 intervals survive untouched.",
    credit: `San Francisco Municipal Railway, via the <a href="https://www.bts.gov/national-transit-map">USDOT / BTS National Transit Map</a>, 23 Sep 2026. Subset and local projection by TopoSpine, <a href="https://creativecommons.org/licenses/by/3.0/us/">CC BY 3.0 US</a>. Two records share a location; 512 distinct sites. Inspired by <a href="https://arxiv.org/abs/2611.33659">Ferracina et al.</a> No schedule filtering. Stops beyond the cutout are omitted.`,
    unit: "m", digits: 1, start: 350, moment: "Compare at 350 m", names: ["Golden Gate Park · east"],
    keys: ["stops"], next: "shapes", link: "03 · Cup product I →",
    legend: "North up · Dots are stops. Teal disks show coverage; amber traces the selected loop. Hover or tap near a stop for its name. Switch to “Horn moves” to color removed equal-grade triangles and edges in rose."
  },
  shapes: {
    kicker: "03 / Cup product I · 240 points per shape · ℝ³",
    title: "Two loops and a cavity. A torus?",
    intro: "Look at the two clouds at radius 0.70. They have identical Betti counts β = (1, 2, 1): one component, two loops and one cavity. Now multiply the two independent H¹ classes with the 𝔽₂ cup product.",
    lesson: "What Betti numbers and barcodes leave out",
    conclusion: "Across 0.60–0.80 both shapes have β = (1, 2, 1) with no bar endpoints inside the window. Restricting two independent degree-one cocycles from 0.80 to 0.60 yields a nonzero cross-product a ∪ b ≠ 0 only on the torus. On the sphere with two rings, the entire 2 × 2 cup matrix is zero.",
    credit: `Synthetic Euclidean alpha experiment with Gaussian noise (σ = 0.012, seed 17). The sphere has rings attached at opposite poles before jitter. <a href="https://arxiv.org/html/2507.11151">Ivshina, Anikeeva &amp; Zhou</a> use intrinsic distances and a common attachment point. We test the product directly on 𝔽₂ cochains across one interval.`,
    unit: "units", digits: 3, start: .7, moment: "Test window (0.70)", names: ["Torus", "Sphere + two rings"],
    keys: ["torus", "rings"], next: "selfcup", link: "04 · Cup product II →",
    legend: "Drag either cloud to rotate both. Pick an H₁ loop or the H₂ shell below either shape. Switch to “Horn moves” to compare the emerald spine against rose removed pairs (806 pairs removed on the sphere + rings)."
  },
  selfcup: {
    kicker: "04 / Cup product II · Non-orientable surfaces · ℝ⁴ → 3D view",
    title: "Same barcode, same a ∪ b. Now check the diagonal.",
    intro: "The Klein bottle (embedded in ℝ⁴ so it never self-intersects) has almost the exact same 𝔽₂ barcode as the torus, and even a ∪ b ≠ 0! Yet its 𝔽₂ cup-product matrix detects a nonzero self-cup b ∪ b ≠ 0—a signature of non-orientability.",
    lesson: "Self-cup squares detect non-orientability over 𝔽₂",
    conclusion: "Over 𝔽₂, both the torus and Klein bottle have β = (1, 2, 1) across 0.60–0.80, and both satisfy a ∪ b ≠ 0. The diagonal breaks the tie: on the orientable torus a ∪ a = b ∪ b = 0, while on the Klein bottle b ∪ b ≠ 0 (first Stiefel–Whitney class w₁ ≠ 0). Toggle below to see the projective plane ℝP² vs. S² ∨ S¹: both have β = (1, 1, 1) on 0.48–0.65, separated by the 1 × 1 self-cup [1] vs. [0]!",
    credit: "Klein bottle (240 points) and Veronese ℝP² (180 points) are filtered by exact Euclidean 4D alpha complexes in ℝ⁴ (GUDHI + TopoSpine CohomologyF2) and perspective-projected to 3D for interactive rotation. Torus (240 pts) and S² ∨ S¹ (180 pts) live in ℝ³. Horn moves strip 68% of the Klein bottle’s 12,637 cells and 62% of ℝP²’s 8,603 cells with zero barcode change.",
    unit: "units", digits: 3, start: .7, moment: "Test window", names: ["Klein bottle (ℝ⁴)", "Torus (ℝ³)"],
    keys: ["klein", "torus"], next: "cosmos", link: "05 · Cosmic voids →",
    legend: "Drag to rotate. Toggle “Switch to ℝP² vs. S² ∨ S¹” to test a second self-cup pair (β = 1, 1, 1). In “Horn moves” mode, watch 4,297 rose pairs peel off the Klein bottle while the emerald spine preserves all intervals."
  },
  cosmos: {
    kicker: "05 / Sloan Digital Sky Survey · 909 spectra · ℝ³",
    title: "When does empty space acquire a boundary?",
    intro: "Each dot is a galaxy in redshift space. As the scale grows, triangles close around a pocket of empty space. Its H₂ bar stops when the shell bounds a filled chain of tetrahedra.",
    lesson: "A boundary you can turn around",
    conclusion: "Try “Isolate shell” and drag, then switch to “Horn moves” to see 4,122 equal-grade pairs (8,244 simplices!) turn rose across the survey patch while every single one of the 2,547 intervals survives on the 14,325-cell emerald spine. These are features of one sample, not a catalog of confirmed cosmic voids.",
    credit: `<a href="https://sdss.org/dr18/">SDSS DR18</a> SpecObj, RA 175°–190°, Dec 0°–15°, redshift 0.050–0.065. Comoving distances in a flat Ωₘ = 0.3 model with H₀ = 70 km/s/Mpc. Inspired by <a href="https://arxiv.org/abs/2409.01905">Aggarwal et al.</a> We use alpha rather than Rips, and a different survey sample. <a href="https://sdss.org/collaboration/citing-sdss/">SDSS acknowledgments</a>.`,
    unit: "Mpc", digits: 3, start: null, moment: "Inside selected shell", names: ["SDSS · DR18"],
    keys: ["sky"], next: "chairs", link: "06 · Open vs. bridged →",
    legend: "Drag to rotate. Amber triangles form a selected H₂ representative; coral marks its final tetrahedron. Six longest finite shells dying by 16 Mpc whose death balls fit inside the cutout."
  },
  chairs: {
    kicker: "06 / 3D shape topology · 119 vs. 130 points · ℝ³",
    title: "One vertical slat splits one loop into two",
    intro: "Compare two 3D chair point clouds: an open rectangular backrest on the left, and the same chair bridged by a single center slat on the right. Watch the long backrest H₁ bar fracture into two half-width bars.",
    lesson: "Topological defect detection in 3D geometry",
    conclusion: "On the open chair, one dominant H₁ bar spans [0.169, 0.984)—nearly five times longer than the tiny seat-grid loops. Adding one center slat cuts its death radius in half, creating two equal bars [0.167, 0.519) and [0.169, 0.510). Switch to “Horn moves”: 66–67% of all simplices across the solid seat and legs turn rose and collapse away, leaving an emerald wireframe spine with identical barcodes.",
    credit: `Paired synthetic 3D chair clouds (seed 42, jitter σ = 0.018), motivated by topology-aware 3D generation (<a href="https://arxiv.org/html/2505.09140">Guan et al., TopoDiT-3D</a>). Exact Euclidean alpha filtrations verified against GUDHI over 𝔽₂.`,
    unit: "units", digits: 3, start: .40, moment: "Compare at 0.40", names: ["Open-back chair", "Bridged-back chair"],
    keys: ["chair_open", "chair_bridge"], next: "glass", link: "07 · Silica rings →",
    legend: "Drag either chair to rotate both. Click H₁ A on the open chair (one huge backrest loop) vs. H₁ A & B on the bridged chair (two side-by-side half-loops). Toggle “Horn moves” to see the solid seat shed 66% of its cells in rose."
  },
  glass: {
    kicker: "07 / Materials science · 102 atoms (46 Si, 56 O) · ℝ³",
    title: "Finding medium-range rings in disordered silica",
    intro: "Amorphous glass lacks crystal periodicity, yet its tetrahedral Si–O bonds still organize into characteristic medium-range rings. Click any H₁ row to isolate a single atomic ring in amber.",
    lesson: "Medium-range order hidden inside disorder",
    conclusion: "Even with thermal disorder (σ = 0.14), six prominent H₁ rings persist from ~0.42 to ~1.08 units—the signature of 6-membered Si–O tetrahedral rings in a cristobalite/silica network. Switch to “Horn moves” to see 412 local equal-grade pairs (35% of the complex) highlight in rose while the emerald spine preserves every single atomic ring.",
    credit: `Disordered tetrahedral Si–O network (46 silicon + 56 oxygen sites, seed 31), inspired by <a href="https://doi.org/10.1073/pnas.1520877113">Hiraoka et al., PNAS 2016</a> (unweighted Euclidean alpha filtration; the PNAS study uses weighted atomic radii on molecular dynamics trajectories).`,
    unit: "units", digits: 3, start: .74, moment: "Inside atomic rings (0.74)", names: ["Disordered Si–O network"],
    keys: ["glass"], next: "grid", link: "01 · Cubical grid →",
    legend: "Drag to rotate. Larger bright dots are silicon (Si); smaller teal dots are oxygen (O). Click rows H₁ A–F to highlight six individual atomic rings in amber. Toggle “Horn moves” to view the rose/emerald Horn reduction."
  }
};

let episode, panels, radius, end, yaw, pitch, playing = false, previous = 0, fresh = true, animation;
let hornMode = "full"; // "full" | "diff" | "spine"
let peelSteps = 0;

const isGrid = () => episode === episodes.grid;
const isMap = () => episode === episodes.transit;
const isSky = () => episode === episodes.cosmos;
const is2D = () => isGrid() || isMap();
const fmt = v => v.toFixed(episode.digits);
const mid = f => (f.b + f.d) / 2;
const dim = k => ["H₀", "H₁", "H₂"][k];
const selected = p => p.data.features[p.index];
const active = f => radius >= f.b && radius < f.d;

function currentKeysAndNames() {
  if (isMap() && $("stop").checked) {
    return { keys: ["extra"], names: ["Golden Gate Park · +1 stop"] };
  }
  if (episode === episodes.selfcup && $("pairToggle").checked) {
    return { keys: ["rp2", "s2s1"], names: ["Projective plane ℝP² (ℝ⁴)", "Sphere ∨ ring · S² ∨ S¹ (ℝ³)"] };
  }
  return { keys: episode.keys, names: episode.names };
}

function makePanel(data, name) {
  const node = $("panel").content.firstElementChild.cloneNode(true);
  $("plots").append(node);
  const find = selector => node.querySelector(selector);
  const canvas = find("canvas");
  const bounds = data.kind === "cubical"
    ? [[0, data.nx - 1], [0, data.ny - 1]]
    : data.points[0].map((_, i) => {
        const row = data.points.map(p => p[i]);
        return [Math.min(...row), Math.max(...row)];
      });
  const center = bounds.map(([a, b]) => (a + b) / 2);
  const extent = data.kind === "cubical"
    ? Math.hypot(data.nx, data.ny) / 2
    : Math.max(...data.points.map(p => Math.hypot(...p.map((v, i) => v - center[i]))));
  const p = { node, data, canvas, center, extent, bounds, index: 0, buttons: [], h0Rows: [], find };

  const countLabel = data.kind === "cubical"
    ? `${data.points.length} sites · ${data.nx}×${data.ny} grid`
    : isMap()
      ? `${data.points.length} records`
      : data.ambient_dim
        ? `${data.points.length} pts · ℝ${data.ambient_dim === 4 ? "⁴" : "³"} alpha`
        : `${data.points.length} points`;
  find(".caption strong").textContent = name;
  find(".caption span").textContent = countLabel;
  find(".axis span:last-child").textContent = `r · ${end} ${episode.unit}`;
  canvas.setAttribute("aria-label", `${name}: ${isGrid() ? "cubical grid filtration" : isMap() ? "coverage map" : "3D alpha complex"}`);

  const barsEl = find(".bars");
  // On the 2D cubical grid, also render all 13 H0 intervals as compact rows above the 3 clickable H1 rows!
  if (data.kind === "cubical") {
    const h0 = data.bars.filter(([k]) => k === 0);
    h0.forEach(([_, b, d], i) => {
      const row = document.createElement("div");
      row.className = "bar h0-mini";
      const dEnd = d === null ? end : Math.min(d, end);
      row.innerHTML = `<span class="key">${i === 0 ? "H₀" : ""}</span><span class="track"><i style="left:${100 * b / end}%;width:${Math.max(.5, 100 * (dEnd - b) / end)}%"><em></em></i></span>`;
      barsEl.append(row);
      p.h0Rows.push({ el: row, b, d: d === null ? Infinity : d });
    });
  }

  for (const [i, f] of data.features.entries()) {
    const btn = document.createElement("button");
    btn.className = "bar";
    const label = `${dim(f.k)} ${String.fromCharCode(65 + i)}`;
    btn.title = `${name} · ${label}: [${fmt(f.b)}, ${fmt(f.d)}) ${episode.unit}`;
    btn.setAttribute("aria-label", btn.title);
    btn.innerHTML = `<span class="key">${label}</span><span class="track"><i style="left:${100 * f.b / end}%;width:${100 * (f.d - f.b) / end}%"><em></em></i></span>`;
    btn.onclick = () => {
      p.index = i;
      if (episode === episodes.shapes || episode === episodes.selfcup) {
        for (const other of panels) other.index = Math.min(i, other.data.features.length - 1);
      }
      seek(mid(f));
    };
    barsEl.append(btn);
    p.buttons.push(btn);
  }

  let drag;
  canvas.onpointerdown = e => {
    if (isMap()) return identify(p, e);
    if (isGrid()) return;
    drag = [e.clientX, e.clientY];
    canvas.setPointerCapture(e.pointerId);
  };
  canvas.onpointermove = e => {
    if (isMap()) return identify(p, e);
    if (!drag) return;
    yaw += (e.clientX - drag[0]) * .012;
    pitch += (e.clientY - drag[1]) * .012;
    drag = [e.clientX, e.clientY];
    for (const other of panels) draw(other);
  };
  canvas.onlostpointercapture = () => { drag = null; };
  canvas.onpointerleave = () => { if (isMap()) find(".hud").textContent = p.hint; };
  return p;
}

function identify(p, e) {
  const rect = p.canvas.getBoundingClientRect();
  let nearest = 15, hit = -1;
  p.screen.forEach(([x, y], i) => {
    const d = Math.hypot(x - e.clientX + rect.left, y - e.clientY + rect.top);
    if (d < nearest) { nearest = d; hit = i; }
  });
  p.find(".hud").textContent = hit < 0 ? p.hint : p.data.labels[hit];
}

function drawGrid(p, ctx, w, h) {
  const { data } = p;
  const f = selected(p);
  const padL = 36, padR = 18, padT = 18, padB = 30;
  const step = Math.min((w - padL - padR) / data.nx, (h - padT - padB) / data.ny);
  const gridW = step * data.nx, gridH = step * data.ny;
  const ox = (w - gridW) / 2 + 8, oy = padT + (h - padT - padB - gridH) / 2;
  const gx = x => ox + (x / 2) * step;
  const gy = y => oy + gridH - (y / 2) * step;

  // Frame & subtle coordinate ticks
  ctx.strokeStyle = "rgba(175,208,214,.25)";
  ctx.lineWidth = 1;
  ctx.strokeRect(ox, oy, gridW, gridH);
  ctx.fillStyle = "rgba(175,208,214,.7)";
  ctx.font = "11px ui-monospace,monospace";
  ctx.textAlign = "center";
  for (let x = 0; x < data.nx; x += 3) {
    ctx.fillText(String(x), ox + (x + .5) * step, oy + gridH + 15);
  }
  ctx.textAlign = "right";
  for (let y = 0; y < data.ny; y += 3) {
    ctx.fillText(String(y), ox - 7, oy + gridH - (y + .5) * step + 4);
  }

  let activeKept = 0, activeRemoved = 0, peeledNow = 0;
  for (const [x, y, t, keep, stepNum] of data.cells) {
    if (t > radius) continue;
    if (hornMode === "spine" && !keep) { peeledNow++; continue; }
    if (hornMode === "diff" && !keep && stepNum > 0 && stepNum <= peelSteps) {
      peeledNow++;
      continue;
    }
    if (keep) activeKept++; else activeRemoved++;

    const dimCell = (x % 2) + (y % 2);
    const cx = gx(x), cy = gy(y);
    const isRemoved = !keep && hornMode === "diff";
    const isSpine = keep && hornMode !== "full";

    if (dimCell === 2) {
      ctx.fillStyle = isRemoved
        ? "rgba(244,114,182,.26)"
        : isSpine
          ? "rgba(52,211,153,.24)"
          : "rgba(97,221,204,.22)";
      ctx.fillRect(cx - step / 2, cy - step / 2, step, step);
    } else if (dimCell === 1) {
      ctx.beginPath();
      const dx = (x % 2) * (step / 2), dy = (y % 2) * (step / 2);
      ctx.moveTo(cx - dx, cy - dy);
      ctx.lineTo(cx + dx, cy + dy);
      ctx.strokeStyle = isRemoved
        ? "rgba(244,114,182,.82)"
        : isSpine
          ? "rgba(52,211,153,.92)"
          : "rgba(118,220,212,.68)";
      ctx.lineWidth = isSpine ? 2.1 : isRemoved ? 1.55 : 1.15;
      ctx.stroke();
    } else {
      ctx.beginPath();
      ctx.arc(cx, cy, isSpine ? 2.3 : 1.6, 0, 2 * Math.PI);
      ctx.fillStyle = isRemoved ? "#f472b6" : isSpine ? "#34d399" : "#76dcd4";
      ctx.fill();
    }
  }

  // Selected H1 cubical cycle in amber (or killing square in coral right after death)
  if (radius < f.d) {
    let shown = 0;
    for (const [ex, ey] of f.cycle) {
      const key = `${ex},${ey}`;
      if (radius < f.b && p.cellTimes.get(key) > radius) continue;
      const cx = gx(ex), cy = gy(ey);
      const dx = (ex % 2) * (step / 2), dy = (ey % 2) * (step / 2);
      ctx.beginPath();
      ctx.moveTo(cx - dx, cy - dy);
      ctx.lineTo(cx + dx, cy + dy);
      ctx.strokeStyle = active(f) ? "#ffc463" : "rgba(255,196,99,.52)";
      ctx.lineWidth = 3.2;
      ctx.stroke();
      shown++;
    }
    const totalAtR = activeKept + activeRemoved + peeledNow;
    const pctAtR = totalAtR ? (100 * (totalAtR - activeKept) / totalAtR).toFixed(1) : "0.0";
    p.hint = hornMode === "diff"
      ? `At r: ${totalAtR} → ${activeKept} emerald (−${pctAtR}%) · ${activeRemoved} rose${peeledNow ? ` · ${peeledNow} peeled` : ""}`
      : hornMode === "spine"
        ? `Horn spine at r: ${activeKept}/${totalAtR} emerald cells (−${pctAtR}%) · 16 bars exact`
        : `${totalAtR} active cells · ${shown}/${f.cycle.length} cycle edges (${active(f) ? "closed" : "forming"})`;
  } else {
    const recent = radius - f.d < end * .06;
    if (recent && f.killer) {
      const [kx, ky] = f.killer;
      const cx = gx(kx), cy = gy(ky);
      ctx.fillStyle = "rgba(255,132,109,.45)";
      ctx.strokeStyle = "#ff846d";
      ctx.lineWidth = 2.2;
      ctx.fillRect(cx - step / 2, cy - step / 2, step, step);
      ctx.strokeRect(cx - step / 2, cy - step / 2, step, step);
    }
    const totalAtR = activeKept + activeRemoved + peeledNow;
    const pctAtR = totalAtR ? (100 * (totalAtR - activeKept) / totalAtR).toFixed(1) : "0.0";
    p.hint = hornMode === "diff"
      ? `At r: ${totalAtR} → ${activeKept} emerald (−${pctAtR}%) · ${activeRemoved} rose${peeledNow ? ` · ${peeledNow} peeled` : ""}`
      : hornMode === "spine"
        ? `Horn spine at r: ${activeKept}/${totalAtR} emerald cells (−${pctAtR}%) · 16 bars exact`
        : recent ? "Gap filled by killing square" : `Selected gap has filled · ${totalAtR} active cells`;
  }

  // Input sites
  for (const [sx, sy] of data.points) {
    const px = ox + (sx + .5) * step, py = oy + gridH - (sy + .5) * step;
    ctx.beginPath();
    ctx.arc(px, py, 3.8, 0, 2 * Math.PI);
    ctx.fillStyle = "#f8fffd";
    ctx.strokeStyle = "#0a1c2a";
    ctx.lineWidth = 1.4;
    ctx.fill();
    ctx.stroke();
  }

  // Gap labels A, B, C when alive
  ctx.font = "700 14px ui-monospace,monospace";
  ctx.textAlign = "center";
  data.features.forEach((feat, i) => {
    if (!active(feat)) return;
    const [gxC, gyC] = feat.center;
    const px = ox + (gxC + .5) * step, py = oy + gridH - (gyC + .5) * step + 5;
    ctx.fillStyle = i === p.index ? "#ffc463" : "#ffffff";
    ctx.fillText("ABC"[i], px, py);
  });

  p.find(".hud").textContent = p.hint;
}

function draw(p) {
  const { canvas, data } = p, ctx = canvas.getContext("2d");
  const w = canvas.clientWidth, h = canvas.clientHeight, ratio = Math.min(2, window.devicePixelRatio || 1);
  if (!w || !h) return;
  if (canvas.width !== Math.round(w * ratio) || canvas.height !== Math.round(h * ratio)) {
    canvas.width = Math.round(w * ratio);
    canvas.height = Math.round(h * ratio);
  }
  ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
  ctx.clearRect(0, 0, w, h);

  if (data.kind === "cubical") {
    drawGrid(p, ctx, w, h);
    return;
  }

  const f = selected(p), zoom = isSky() && $("zoom").checked;
  const center = zoom ? f.center : p.center;
  const extent = zoom
    ? Math.max(...f.cycle.flat().map(i => Math.hypot(...data.points[i].map((v, k) => v - center[k]))))
    : p.extent;
  const scale = isMap()
    ? Math.min(...p.bounds.map(([a, b], i) => ((i ? h : w) - 28) / (b - a)))
    : .46 * Math.min(w, h) / extent;
  const ca = Math.cos(yaw), sa = Math.sin(yaw), cb = Math.cos(pitch), sb = Math.sin(pitch);

  function project(point) {
    const x = point[0] - center[0], y = point[1] - center[1], z = (point[2] || 0) - (center[2] || 0);
    if (isMap()) return [w / 2 + x * scale, h / 2 - y * scale, 0];
    const u = ca * x - sa * y, v = sa * x + ca * y;
    return [w / 2 + u * scale, h / 2 - (v * sb + z * cb) * scale, (v * cb - z * sb) / extent];
  }

  const pts = p.screen = data.points.map(project);
  const dot = (v, r) => { ctx.moveTo(v[0] + r, v[1]); ctx.arc(v[0], v[1], r, 0, 2 * Math.PI); };
  function path(ids) {
    ctx.moveTo(pts[ids[0]][0], pts[ids[0]][1]);
    for (let i = 1; i < ids.length; i++) ctx.lineTo(pts[ids[i]][0], pts[ids[i]][1]);
    if (ids.length > 2) ctx.closePath();
  }

  if (isMap()) {
    ctx.fillStyle = "#173f4d";
    ctx.beginPath(); for (const pt of pts) dot(pt, radius * scale); ctx.fill();
    ctx.strokeStyle = "#65c9c42b"; ctx.lineWidth = .75; ctx.stroke();
  }

  const local = zoom ? data.points.map(v => Math.hypot(...v.map((x, k) => x - center[k])) < 1.4 * extent) : null;

  // Count active triangles (and softly tint removed ones in rose during diff mode)
  let keptTris = 0, removedTris = 0;
  if (hornMode === "diff") {
    ctx.beginPath();
    for (const [t, keep, a, b, c] of data.triangles) {
      if (t > radius) break;
      if (local && !(local[a] && local[b] && local[c])) continue;
      if (keep) { keptTris++; continue; }
      ctx.moveTo(pts[a][0], pts[a][1]);
      ctx.lineTo(pts[b][0], pts[b][1]);
      ctx.lineTo(pts[c][0], pts[c][1]);
      ctx.closePath();
      removedTris++;
    }
    ctx.fillStyle = isSky() ? "rgba(244,114,182,.09)" : isMap() ? "rgba(244,114,182,.26)" : "rgba(244,114,182,.15)";
    ctx.fill();
  } else if (hornMode === "spine") {
    for (const [t, keep, a, b, c] of data.triangles) {
      if (t > radius) break;
      if (local && !(local[a] && local[b] && local[c])) continue;
      if (keep) keptTris++; else removedTris++;
    }
  }

  // Edges: split by Horn-move survival when in diff or spine mode
  let keptEdges = 0, removedEdges = 0;
  if (hornMode === "full") {
    ctx.beginPath();
    for (const [t, , a, b] of data.edges) {
      if (t > radius) break;
      if (local && !(local[a] && local[b])) continue;
      ctx.moveTo(pts[a][0], pts[a][1]);
      ctx.lineTo(pts[b][0], pts[b][1]);
      keptEdges++;
    }
    ctx.strokeStyle = isMap() ? "#76dcd46b" : isSky() ? "#95c5dd26" : "#65ded962";
    ctx.lineWidth = .85;
    ctx.stroke();
  } else {
    // 1. Removed edges in rose-magenta (diff mode only; still counted in spine mode)
    if (hornMode === "diff") {
      ctx.beginPath();
      for (const [t, keep, a, b] of data.edges) {
        if (t > radius) break;
        if (keep) continue;
        if (local && !(local[a] && local[b])) continue;
        ctx.moveTo(pts[a][0], pts[a][1]);
        ctx.lineTo(pts[b][0], pts[b][1]);
        removedEdges++;
      }
      ctx.strokeStyle = isSky() ? "rgba(244,114,182,.42)" : "rgba(244,114,182,.82)";
      ctx.lineWidth = isMap() ? 1.55 : 1.15;
      ctx.stroke();
    } else {
      for (const [t, keep, a, b] of data.edges) {
        if (t > radius) break;
        if (keep) continue;
        if (local && !(local[a] && local[b])) continue;
        removedEdges++;
      }
    }
    // 2. Surviving Horn spine edges in crisp emerald green
    ctx.beginPath();
    for (const [t, keep, a, b] of data.edges) {
      if (t > radius) break;
      if (!keep) continue;
      if (local && !(local[a] && local[b])) continue;
      ctx.moveTo(pts[a][0], pts[a][1]);
      ctx.lineTo(pts[b][0], pts[b][1]);
      keptEdges++;
    }
    ctx.strokeStyle = isMap() ? "rgba(52,211,153,.88)" : isSky() ? "rgba(52,211,153,.42)" : "rgba(52,211,153,.82)";
    ctx.lineWidth = hornMode === "spine" ? 1.45 : 1.25;
    ctx.stroke();
  }

  // Vertices (distinct sizes for Si vs O on silica glass!)
  for (const [i, pt] of pts.entries()) {
    if (local && !local[i]) continue;
    const isSi = data.species && data.species[i] === 0;
    const isO = data.species && data.species[i] === 1;
    const rDot = isMap() ? 1.85 : isSky() && !zoom ? 1.2 : isSi ? 3.2 : isO ? 2.0 : 2.25;
    ctx.beginPath();
    dot(pt, rDot);
    const alpha = Math.max(.35, Math.min(1, .64 + .34 * pt[2]));
    ctx.fillStyle = isMap()
      ? "#dbfff6"
      : isSi
        ? `rgba(226,248,255,${alpha})`
        : isO
          ? `rgba(126,226,216,${alpha})`
          : `rgba(173,241,242,${alpha})`;
    ctx.fill();
  }

  if (isMap() && $("stop").checked) {
    ctx.beginPath(); dot(pts.at(-1), 6); ctx.fillStyle = "#fc8c78"; ctx.fill();
  }

  // Selected cycle representative (amber) & killing simplex (coral)
  if (radius < f.d) {
    let shown = 0;
    for (const simplex of f.cycle) {
      if (radius < f.b && p.times.get(simplex.join(",")) > radius) continue;
      ctx.beginPath(); path(simplex);
      if (f.k === 2) { ctx.fillStyle = active(f) ? "#ffc46350" : "#ffc46317"; ctx.fill(); }
      ctx.strokeStyle = active(f) ? "#ffc463" : "#ffc46370";
      ctx.lineWidth = f.k === 1 ? 3.1 : 1.25;
      ctx.stroke();
      shown++;
    }
    const totET = keptEdges + removedEdges + keptTris + removedTris;
    const keptET = keptEdges + keptTris;
    const pctET = totET ? (100 * (totET - keptET) / totET).toFixed(1) : "0.0";
    p.hint = hornMode === "diff"
      ? `At r: ${totET.toLocaleString()} → ${keptET.toLocaleString()} spine (−${pctET}%) · rose: ${removedEdges.toLocaleString()}e, ${removedTris.toLocaleString()}f`
      : hornMode === "spine"
        ? `Horn spine at r: ${keptET.toLocaleString()}/${totET.toLocaleString()} edges+faces (−${pctET}%) · barcode exact`
        : `${shown}/${f.cycle.length} ${f.k === 1 ? "edges" : "triangles"} · ${active(f) ? "closed representative" : "forming"}`;
    if (f.center && active(f)) {
      const c = project(f.center); ctx.beginPath(); dot(c, 4); ctx.fillStyle = "#ffc463"; ctx.fill();
    }
  } else {
    const recent = radius - f.d < end * .045;
    if (recent) {
      const s = f.killer;
      ctx.beginPath(); path(s); if (s.length === 4) path([s[0], s[2], s[1], s[3]]);
      ctx.fillStyle = "#ff846d69"; ctx.strokeStyle = "#ff846d"; ctx.lineWidth = 2; ctx.fill(); ctx.stroke();
    }
    const totET = keptEdges + removedEdges + keptTris + removedTris;
    const keptET = keptEdges + keptTris;
    const pctET = totET ? (100 * (totET - keptET) / totET).toFixed(1) : "0.0";
    p.hint = hornMode === "diff"
      ? `At r: ${totET.toLocaleString()} → ${keptET.toLocaleString()} spine (−${pctET}%) · rose: ${removedEdges.toLocaleString()}e, ${removedTris.toLocaleString()}f`
      : hornMode === "spine"
        ? `Horn spine at r: ${keptET.toLocaleString()}/${totET.toLocaleString()} edges+faces (−${pctET}%) · barcode exact`
        : recent ? `Filling completed · ${f.k === 1 ? "triangle" : "tetrahedron"}` : "Selected class has died";
  }

  if (isMap()) {
    ctx.fillStyle = "#fff"; ctx.font = "12px system-ui";
    ctx.fillText("N ↑", 12, 16); ctx.fillText("500 m", 12, h - 13); ctx.fillRect(12, h - 8, 500 * scale, 2);
  }
  p.find(".hud").textContent = p.hint;
}

function cupBadge(data) {
  if (!data.cup) return "";
  const m = data.cup;
  const n = m.length;
  const [lo, hi] = data.cup_window || [.6, .8];
  const anyNonzero = m.some(row => row.some(v => v !== 0));
  const selfCup = m.some((row, i) => row[i] !== 0);
  const cls = selfCup ? "cup-box selfcup" : anyNonzero ? "cup-box nonzero" : "cup-box";
  const cells = m.flatMap((row, r) => row.map((v, c) =>
    `<span class="${v ? (r === c ? "diag" : "one") : ""}">${v}</span>`
  )).join("");
  const verdict = n === 1
    ? (selfCup ? "<strong>a ∪ a ≠ 0</strong> · nonzero self-cup (non-orientable, cup-length 2)"
               : "<strong>a ∪ a = 0</strong> · product vanishes (cup-length 1)")
    : selfCup
      ? "<strong>b ∪ b ≠ 0</strong> &amp; a ∪ b ≠ 0 · diagonal self-cup detects non-orientability"
      : anyNonzero
        ? "<strong>a ∪ b ≠ 0</strong> · self-cups 0 (orientable, cup-length 2)"
        : "<strong>All H¹ products vanish</strong> · cup-length 1";
  return `<div class="${cls}"><div class="cup-mat" style="grid-template-columns:repeat(${n},1fr)" aria-label="F2 cup product matrix">${cells}</div><div><div class="cup-tag">𝔽₂ CUP · ${hi.toFixed(2)} → ${lo.toFixed(2)}</div>${verdict}</div></div>`;
}

function render() {
  $("radius").value = radius;
  $("value").textContent = `${fmt(radius)} ${episode.unit}`;
  for (const p of panels) {
    const f = selected(p), data = p.data;
    const beta = [0, 0, 0];
    for (const [k, b, d] of data.bars) if (b <= radius && (d === null || d > radius)) beta[k]++;
    p.find(".counters").innerHTML = ["Components", "Loops", "Cavities"].slice(0, is2D() ? 2 : 3)
      .map((name, k) => `<span>${name} · ${dim(k)}<b>${beta[k]}</b></span>`).join("");
    p.find(".chart").style.setProperty("--progress", radius / end);
    p.h0Rows.forEach(row => {
      const span = Math.min(row.d, end) - row.b;
      const fill = span > 0 ? Math.max(0, Math.min(1, (radius - row.b) / span)) : (radius >= row.b ? 1 : 0);
      row.el.querySelector("em").style.width = `${100 * fill}%`;
      row.el.dataset.phase = radius < row.b ? "future" : radius < row.d ? "live" : "dead";
    });
    p.buttons.forEach((button, i) => {
      const bar = data.features[i];
      button.setAttribute("aria-pressed", i === p.index);
      button.dataset.phase = radius < bar.b ? "future" : active(bar) ? "live" : "dead";
      button.querySelector("em").style.width = `${100 * Math.max(0, Math.min(1, (radius - bar.b) / (bar.d - bar.b)))}%`;
    });
    const phase = radius < f.b ? "Not born" : active(f) ? "Alive" : "Died";
    p.find(".status").innerHTML = `<b>${phase} · ${dim(f.k)} ${String.fromCharCode(65 + p.index)}</b> &nbsp; [${fmt(f.b)}, ${fmt(f.d)}) ${episode.unit}<br>Lifetime ${fmt(f.d - f.b)} ${episode.unit}${cupBadge(data)}`;
    draw(p);
  }
}

function setHornMode(mode) {
  hornMode = mode;
  for (const btn of document.querySelectorAll("#hornMode button")) {
    btn.setAttribute("aria-pressed", btn.dataset.mode === mode);
  }
  $("colorKey").hidden = mode === "full";
  $("peelOption").hidden = !(isGrid() && mode === "diff");
  if (mode !== "diff") {
    peelSteps = 0;
    $("peel").value = 0;
    $("peelOut").textContent = "0/181";
  }
  render();
}

function pause() {
  cancelAnimationFrame(animation);
  playing = false;
  $("play").textContent = radius >= end ? "Replay" : fresh ? "Play sweep" : "Resume";
}
function seek(v) {
  radius = v; fresh = false; pause(); render();
}
function frame(t) {
  if (!playing) return;
  const dt = Math.min((t - previous) / 1000, .1) * Number($("rate").value);
  previous = t;
  radius = Math.min(end, radius + dt * end / (isSky() ? 32 : 22));
  if (!is2D() && $("spin").checked) yaw += dt * .28;
  render();
  if (radius >= end) pause(); else animation = requestAnimationFrame(frame);
}

function setup(mode = false) {
  const keepRadius = mode === true;
  const keepPair = mode === "pair";
  const id = location.hash.slice(1);
  episode = Object.hasOwn(episodes, id) ? episodes[id] : episodes.grid;
  for (const a of document.querySelectorAll("nav a")) {
    if (episodes[a.hash.slice(1)] === episode) a.setAttribute("aria-current", "page");
    else a.removeAttribute("aria-current");
  }
  for (const key of ["kicker", "title", "intro", "lesson", "conclusion", "legend", "moment"]) {
    $(key).textContent = episode[key];
  }
  $("credit").innerHTML = episode.credit;
  $("next").href = "#" + episode.next;
  $("next").textContent = episode.link;

  $("stopOption").hidden = !isMap();
  $("pairOption").hidden = episode !== episodes.selfcup;
  $("spinOption").hidden = is2D();
  $("zoomOption").hidden = !isSky();

  if (!keepRadius && !keepPair) {
    $("stop").checked = false;
    $("zoom").checked = false;
    $("pairToggle").checked = false;
    hornMode = isGrid() ? "diff" : "full";
    peelSteps = 0;
    $("peel").value = 0;
    $("peelOut").textContent = "0/181";
    yaw = .35;
    pitch = .58;
  }

  const { keys, names } = currentKeysAndNames();
  end = scenes[keys[0]].end;
  $("radius").max = end;
  $("plots").replaceChildren();
  $("plots").className = keys.length > 1 ? "dual rotate" : is2D() ? "" : "rotate";
  panels = keys.map((key, i) => makePanel(scenes[key], names[i]));

  for (const p of panels) {
    if (p.data.kind === "cubical") {
      p.cellTimes = new Map();
      for (const [x, y, t] of p.data.cells) p.cellTimes.set(`${x},${y}`, t);
    } else {
      p.times = new Map();
      for (const rows of [p.data.edges, p.data.triangles]) {
        for (const [t, , ...ids] of rows) p.times.set(ids.join(","), t);
      }
    }
  }

  if (episode === episodes.selfcup) {
    const startVal = $("pairToggle").checked ? .56 : .70;
    $("moment").textContent = $("pairToggle").checked ? "Test window (0.56)" : "Test window (0.70)";
    if (!keepRadius) radius = startVal;
  } else if (!keepRadius) {
    radius = episode.start ?? mid(selected(panels[0]));
  }
  radius = Math.min(radius, end);

  $("results").textContent = panels.map(({ data: d }, i) => {
    const pct = (100 * (d.count - d.kept) / d.count).toFixed(1);
    return `${names[i]}: ${d.count.toLocaleString()} → ${d.kept.toLocaleString()} cells (${d.pairs.toLocaleString()} Horn pairs, −${pct}%).`;
  }).join(" ") + ` Same ${panels.reduce((n, p) => n + p.data.bars.length, 0).toLocaleString()} intervals across the displayed window. Toggle Full complex · Horn moves · Horn spine above to compare.`;

  $("hornStats").innerHTML = panels.length === 1
    ? (() => {
        const d = panels[0].data;
        const pct = (100 * (d.count - d.kept) / d.count).toFixed(1);
        return `Cells processed: ${d.count.toLocaleString()} → <strong>${d.kept.toLocaleString()}</strong> (<em>−${pct}%</em> · ${d.pairs.toLocaleString()} Horn pairs)`;
      })()
    : panels.map(({ data: d }, i) => {
        const pct = (100 * (d.count - d.kept) / d.count).toFixed(1);
        const shortName = names[i].split(/[·(]/)[0].trim();
        return `${shortName}: ${d.count.toLocaleString()}→<strong>${d.kept.toLocaleString()}</strong> (<em>−${pct}%</em>)`;
      }).join(" &nbsp;|&nbsp; ");

  for (const btn of document.querySelectorAll("#hornMode button")) {
    btn.setAttribute("aria-pressed", btn.dataset.mode === hornMode);
  }
  $("colorKey").hidden = hornMode === "full";
  $("peelOption").hidden = !(isGrid() && hornMode === "diff");

  fresh = !keepRadius;
  pause();
  render();
}

$("play").onclick = () => {
  if (playing) return pause();
  if (fresh || radius >= end) radius = 0;
  fresh = false; playing = true; $("play").textContent = "Pause";
  previous = performance.now(); animation = requestAnimationFrame(frame);
};
$("reset").onclick = () => { seek(0); fresh = true; pause(); };
$("radius").oninput = e => seek(Number(e.target.value));
$("moment").onclick = () => {
  if (episode === episodes.selfcup) return seek($("pairToggle").checked ? .56 : .70);
  seek(episode.start ?? mid(selected(panels[0])));
};
$("stop").onchange = () => setup(true);
$("pairToggle").onchange = () => setup("pair");
$("zoom").onchange = render;
$("peel").oninput = e => {
  peelSteps = Number(e.target.value);
  $("peelOut").textContent = `${peelSteps}/181`;
  render();
};
for (const btn of document.querySelectorAll("#hornMode button")) {
  btn.onclick = () => setHornMode(btn.dataset.mode);
}

window.addEventListener("resize", () => panels.forEach(draw));
window.addEventListener("hashchange", () => {
  if (location.hash === "#method") return;
  setup(); window.scrollTo(0, 0);
});
document.querySelector('a[href="#method"]').onclick = e => {
  e.preventDefault(); $("method").open = true; $("method").scrollIntoView();
};
setup();
