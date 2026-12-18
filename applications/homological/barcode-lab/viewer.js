"use strict";

const $ = id => document.getElementById(id);
const episodes = {
  transit: {
    kicker: "01 / San Francisco · 513 stop records · ℝ²",
    title: "How far is the nearest stop?",
    intro: "Grow a disk around every stop. A gap becomes a hole when the disks surround it. How much farther must they grow to reach the last uncovered point?",
    lesson: "A hole in the map, not necessarily a service failure",
    conclusion: "The longest-lived loop in this window surrounds part of Golden Gate Park. At 350 m there is one enclosed gap. Place a hypothetical stop at its deepest point and try again. These are straight-line distances, not walking times, ridership or a siting recommendation.",
    credit: `San Francisco Municipal Railway, via the <a href="https://www.bts.gov/national-transit-map">USDOT / BTS National Transit Map</a>, 23 Sep 2026. Subset and local projection by TopoSpine, <a href="https://creativecommons.org/licenses/by/3.0/us/">CC BY 3.0 US</a>. Two records share a location; 512 distinct sites. Inspired by <a href="https://arxiv.org/abs/2611.33659">Ferracina et al.</a> No schedule filtering. Stops beyond the cutout are omitted.`,
    unit:"m", digits:1, start:350, moment:"Compare at 350 m", names:["Golden Gate Park · east"],
    keys:["stops"], next:"shapes", link:"02 · Two shapes →",
    legend:"North up · Dots are stops. Teal disks show coverage; amber traces the selected loop. Hover or tap near a stop for its name. The six rows rank loops by lifetime within the sweep."
  },
  shapes: {
    kicker: "02 / Synthetic experiment · 240 points per shape · ℝ³",
    title: "Two loops and a cavity. A torus?",
    intro: "Look at the two clouds at radius 0.70. They have the same counts of components, loops and cavities. Now ask whether two independent loop coordinates multiply to a nonzero class.",
    lesson:"What the counts leave out",
    conclusion:"The bar endpoints differ. But across 0.60–0.80 both shapes have two loops and one cavity. Restricting two independent degree-one cocycles from 0.80 to 0.60 gives a nonzero cup product only on the torus. On the sphere with rings all four basis products vanish.",
    credit:`Synthetic Euclidean alpha experiment with Gaussian noise. The sphere has rings attached at opposite poles before jitter. <a href="https://arxiv.org/html/2507.11151">Ivshina, Anikeeva &amp; Zhou</a> use intrinsic distances and a common attachment point. We test the product across one interval; we do not compute a complete persistent cup-length diagram.`,
    unit:"units", digits:3, start:.7, moment:"Compare at 0.70", names:["Torus","Sphere + two rings"],
    keys:["torus","rings"],next:"cosmos",link:"03 · Cosmic voids →",
    legend:"Drag a cloud to rotate both. Pick an H₁ loop or the H₂ shell below either shape. The three selected bars span the test window. The cup product is a separate calculation across that window."
  },
  cosmos: {
    kicker:"03 / Sloan Digital Sky Survey · 909 spectra · ℝ³",
    title:"When does empty space acquire a boundary?",
    intro:"Each dot is a galaxy in redshift space. As the scale grows, triangles close around a pocket of empty space. Its H₂ bar stops when the shell bounds a filled chain of tetrahedra.",
    lesson:"A boundary you can turn around",
    conclusion:"Try “Isolate shell” and drag. Each row selects a different closed surface. The final tetrahedron completes a filling; it need not fill the entire cavity by itself. These are features of one sample, not a catalog of confirmed cosmic voids.",
    credit:`<a href="https://sdss.org/dr18/">SDSS DR18</a> SpecObj, RA 175°–190°, Dec 0°–15°, redshift 0.050–0.065. Comoving distances in a flat Ωₘ = 0.3 model with H₀ = 70 km/s/Mpc. Inspired by <a href="https://arxiv.org/abs/2409.01905">Aggarwal et al.</a> We use alpha rather than Rips, and a different survey sample. Boundary checks on the final empty balls do not correct for selection effects, masks or peculiar velocities. <a href="https://sdss.org/collaboration/citing-sdss/">SDSS acknowledgments</a>.`,
    unit:"Mpc", digits:3, start:null, moment:"Inside selected shell", names:["SDSS · DR18"],
    keys:["sky"],next:"transit",link:"01 · Transit gaps →",
    legend:"Drag to rotate. Amber triangles form a selected H₂ representative; coral marks its final tetrahedron. Six longest finite shells dying by 16 Mpc whose death balls fit inside the cutout. Counters include all classes."
  }
};

let episode, panels, radius, end, yaw, pitch, playing=false, previous=0, fresh=true, animation;
const isMap = () => episode === episodes.transit;
const isSky = () => episode === episodes.cosmos;
const fmt = v => v.toFixed(episode.digits);
const mid = f => (f.b+f.d)/2;
const dim = k => ["H₀","H₁","H₂"][k];
const selected = p => p.data.features[p.index];
const active = f => radius>=f.b && radius<f.d;

function makePanel(data, name) {
  const node = $("panel").content.firstElementChild.cloneNode(true);
  $("plots").append(node);
  const find = selector => node.querySelector(selector);
  const canvas = find("canvas");
  const bounds = data.points[0].map((_,i)=>{
    const row = data.points.map(p=>p[i]);
    return [Math.min(...row), Math.max(...row)];
  });
  const center = bounds.map(([a,b])=>(a+b)/2);
  const extent = Math.max(...data.points.map(p=>Math.hypot(...p.map((v,i)=>v-center[i]))));
  const p = {node, data, canvas, center, extent, bounds, index:0, buttons:[], find};
  find(".caption strong").textContent=name;
  find(".caption span").textContent=`${data.points.length} ${isMap()?"records":"points"}`;
  find(".axis span:last-child").textContent=`r · ${end} ${episode.unit}`;
  canvas.setAttribute("aria-label",`${name}: ${isMap()?"coverage map":"3D alpha complex"}`);
  for(const [i,f] of data.features.entries()){
    const btn=document.createElement("button");
    btn.className="bar";
    const label=`${dim(f.k)} ${String.fromCharCode(65+i)}`;
    btn.title=`${name} · ${label}: [${fmt(f.b)}, ${fmt(f.d)}) ${episode.unit}`;
    btn.setAttribute("aria-label",btn.title);
    btn.innerHTML=`<span class="key">${label}</span><span class="track"><i style="left:${100*f.b/end}%;width:${100*(f.d-f.b)/end}%"><em></em></i></span>`;
    btn.onclick=()=>{
      p.index=i;
      if(episode===episodes.shapes) for(const other of panels) other.index=i;
      seek(mid(f));
    };
    find(".bars").append(btn);
    p.buttons.push(btn);
  }
  let drag;
  canvas.onpointerdown=e=>{
    if(isMap())return identify(p,e);
    drag=[e.clientX,e.clientY];
    canvas.setPointerCapture(e.pointerId);
  };
  canvas.onpointermove=e=>{
    if(isMap())return identify(p,e);
    if(!drag)return;
    yaw+=(e.clientX-drag[0])*.012;
    pitch+=(e.clientY-drag[1])*.012;
    drag=[e.clientX,e.clientY];
    for(const other of panels) draw(other);
  };
  canvas.onlostpointercapture=()=>{drag=null};
  canvas.onpointerleave=()=>{if(isMap())find(".hud").textContent=p.hint};
  return p;
}

function identify(p,e){
  const rect=p.canvas.getBoundingClientRect();
  let nearest=15, hit=-1;
  p.screen.forEach(([x,y],i)=>{
    const d=Math.hypot(x-e.clientX+rect.left,y-e.clientY+rect.top);
    if(d<nearest){nearest=d;hit=i}
  });
  p.find(".hud").textContent=hit<0?p.hint:p.data.labels[hit];
}

function draw(p){
  const {canvas,data}=p, ctx=canvas.getContext("2d");
  const w=canvas.clientWidth,h=canvas.clientHeight, ratio=Math.min(2,window.devicePixelRatio||1);
  if(!w||!h)return;
  if(canvas.width!==Math.round(w*ratio)||canvas.height!==Math.round(h*ratio)){
    canvas.width=Math.round(w*ratio); canvas.height=Math.round(h*ratio);
  }
  ctx.setTransform(ratio,0,0,ratio,0,0);
  ctx.clearRect(0,0,w,h);
  const f=selected(p), zoom=isSky()&&$("zoom").checked, reduced=$("spine").checked;
  const center=zoom?f.center:p.center;
  const extent=zoom?Math.max(...f.cycle.flat().map(i=>Math.hypot(...data.points[i].map((v,k)=>v-center[k])))):p.extent;
  const scale=isMap()?Math.min(...p.bounds.map(([a,b],i)=>((i?h:w)-28)/(b-a))):.46*Math.min(w,h)/extent;
  const ca=Math.cos(yaw),sa=Math.sin(yaw),cb=Math.cos(pitch),sb=Math.sin(pitch);
  function project(point){
    const x=point[0]-center[0], y=point[1]-center[1], z=(point[2]||0)-(center[2]||0);
    if(isMap())return [w/2+x*scale,h/2-y*scale,0];
    const u=ca*x-sa*y, v=sa*x+ca*y;
    return [w/2+u*scale,h/2-(v*sb+z*cb)*scale,(v*cb-z*sb)/extent];
  }
  const pts=p.screen=data.points.map(project);
  const dot=(v,r)=>{ctx.moveTo(v[0]+r,v[1]);ctx.arc(v[0],v[1],r,0,2*Math.PI)};
  function path(ids){
    ctx.moveTo(pts[ids[0]][0],pts[ids[0]][1]);
    for(let i=1;i<ids.length;i++)ctx.lineTo(pts[ids[i]][0],pts[ids[i]][1]);
    if(ids.length>2)ctx.closePath();
  }
  if(isMap()){
    ctx.fillStyle="#173f4d";
    ctx.beginPath(); for(const pt of pts)dot(pt,radius*scale); ctx.fill();
    ctx.strokeStyle="#65c9c42b"; ctx.lineWidth=.75;ctx.stroke();
  }
  // The background is the active 1-skeleton. Higher cells still enter the calculation.
  const local=zoom?data.points.map(v=>Math.hypot(...v.map((x,k)=>x-center[k]))<1.4*extent):null;
  ctx.beginPath();
  for(const [t,keep,a,b] of data.edges){
    if(t>radius)break;
    if((!reduced||keep)&&(!local||local[a]&&local[b])){
      ctx.moveTo(pts[a][0],pts[a][1]); ctx.lineTo(pts[b][0],pts[b][1]);
    }
  }
  ctx.strokeStyle=isMap()?"#76dcd46b":isSky()?"#95c5dd26":"#65ded962";
  ctx.lineWidth=reduced?1.35:.85; ctx.stroke();
  for(const [i,pt] of pts.entries()){
    if(local&&!local[i])continue;
    ctx.beginPath();dot(pt,isMap()?1.85:isSky()&&!zoom?1.2:2.25);
    ctx.fillStyle=isMap()?"#dbfff6":`rgba(173,241,242,${.62+.36*pt[2]})`;ctx.fill();
  }
  if(isMap()&&$("stop").checked){
    ctx.beginPath();dot(pts.at(-1),6);ctx.fillStyle="#fc8c78";ctx.fill();
  }
  if(radius<f.d){
    let shown=0;
    for(const simplex of f.cycle){
      if(radius<f.b && p.times.get(simplex.join(","))>radius)continue;
      ctx.beginPath();path(simplex);
      if(f.k===2){ctx.fillStyle=active(f)?"#ffc46350":"#ffc46317";ctx.fill()}
      ctx.strokeStyle=active(f)?"#ffc463":"#ffc46370";ctx.lineWidth=f.k===1?3.1:1.25;ctx.stroke();
      shown++;
    }
    p.hint=`${shown}/${f.cycle.length} ${f.k===1?"edges":"triangles"} · ${active(f)?"closed representative":"forming"}`;
    if(f.center&&active(f)){
      const c=project(f.center);ctx.beginPath();dot(c,4);ctx.fillStyle="#ffc463";ctx.fill();
    }
  }else{
    const recent=radius-f.d<end*.045;
    if(recent){
      const s=f.killer;
      ctx.beginPath();path(s);if(s.length===4)path([s[0],s[2],s[1],s[3]]);
      ctx.fillStyle="#ff846d69";ctx.strokeStyle="#ff846d";ctx.lineWidth=2;ctx.fill();ctx.stroke();
    }
    p.hint=recent?`Filling completed · ${f.k===1?"triangle":"tetrahedron"}`:"Selected class has died";
  }
  if(isMap()){
    ctx.fillStyle="#fff";ctx.font="12px system-ui";
    ctx.fillText("N ↑",12,16);ctx.fillText("500 m",12,h-13);ctx.fillRect(12,h-8,500*scale,2);
  }
  p.find(".hud").textContent=p.hint;
}

function render(){
  $("radius").value=radius;
  $("value").textContent=`${fmt(radius)} ${episode.unit}`;
  for(const p of panels){
    const f=selected(p), data=p.data;
    const beta=[0,0,0];
    for(const [k,b,d] of data.bars)if(b<=radius&&(d===null||d>radius))beta[k]++;
    p.find(".counters").innerHTML=["Components","Loops","Cavities"].slice(0,isMap()?2:3)
      .map((name,k)=>`<span>${name} · ${dim(k)}<b>${beta[k]}</b></span>`).join("");
    p.find(".chart").style.setProperty("--progress",radius/end);
    p.buttons.forEach((button,i)=>{
      const bar=data.features[i];
      button.setAttribute("aria-pressed",i===p.index);
      button.dataset.phase=radius<bar.b?"future":active(bar)?"live":"dead";
      button.querySelector("em").style.width=`${100*Math.max(0,Math.min(1,(radius-bar.b)/(bar.d-bar.b)))}%`;
    });
    const phase=radius<f.b?"Not born":active(f)?"Alive":"Died";
    const product=data.cup?`<br>0.80 → 0.60 · ${data.cup[0][1]?"a ∪ b ≠ 0":"All H¹ products vanish"}`:"";
    p.find(".status").innerHTML=`<b>${phase} · ${dim(f.k)} ${String.fromCharCode(65+p.index)}</b> &nbsp; [${fmt(f.b)}, ${fmt(f.d)}) ${episode.unit}<br>Lifetime ${fmt(f.d-f.b)} ${episode.unit}${product}`;
    draw(p);
  }
}

function pause(){
  cancelAnimationFrame(animation);
  playing=false;
  $("play").textContent=radius>=end?"Replay":fresh?"Play sweep":"Resume";
}
function seek(v){
  radius=v; fresh=false; pause(); render();
}
function frame(t){
  if(!playing)return;
  const dt=Math.min((t-previous)/1000,.1)*Number($("rate").value);
  previous=t;
  radius=Math.min(end,radius+dt*end/(isSky()?32:22));
  if($("spin").checked)yaw+=dt*.28;
  render();
  if(radius>=end)pause();else animation=requestAnimationFrame(frame);
}
function setup(keepRadius=false){
  const id=location.hash.slice(1);
  episode=Object.hasOwn(episodes,id)?episodes[id]:episodes.transit;
  for(const a of document.querySelectorAll("nav a")){
    if(episodes[a.hash.slice(1)]===episode)a.setAttribute("aria-current","page");
    else a.removeAttribute("aria-current");
  }
  for(const key of ["kicker","title","intro","lesson","conclusion","legend","moment"])$(key).textContent=episode[key];
  $("credit").innerHTML=episode.credit;
  $("next").href="#"+episode.next;$("next").textContent=episode.link;
  $("stopOption").hidden=!isMap();$("spinOption").hidden=isMap();$("zoomOption").hidden=!isSky();
  if(!keepRadius){
    $("stop").checked=$("zoom").checked=$("spine").checked=false;
    yaw=.35; pitch=.58;
  }
  const keys=isMap()&&$("stop").checked?["extra"]:episode.keys;
  end=scenes[keys[0]].end;
  $("radius").max=end;
  $("plots").replaceChildren();
  $("plots").className=keys.length>1?"dual rotate":isSky()?"rotate":"";
  panels=keys.map((key,i)=>makePanel(scenes[key],episode.names[i]));
  for(const p of panels){
    p.times=new Map();
    for(const rows of [p.data.edges,p.data.triangles]){
      for(const [t,,...ids] of rows)p.times.set(ids.join(","),t);
    }
  }
  if(!keepRadius)radius=episode.start??mid(selected(panels[0]));
  $("results").textContent=panels.map(({data:d},i)=>`${episode.names[i]}: ${d.count.toLocaleString()} → ${d.kept.toLocaleString()} cells (${d.pairs.toLocaleString()} pairs).`).join(" ")+
    ` Same ${panels.reduce((n,p)=>n+p.data.bars.length,0).toLocaleString()} intervals across the displayed window. Toggle the spine to compare the edges.`;
  fresh=!keepRadius;pause();render();
}

$("play").onclick=()=>{
  if(playing)return pause();
  if(fresh||radius>=end)radius=0;
  fresh=false;playing=true;$("play").textContent="Pause";
  previous=performance.now(); animation=requestAnimationFrame(frame);
};
$("reset").onclick=()=>{seek(0);fresh=true;pause()};
$("radius").oninput=e=>seek(Number(e.target.value));
$("moment").onclick=()=>seek(episode.start??mid(selected(panels[0])));
$("stop").onchange=()=>setup(true);
$("spine").onchange=$("zoom").onchange=render;
window.addEventListener("resize",()=>panels.forEach(draw));
window.addEventListener("hashchange",()=>{
  if(location.hash==="#method")return;
  setup(); window.scrollTo(0,0);
});
document.querySelector('a[href="#method"]').onclick=e=>{
  e.preventDefault(); $("method").open=true; $("method").scrollIntoView();
};
setup();
