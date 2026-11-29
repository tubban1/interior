import * as THREE from "three";
import "./interior-ui-core.js";
import "./interior-navigation.js";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import { applyVerifiedMaterials } from "./item_appearance.js";

// Read-only Viewer. Browser fetches QA-approved GLB assets to render;
// there is deliberately no exporter, no download button, and no write API.
const stage = document.getElementById("stage");
const overlay = document.getElementById("loading");
const message = document.getElementById("loadMessage");
const title = document.getElementById("roomName");
const sceneTitle = document.getElementById("sceneTitle");
const description = document.getElementById("roomDescription");
const count = document.getElementById("itemCount");
const roomType = document.getElementById("roomType");
const expiry = document.getElementById("expiry");
const designStatus = document.getElementById("designStatus");
const roomFootprint = document.getElementById("roomFootprint");
const loadWarning = document.getElementById("loadWarning");
const list = document.getElementById("itemList");
const btn3d = document.getElementById("interiorView");
const btnPlan = document.getElementById("planView");
const btnWalk = document.getElementById("walkView");
const planDimensions = document.getElementById("planDimensions");
let planLayout = null, planItems = [], dimensionFramePending = false;
let resizeFramePending = false, renderedWidth = 0, renderedHeight = 0;

let renderer, world, camera, orbit, perspective, ortho, current = "interior";
let walk, selectedFurnitureKey = "", planPointerDown = null;
const frameClock = new THREE.Clock();
let target = new THREE.Vector3(0, 0, 0), extent = 5;
const loader = new GLTFLoader();
const toM = (x) => Number(x || 0) / 100;

function setMessage(text) { message.textContent = text; }
function humanError(e) { overlay.classList.remove("hidden"); overlay.querySelector(".spinner").hidden = true; setMessage(e.message || String(e)); overlay.querySelector("strong").textContent = "Unable to display this space"; }

function setupThree() {
  world = new THREE.Scene();
  world.background = new THREE.Color("#e7e2d9");
  renderer = new THREE.WebGLRenderer({ canvas: stage, alpha: false, antialias: true, powerPreference: "default" });
  renderer.setPixelRatio(Math.min(2, window.devicePixelRatio || 1));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 0.95;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  // Pre-filtered neutral studio environment is required for glTF metallic PBR:
  // direct lights alone leave brass/chrome effectively black without reflections.
  const envGenerator = new THREE.PMREMGenerator(renderer);
  const envScene = new RoomEnvironment();
  world.environment = envGenerator.fromScene(envScene).texture;
  envScene.dispose();
  envGenerator.dispose();
  world.add(new THREE.HemisphereLight(0xffffff, 0xb5aa95, 1.15));
  const sun = new THREE.DirectionalLight(0xfff4df, 1.65);
  sun.position.set(-4, 9, 6);
  sun.castShadow = true;
  sun.shadow.mapSize.set(1024, 1024);
  sun.shadow.camera.left = sun.shadow.camera.bottom = -12;
  sun.shadow.camera.right = sun.shadow.camera.top = 12;
  world.add(sun);
  const fill = new THREE.DirectionalLight(0xd5e7ff, 0.35);
  fill.position.set(5, 3, -4);
  world.add(fill);
  perspective = new THREE.PerspectiveCamera(40, 1, 0.01, 120);
  ortho = new THREE.OrthographicCamera(-4, 4, 4, -4, 0.02, 200);
  camera = perspective;
  orbit = new OrbitControls(camera, stage);
  orbit.addEventListener("change", queueFloorPlanDimensions);
  orbit.enableDamping = true;
  orbit.dampingFactor = 0.09;
  orbit.minDistance = 0.5;
  orbit.maxDistance = 80;
  orbit.maxPolarAngle = Math.PI / 2 - 0.025;
  walk = globalThis.InteriorNavigation.create(THREE, {
    camera: perspective, element: stage,
    polygons: () => planLayout?.outline_cm ? [planLayout.outline_cm] : [],
    obstacles: () => [...(world?.userData?.roomWallMeshes || []).filter(x => x.isMesh),
      ...(world?.userData?.furnitureRoots || [])],
    onExit: () => { if (current === "walk") chooseView("interior"); },
  });
  stage.addEventListener("contextmenu", e => e.preventDefault());
  // Coalesce ResizeObserver notifications; never synchronously rewrite the
  // canvas size from inside the observer and feed another resize cycle.
  window.addEventListener("resize", queueResize);
  new ResizeObserver(queueResize).observe(stage.parentElement);
  requestAnimationFrame(tick);
}
function queueResize() {
  if (resizeFramePending) return;
  resizeFramePending = true;
  requestAnimationFrame(() => { resizeFramePending = false; resize(); });
}
function resize() {
  if (!renderer) return;
  const w = stage.clientWidth || 800, h = stage.clientHeight || 550;
  if (w !== renderedWidth || h !== renderedHeight) {
    renderer.setSize(w, h, false);
    renderedWidth = w; renderedHeight = h;
  }
  perspective.aspect = w/h; perspective.updateProjectionMatrix();
  const aspect = w/h;
  const outline = planLayout?.outline_cm || [];
  const spanX = outline.length ? (Math.max(...outline.map(p=>p[0]))-Math.min(...outline.map(p=>p[0])))/100 : extent;
  const spanY = outline.length ? (Math.max(...outline.map(p=>p[1]))-Math.min(...outline.map(p=>p[1])))/100 : extent;
  // Reserve a readable border for architectural dimensions even on narrow phones.
  const horizontalPaddingM = w < 600 ? 3.4 : 1.6;
  const half = Math.max(1, extent*0.8, (spanY+1.6)/2, (spanX+horizontalPaddingM)/(2*aspect));
  ortho.left = -half * aspect; ortho.right = half*aspect;
  ortho.top = half; ortho.bottom = -half; ortho.updateProjectionMatrix();
  queueFloorPlanDimensions();
}
function syncCutawayWalls() {
  const walls = world?.userData?.roomWallMeshes;
  if (!walls?.length || !camera) return;
  const vx = camera.position.x-target.x, vz = camera.position.z-target.z;
  const viewLength = Math.hypot(vx,vz);
  for (const wall of walls) {
    const dx = wall.position.x-target.x, dz = wall.position.z-target.z;
    const wallLength = Math.hypot(dx,dz);
    // Orthographic floor plan retains every wall; orbiting the perspective
    // camera updates the cutaway so furniture remains visible from any side.
    wall.visible = current==="walk" || current==="plan" || viewLength<0.001 || wallLength<0.001
      || (dx*vx+dz*vz) <= 0.08*viewLength*wallLength;
  }
}
function tick() {
  requestAnimationFrame(tick);
  if (walk?.active) walk.update(frameClock.getDelta());
  else {frameClock.getDelta();if (orbit) orbit.update();}
  // A room photographed from outside must be a cutaway: the nearest walls
  // otherwise hide every loaded GLB, despite successful fetch and QA.
  syncCutawayWalls();
  if (renderer && world && camera) renderer.render(world, camera);
}
function chooseView(which) {
  if (!renderer) return;
  if (which === "walk") {
    if (!planLayout) return;
    if (walk?.active) return;
    if (current === "plan") chooseView("interior");
    camera = perspective;
    camera.up.set(0,1,0);
    if (!walk.enter()) return;
    current = "walk";
    orbit.enabled = false;
    for (const [button,on] of [[btn3d,false],[btnPlan,false],[btnWalk,true]]) {
      button.classList.toggle("active",on);
      button.setAttribute("aria-pressed",String(on));
    }
    planDimensions.toggleAttribute("hidden",true);
    planDimensions.setAttribute("aria-hidden","true");
    return;
  }
  const previous = current;
  current = which;
  if (previous === "walk" && walk?.active) walk.exit();
  const plan = which === "plan";
  orbit.dispose();
  camera = plan ? ortho : perspective;
  orbit = new OrbitControls(camera, stage);
  orbit.addEventListener("change", queueFloorPlanDimensions);
  orbit.enableDamping = true;
  orbit.dampingFactor = 0.09;
  orbit.minDistance = 0.5; orbit.maxDistance = 80;
  orbit.maxPolarAngle = plan ? Math.PI : Math.PI/2 - 0.025;
  if (plan) {
    camera.position.set(target.x, Math.max(5,extent * 2.2), target.z);
    camera.up.set(0, 0, -1);
  } else {
    camera.up.set(0, 1, 0);
    // The near room walls are intentionally cut away to expose furniture.
    // If the user chose an accent wall, look from the *opposite* side so
    // the artwork is visible immediately instead of being cut away too.
    const accentId=planLayout?.parameters?.accent_wall?.wall_id;
    const accentWall=(planLayout?.walls||[]).find(w=>w.id===accentId);
    if (accentWall) {
      const a=accentWall.start_cm,b=accentWall.end_cm;
      const angle=Math.atan2(b[1]-a[1],b[0]-a[0]);
      const nx=-Math.sin(angle), nz=-Math.cos(angle);
      const tx=Math.cos(angle), tz=-Math.sin(angle);
      camera.position.set(target.x+extent*(nx*1.25+tx*0.40),
        Math.max(2,extent*0.72),target.z+extent*(nz*1.25+tz*0.40));
    } else {
      camera.position.set(target.x+extent*1.05, Math.max(2,extent*0.72), target.z+extent*1.25);
    }
  }
  camera.lookAt(target);
  orbit.target.copy(target);
  orbit.update();
  btn3d.classList.toggle("active", !plan);
  btnPlan.classList.toggle("active", plan);
  btnWalk.classList.toggle("active", false);
  btn3d.setAttribute("aria-pressed", String(!plan));
  btnPlan.setAttribute("aria-pressed", String(plan));
  btnWalk.setAttribute("aria-pressed", "false");
  // SVGElement.hidden is not uniformly reflected as an HTML attribute.
  planDimensions.toggleAttribute("hidden", !plan);
  planDimensions.setAttribute("aria-hidden", String(!plan));
  resize();
  queueFloorPlanDimensions();
}
btn3d.addEventListener("click", () => chooseView("interior"));
btnPlan.addEventListener("click", () => chooseView("plan"));
btnWalk.addEventListener("click", () => chooseView(current==="walk"?"interior":"walk"));
// A click selects dimensions. Dragging pans/orbits; it must never change selection.
stage.addEventListener("pointerdown", ev => {
  if (current === "plan" && ev.isPrimary) planPointerDown={x:ev.clientX,y:ev.clientY};
});
stage.addEventListener("pointerup", ev => {
  if (current !== "plan" || !planPointerDown || !planLayout) return;
  const down=planPointerDown;planPointerDown=null;
  if (Math.hypot(down.x-ev.clientX,down.y-ev.clientY)>7) return;
  const box=stage.getBoundingClientRect(), sx=box.width, sy=box.height;
  let found="",distance=25;
  camera.updateMatrixWorld();
  for (const item of planItems) {
    if (!Array.isArray(item.position_cm)) continue;
    const v=new THREE.Vector3(toM(item.position_cm[0]),0,-toM(item.position_cm[1])).project(camera);
    const x=(v.x+1)*sx/2,y=(1-v.y)*sy/2;
    const d=Math.hypot(x-(ev.clientX-box.left),y-(ev.clientY-box.top));
    if(d<distance){distance=d;found=globalThis.InteriorUiCore.itemKey("",item.id||item.family+"/"+item.form);}
  }
  selectedFurnitureKey=globalThis.InteriorUiCore.toggleItem(selectedFurnitureKey,found);
  queueFloorPlanDimensions();
});

// Architectural measurements use real scene coordinates (centimetres).
// Solver extent_xy_cm is already the rotated axis-aligned footprint.
const SVG_NS = "http://www.w3.org/2000/svg";
function queueFloorPlanDimensions() {
  if (current !== "plan" || !planLayout || dimensionFramePending) return;
  dimensionFramePending = true;
  requestAnimationFrame(() => {
    dimensionFramePending = false;
    drawFloorPlanDimensions();
  });
}
function drawFloorPlanDimensions() {
  if (current !== "plan" || !camera || !planLayout || !planDimensions) return;
  const outline = planLayout.outline_cm;
  const width = stage.clientWidth, height = stage.clientHeight;
  if (!Array.isArray(outline) || outline.length < 3 || width < 1 || height < 1) return;
  const points = outline.map(p => [Number(p?.[0]), Number(p?.[1])]);
  if (!points.every(p => p.every(Number.isFinite))) return;
  const xs = points.map(p => p[0]), ys = points.map(p => p[1]);
  const xmin = Math.min(...xs), xmax = Math.max(...xs);
  const ymin = Math.min(...ys), ymax = Math.max(...ys);
  if (xmax <= xmin || ymax <= ymin) return;
  camera.updateMatrixWorld();
  planDimensions.setAttribute("viewBox", "0 0 "+width+" "+height);
  planDimensions.replaceChildren();
  const project = (x, y) => {
    const pt = new THREE.Vector3(toM(x), 0.03, -toM(y)).project(camera);
    return {x: (pt.x + 1)*width/2, y: (1 - pt.y)*height/2};
  };
  function svg(tag, attributes={}, parent=planDimensions) {
    const node = document.createElementNS(SVG_NS,tag);
    for (const [name,value] of Object.entries(attributes)) node.setAttribute(name,String(value));
    parent.appendChild(node);
    return node;
  }
  function line(a,b,attributes={}) {
    return svg("line",{x1:a.x,y1:a.y,x2:b.x,y2:b.y,stroke:"#605c53",
      "stroke-width":1.3,"stroke-linecap":"round",...attributes});
  }
  const labelWidth = value =>
    Math.ceil([...String(value)].reduce((n,ch) => n + (ch.charCodeAt(0)>255?11:6.4),0)+18);
  function label(text,x,y,{vertical=false,fill="#fffdf8",stroke="#bcb3a6",size=12}={}) {
    const g=svg("g",vertical?{transform:"rotate(-90 "+x+" "+y+")"}:{});
    const w=labelWidth(text), h=23;
    svg("rect",{x:x-w/2,y:y-h/2,width:w,height:h,rx:5,fill,
      stroke,"stroke-width":0.8,opacity:0.96},g);
    const t=svg("text",{x,y:y+4,"text-anchor":"middle",
      "font-size":size,"font-weight":650,"font-family":"system-ui, sans-serif",
      fill:"#393630"},g);
    t.textContent=text;
    return {left:x-w/2,top:y-h/2,right:x+w/2,bottom:y+h/2};
  }
  function ticks(a,b) {
    const length=Math.hypot(b.x-a.x,b.y-a.y);
    if (!length) return;
    const px=-(b.y-a.y)/length*5,py=(b.x-a.x)/length*5;
    for (const p of [a,b]) line({x:p.x-px,y:p.y-py},{x:p.x+px,y:p.y+py},
      {"stroke-width":1.7});
  }
  // Accent-wall marking belongs to the room, not a furniture label.
  // No extra text: keep the numeric-only dimension layout compact.
  const accent = planLayout.parameters?.accent_wall;
  if (accent?.wall_id) {
    const wall = (planLayout.walls||[]).find(w=>w.id===accent.wall_id);
    if (wall?.start_cm && wall?.end_cm) {
      const a=project(wall.start_cm[0],wall.start_cm[1]);
      const b=project(wall.end_cm[0],wall.end_cm[1]);
      line(a,b,{stroke:accent.base_color||"#273e58","stroke-width":5,
        "stroke-linecap":"round","data-wall-theme":accent.theme,
        "data-wall-id":accent.wall_id});
    }
  }
  const placedLabels=[];
  // X/Y envelope dimensions also work for concave L and curved polygons.
  const gapX=Math.max(35,Math.min(75,(xmax-xmin)*0.09));
  const gapY=Math.max(35,Math.min(75,(ymax-ymin)*0.11));
  const hStart=project(xmin,ymin-gapY),hEnd=project(xmax,ymin-gapY);
  const vStart=project(xmin-gapX,ymin),vEnd=project(xmin-gapX,ymax);
  for(const [a,b,c,d] of [
    [project(xmin,ymin),hStart,project(xmax,ymin),hEnd],
    [project(xmin,ymin),vStart,project(xmin,ymax),vEnd]
  ]) {
    line(a,b,{stroke:"#9d8d77","stroke-width":0.9});
    line(c,d,{stroke:"#9d8d77","stroke-width":0.9});
  }
  line(hStart,hEnd,{"stroke-width":1.6}); ticks(hStart,hEnd);
  line(vStart,vEnd,{"stroke-width":1.6}); ticks(vStart,vEnd);
  const hMid={x:(hStart.x+hEnd.x)/2,y:(hStart.y+hEnd.y)/2+14};
  const vMid={x:(vStart.x+vEnd.x)/2-14,y:(vStart.y+vEnd.y)/2};
  const hLabel=label(((xmax-xmin)/100).toFixed(2),hMid.x,hMid.y);
  const vLabel=label(((ymax-ymin)/100).toFixed(2),vMid.x,vMid.y,{vertical:true});
  placedLabels.push(hLabel,vLabel);
  // Real exterior wall lengths, not only the bounding rectangle.
  const segmentLabels=globalThis.InteriorUiCore.perimeterLabels(outline,planLayout.walls,
    p=>{const q=project(p[0],p[1]);return [q.x,q.y]},
    {offsetPx:28,minPixels:34});
  for (const dim of segmentLabels) {
    const box={left:dim.pos[0]-34,right:dim.pos[0]+34,
      top:dim.pos[1]-13,bottom:dim.pos[1]+13};
    if(placedLabels.some(p=>p.left<box.right+4&&p.right+4>box.left&&
      p.top<box.bottom+4&&p.bottom+4>box.top))continue;
    line({x:dim.line[0][0],y:dim.line[0][1]},
      {x:dim.line[1][0],y:dim.line[1][1]},
      {stroke:"#63756a","stroke-width":1});
    label(dim.text,dim.pos[0],dim.pos[1],{size:10});placedLabels.push(box);
  }

  const fmtCm = value => Number(value.toFixed(1)).toLocaleString("zh-CN",{maximumFractionDigits:1});
  const furniture=[];
  for (const item of planItems) {
    const pos=item.position_cm, extent=item.extent_xy_cm;
    if (!Array.isArray(pos) || !Array.isArray(extent)) continue;
    const cx=Number(pos[0]),cy=Number(pos[1]),w=Number(extent[0]),d=Number(extent[1]);
    if (![cx,cy,w,d].every(Number.isFinite) || w<=0 || d<=0) continue;
    const corners=[
      project(cx-w/2,cy-d/2),project(cx+w/2,cy-d/2),
      project(cx+w/2,cy+d/2),project(cx-w/2,cy+d/2)
    ];
    svg("polygon",{points:corners.map(p=>p.x+","+p.y).join(" "),
      fill:"none",stroke:"#527363","stroke-width":1.15,"stroke-dasharray":"4 3",opacity:0.85,
      "data-object-id":String(item.id||"")});
    furniture.push({id:String(item.id||item.family+"/"+item.form),cx,cy,w,d,
      center:project(cx,cy)});
  }
  // Callouts are placed by their projected object centers. The footprint
  // rectangle and leader stay attached during zoom, pan and plan rotation.
  const overlaps=(a,b)=>a.left < b.right+5 && a.right+5 > b.left
    && a.top < b.bottom+5 && a.bottom+5 > b.top;
  furniture.sort((a,b)=>a.center.y-b.center.y || a.center.x-b.center.x);
  for (const it of furniture) {
    // No default furniture labels: first tap shows size, second tap hides it.
    if (!selectedFurnitureKey ||
        globalThis.InteriorUiCore.itemKey("",it.id)!==selectedFurnitureKey) continue;
    // Only numerical dimensions are shown; unit semantics stay in metadata.
    // This keeps callouts compact even with several pieces in a small room.
    const sizeText=fmtCm(it.w)+" × "+fmtCm(it.d);
    const cardW=Math.min(width-16,Math.max(72,labelWidth(sizeText)+8));
    const cardH=25, rightSide=it.center.x < width*0.57;
    const desiredX=rightSide?it.center.x+24:it.center.x-cardW-24;
    const left=Math.max(8,Math.min(width-cardW-8,desiredX));
    const desiredY=it.center.y-cardH/2;
    let best=null;
    for(let step=0;step<24;step++) {
      for(const shift of (step===0?[0]:[step,-step])) {
        const y=Math.max(38,Math.min(height-cardH-8,desiredY+shift*16));
        const candidate={left,right:left+cardW,top:y,bottom:y+cardH};
        const bad=placedLabels.filter(p=>overlaps(candidate,p)).length;
        const score=bad*10000+Math.abs(y-desiredY);
        if(!best || score<best.score) best={...candidate,score};
        if(!bad) break;
      }
      if(best.score<10000) break;
    }
    const box=best, edge=rightSide
      ?{x:box.left,y:(box.top+box.bottom)/2}
      :{x:box.right,y:(box.top+box.bottom)/2};
    line(it.center,edge,{stroke:"#648273","stroke-width":1.1});
    svg("circle",{cx:it.center.x,cy:it.center.y,r:3,fill:"#466858",
      stroke:"#fffdf8","stroke-width":1});
    const group=svg("g",{"data-measured-item":it.id,"data-unit":"cm",
      "aria-label":it.id+": "+fmtCm(it.w)+" by "+fmtCm(it.d)+" centimetres"});
    svg("rect",{x:box.left,y:box.top,width:cardW,height:cardH,rx:6,
      fill:"#fffdf8",stroke:"#b2bcb2","stroke-width":0.9,opacity:0.97},group);
    const dimText=svg("text",{x:box.left+cardW/2,y:box.top+17,
      "text-anchor":"middle","font-family":"system-ui,sans-serif",
      "font-size":12,"font-weight":600,fill:"#3e5047"},group);
    dimText.textContent=sizeText;
    placedLabels.push(box);
  }
  planDimensions.setAttribute("data-room-width-cm",String(xmax-xmin));
  planDimensions.setAttribute("data-room-depth-cm",String(ymax-ymin));
  planDimensions.setAttribute("data-measured-furniture-count",
    String(planDimensions.querySelectorAll("[data-measured-item]").length));
}

function physicalMaterial(color, roughness=0.87, opacity=1) {
  return new THREE.MeshStandardMaterial({color, roughness, metalness:0, transparent:opacity<1,
    opacity, side:THREE.DoubleSide, depthWrite:opacity>=1});
}
// Decorative mural is intentionally procedural, no remote media injection,
// arbitrary HTML/texture URL, or new public GLB assets. The visual layer
// follows cutaway visibility for its supporting physical wall.
function addAccentWallMural(wall, accent, ceilingCm) {
  if (!wall || (wall.openings||[]).length || !accent ||
      !["hills_stars","night_sky","forest","clouds"].includes(accent.theme)) return;
  const a=wall.start_cm, b=wall.end_cm;
  const width=toM(wall.length_cm||Math.hypot(b[0]-a[0],b[1]-a[1]));
  const height=toM(ceilingCm);
  if (width<1.4 || height<1.2) return;
  const group=new THREE.Group();
  group.name="interior_accent_wall_"+wall.id;
  group.userData.wallTheme=accent.theme;
  group.position.set(toM((a[0]+b[0])/2),0,-toM((a[1]+b[1])/2));
  group.rotation.y=Math.atan2(b[1]-a[1],b[0]-a[0]);
  const base=accent.base_color||"#273e58";
  const soft=accent.accent_color||"#9eb5a3";
  const bright=accent.highlight_color||"#e9c97a";
  function artwork(shape,color,depth=-0.047) {
    const mesh=new THREE.Mesh(new THREE.ShapeGeometry(shape),
      new THREE.MeshBasicMaterial({color,side:THREE.DoubleSide,toneMapped:false}));
    mesh.position.z=depth;
    group.add(mesh);
    return mesh;
  }
  function circle(x,y,r,color,z=-0.048,scaleX=1,scaleY=1) {
    const shape=new THREE.Shape();
    shape.absellipse(x,y,r*scaleX,r*scaleY,0,Math.PI*2,false,0);
    artwork(shape,color,z);
  }
  function star(x,y,r) {
    const shape=new THREE.Shape();
    for(let i=0;i<10;i++) {
      const ang=Math.PI/2+i*Math.PI/5;
      const rad=i%2===0?r:r*0.44;
      const px=x+Math.cos(ang)*rad, py=y+Math.sin(ang)*rad;
      if(i===0)shape.moveTo(px,py);else shape.lineTo(px,py);
    }
    shape.closePath();
    artwork(shape,bright,-0.053);
  }
  function hills(h,colour,z,reverse=false) {
    const sh=new THREE.Shape(),x=width/2;
    sh.moveTo(-x+0.01,0.03);
    sh.lineTo(-x+0.01,h*0.88);
    if(reverse) {
      sh.bezierCurveTo(-x*0.44,h*1.40,x*0.02,h*0.55,x*0.27,h*0.92);
      sh.bezierCurveTo(x*0.69,h*1.22,x*0.87,h*0.76,x-0.01,h*1.03);
    } else {
      sh.bezierCurveTo(-x*0.65,h*0.72,-x*0.42,h*1.25,-x*0.13,h*0.97);
      sh.bezierCurveTo(x*0.45,h*0.68,x*0.77,h*1.24,x-0.01,h*0.91);
    }
    sh.lineTo(x-0.01,0.03);
    sh.closePath();
    artwork(sh,colour,z);
  }
  function cloud(x,y,scale) {
    circle(x,y,0.17*scale,soft,-0.051,1.65,0.60);
    circle(x-0.09*scale,y+0.065*scale,0.12*scale,soft,-0.052,1.0,0.88);
    circle(x+0.10*scale,y+0.05*scale,0.14*scale,soft,-0.052,1.0,0.82);
  }
  if(["hills_stars","night_sky"].includes(accent.theme)) {
    // Quiet, age-neutral constellation rather than dense childish wallpaper.
    const count=Math.min(17,Math.max(7,Math.round(width*3)));
    for(let i=0;i<count;i++) {
      const x=(-0.46+(i+0.3)/count*0.92)*width;
      const y=height*(0.53+0.34*((i*7%13)/13));
      star(x,y,0.035+(i%3)*0.009);
    }
    const moonX=width*0.27,moonY=height*0.77;
    circle(moonX,moonY,0.17,bright,-0.047);
    circle(moonX+0.07,moonY+0.05,0.15,base,-0.054);
  }
  if(accent.theme==="hills_stars") {
    hills(Math.min(1.20,height*.52),soft,-0.048);
    hills(Math.min(.72,height*.34),"#D9B79A",-0.052,true);
  } else if(accent.theme==="forest") {
    const n=Math.min(12,Math.max(6,Math.round(width*2.5)));
    for(let i=0;i<n;i++) {
      const x=(-0.43+(i+.5)/n*.86)*width;
      const treeH=Math.min(height*.69,0.80+(i*5%7)*0.12);
      const sh=new THREE.Shape(),bw=0.18+(i%3)*0.025;
      sh.moveTo(x-bw,0.13);sh.lineTo(x,treeH);
      sh.lineTo(x+bw,0.13);sh.closePath();
      artwork(sh,i%3===0?bright:soft,-0.048-i%2*.003);
      const trunk=new THREE.Shape();
      trunk.moveTo(x-.018,0.04);trunk.lineTo(x+.018,0.04);
      trunk.lineTo(x+.018,0.20);trunk.lineTo(x-.018,0.20);
      trunk.closePath();
      artwork(trunk,"#D9B79A",-0.056);
    }
    circle(-width*.28,height*.77,.11,bright);
    for(let i=0;i<7;i++)star((-0.32+i*.10)*width,height*(.65+(i%3)*.085),.031);
  } else if(accent.theme==="clouds") {
    for(let i=0;i<4;i++)cloud((-0.32+i*.21)*width,height*(.48+(i%2)*.14),
                                .75+(i%3)*.18);
    for(let i=0;i<6;i++)star((-0.35+i*.14)*width,height*(.76+(i%2)*.08),.030);
  }
  world.add(group);
  world.userData.roomWallMeshes.push(group);
}

function roomGeometry(layout) {
  const outline = layout.outline_cm;
  if (!outline?.length) throw new Error("Room outline missing");
  const xmin = Math.min(...outline.map(p=>p[0])), xmax = Math.max(...outline.map(p=>p[0]));
  const ymin = Math.min(...outline.map(p=>p[1])), ymax = Math.max(...outline.map(p=>p[1]));
  target = new THREE.Vector3(toM((xmin+xmax)/2),0.4,toM(-(ymin+ymax)/2));
  extent = Math.max(toM(xmax-xmin),toM(ymax-ymin),2);
  const shape = new THREE.Shape();
  outline.forEach((p,i) => {
    if (i===0) shape.moveTo(toM(p[0]),toM(p[1]));
    else shape.lineTo(toM(p[0]),toM(p[1]));
  });
  shape.closePath();
  const surfaces=layout.parameters?.surfaces||{};
  const ground = new THREE.Mesh(new THREE.ShapeGeometry(shape),physicalMaterial(surfaces.floor?.color||"#c6ae8d"));
  ground.rotation.x = -Math.PI/2;
  ground.position.y = -0.015;
  ground.receiveShadow = true;
  ground.name = "interior_floor";
  world.add(ground);
  const ceilingCm = layout.parameters?.ceiling?.height_cm || 260;
  world.userData.roomWallMeshes = [];
  world.userData.furnitureRoots = [];
  for (const wall of (layout.walls || [])) {
    const a = wall.start_cm, b = wall.end_cm;
    const L = wall.length_cm || Math.hypot(b[0]-a[0],b[1]-a[1]);
    const angle = Math.atan2(b[1]-a[1],b[0]-a[0]);
    function addWall(start,end,bottom,top,mat) {
      if (end-start < 1 || top-bottom < 1) return;
      const mid = (start+end)/2/L;
      const px = a[0]+(b[0]-a[0])*mid;
      const py = a[1]+(b[1]-a[1])*mid;
      const brick = new THREE.Mesh(new THREE.BoxGeometry(toM(end-start),toM(top-bottom),0.065),mat);
      brick.position.set(toM(px),toM((bottom+top)/2),-toM(py));
      brick.rotation.y = angle;
      brick.castShadow = true;
      brick.receiveShadow = true;
      brick.name = wall.id + "_segment";
      world.userData.roomWallMeshes.push(brick);
      world.add(brick);
    }
    const accent=layout.parameters?.accent_wall;
    const muralHere=accent?.wall_id===wall.id && !(wall.openings||[]).length;
    const mat=physicalMaterial(
      muralHere?(accent.base_color||"#273e58"):(surfaces.wall?.color||"#f0e7d9"),
      0.93,0.75);
    const glass=physicalMaterial("#b7d4db",0.16,0.22);
    let cursor=0;
    const openings=[...(wall.openings||[])].sort((x,y)=>x.offset_cm-y.offset_cm);
    for(const opening of openings) {
      const start=Math.max(cursor,Math.min(L,opening.offset_cm));
      const end=Math.min(L,Math.max(start,opening.offset_cm+opening.width_cm));
      addWall(cursor,start,0,ceilingCm,mat);
      const sill=opening.sill_cm || 0;
      const openingTop=Math.min(ceilingCm,sill+(opening.height_cm||205));
      addWall(start,end,0,sill,mat);
      addWall(start,end,openingTop,ceilingCm,mat);
      if(opening.type === "window") addWall(start,end,sill,openingTop,glass);
      cursor=end;
    }
    addWall(cursor,L,0,ceilingCm,mat);
    if(muralHere)addAccentWallMural(wall,accent,ceilingCm);
  }
}
async function addAsset(url,id,pos,rotation,appearance,appearance_material,appearance_materials,family,form) {
  if (!url || !/^https:\/\//.test(url)) throw new Error("Furniture asset not published on CDN");
  const gltf = await loader.loadAsync(url);
  applyVerifiedMaterials(gltf.scene,{appearance,appearance_material,
                                    appearance_materials,family,form});
  const root = new THREE.Group();
  root.name = id;
  root.add(gltf.scene);
  gltf.scene.traverse(child=>{
    if(child.isMesh) { child.castShadow=true; child.receiveShadow=true; }
  });
  root.position.set(toM(pos[0]),toM(pos[2]),-toM(pos[1]));
  root.rotation.y = (Number(rotation||0) * Math.PI / 180);
  world.add(root);
  world.userData.furnitureRoots.push(root);
}
function fillItems(rows) {
  list.replaceChildren();
  for (const it of rows) {
    const li=document.createElement("li");
    const left=document.createElement("span");
    left.textContent=it.id;
    const right=document.createElement("small");
    right.textContent=it.family + " / " + it.form;
    li.append(left,right);list.append(li);
  }
  if (!rows.length) {
    const li=document.createElement("li");
    li.textContent="No furniture yet — ask your agent to add an item.";
    list.append(li);
  }
}
async function loadViewer() {
  try {
    setupThree();
    const parts=location.pathname.split("/").filter(Boolean);
    const handle=parts[1];
    const viewerToken = new URLSearchParams(location.hash.slice(1)).get("v");
      if (!viewerToken) throw new Error("This view requires a fresh link from your Agent.");
      const response=await fetch("/api/view/"+encodeURIComponent(handle), {
        cache:"no-store", headers:{"X-Viewer-Capability":viewerToken}
      });
      const doc=await response.json();
      if(!response.ok || !doc.ok)throw new Error(doc.error?.message || "Draft has expired or no longer exists");
      const layout=doc.layout;
      const rows=doc.solution?.items||[];
      const label=doc.title||"Interior";
      title.textContent=label.replaceAll("_"," ");
      sceneTitle.textContent=label;
      roomType.textContent=layout.parameters?.room_function || "Room";
      const outline=Array.isArray(layout?.outline_cm)?layout.outline_cm:[];
      if(outline.length >= 3) {
        const xs=outline.map(p=>Number(p[0])), ys=outline.map(p=>Number(p[1]));
        if([...xs,...ys].every(Number.isFinite)) {
          roomFootprint.textContent=((Math.max(...xs)-Math.min(...xs))/100).toFixed(2)
            +" × "+((Math.max(...ys)-Math.min(...ys))/100).toFixed(2)+" m (bounding rectangle)";
        }
      }
      const missing=Array.isArray(doc.unmet_requirements)?doc.unmet_requirements:[];
      designStatus.textContent=doc.completion==="room_shell_only"
        ?"Room shell only" : doc.completion==="partially_furnished"
        ?"Partially furnished":doc.completion==="furnished_scene"
        ?"Furnishing placed":"Design status not verified";
      loadWarning.textContent=missing.length
        ?"Not yet included: "+missing.slice(0,6).join(", "):"";
      count.textContent=rows.length;
      expiry.textContent=new Date(doc.expires_at).toLocaleString();
      fillItems(rows);
      planLayout = layout;
      planItems = rows;
      selectedFurnitureKey = "";
      const provisional=Array.isArray(doc.assumptions) ? doc.assumptions.slice(0,6) : [];
      description.textContent=(rows.length
        ? "Browse your AI-designed arrangement in 3D or from above."
        : "This space is ready to be furnished by your agent.")
        + (provisional.length ? " Provisional design: " + provisional.join(" ") : "");
      roomGeometry(layout);
      const outcomes=await Promise.allSettled(rows.map(async(row,i)=>{
        setMessage("Loading furniture " + (i+1) + "/" + rows.length);
        await addAsset(row.glb_url,row.id,row.position_cm,row.rotation_deg,
                       row.appearance,row.appearance_material,
                       row.appearance_materials,row.family,row.form);
      }));
      const broken=outcomes.filter(x=>x.status==="rejected").length;
      if(broken>0) {
        loadWarning.textContent=(loadWarning.textContent?loadWarning.textContent+" | ":"")
          +broken+" of "+rows.length+" published GLB(s) failed to render. Scene incomplete.";
        designStatus.textContent="3D assets unavailable";
      }
      chooseView("interior");
      overlay.classList.add("hidden");
  } catch (e) {
    console.error("Viewer load failed",e?.message || e);
    humanError(e);
  }
}
loadViewer();
