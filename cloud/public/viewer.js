import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";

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

let renderer, world, camera, orbit, perspective, ortho, current = "interior";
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
  orbit.enableDamping = true;
  orbit.dampingFactor = 0.09;
  orbit.minDistance = 0.5;
  orbit.maxDistance = 80;
  orbit.maxPolarAngle = Math.PI / 2 - 0.025;
  stage.addEventListener("contextmenu", e => e.preventDefault());
  window.addEventListener("resize", resize);
  new ResizeObserver(resize).observe(stage.parentElement);
  requestAnimationFrame(tick);
}
function resize() {
  if (!renderer) return;
  const w = stage.clientWidth || 800, h = stage.clientHeight || 550;
  renderer.setSize(w, h, false);
  perspective.aspect = w/h; perspective.updateProjectionMatrix();
  const half = Math.max(1, extent*0.8);
  ortho.left = -half * w/h; ortho.right = half*w/h;
  ortho.top = half; ortho.bottom = -half; ortho.updateProjectionMatrix();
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
    wall.visible = current==="plan" || viewLength<0.001 || wallLength<0.001
      || (dx*vx+dz*vz) <= 0.08*viewLength*wallLength;
  }
}
function tick() {
  requestAnimationFrame(tick);
  if (orbit) orbit.update();
  // A room photographed from outside must be a cutaway: the nearest walls
  // otherwise hide every loaded GLB, despite successful fetch and QA.
  syncCutawayWalls();
  if (renderer && world && camera) renderer.render(world, camera);
}
function chooseView(which) {
  if (!renderer) return;
  current = which;
  const plan = which === "plan";
  orbit.dispose();
  camera = plan ? ortho : perspective;
  orbit = new OrbitControls(camera, stage);
  orbit.enableDamping = true;
  orbit.dampingFactor = 0.09;
  orbit.minDistance = 0.5; orbit.maxDistance = 80;
  orbit.maxPolarAngle = plan ? Math.PI : Math.PI/2 - 0.025;
  if (plan) {
    camera.position.set(target.x, Math.max(5,extent * 2.2), target.z);
    camera.up.set(0, 0, -1);
  } else {
    camera.up.set(0, 1, 0);
    camera.position.set(target.x+extent*1.05, Math.max(2,extent*0.72), target.z+extent*1.25);
  }
  camera.lookAt(target);
  orbit.target.copy(target);
  orbit.update();
  btn3d.classList.toggle("active", !plan);
  btnPlan.classList.toggle("active", plan);
  btn3d.setAttribute("aria-pressed", String(!plan));
  btnPlan.setAttribute("aria-pressed", String(plan));
  resize();
}
btn3d.addEventListener("click", () => chooseView("interior"));
btnPlan.addEventListener("click", () => chooseView("plan"));

function physicalMaterial(color, roughness=0.87, opacity=1) {
  return new THREE.MeshStandardMaterial({color, roughness, metalness:0, transparent:opacity<1,
    opacity, side:THREE.DoubleSide, depthWrite:opacity>=1});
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
    const mat=physicalMaterial(surfaces.wall?.color||"#f0e7d9",0.93,0.75);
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
  }
}
async function addAsset(url,id,pos,rotation) {
  if (!url || !/^https:\/\//.test(url)) throw new Error("Furniture asset not published on CDN");
  const gltf = await loader.loadAsync(url);
  const root = new THREE.Group();
  root.name = id;
  root.add(gltf.scene);
  gltf.scene.traverse(child=>{
    if(child.isMesh) { child.castShadow=true; child.receiveShadow=true; }
  });
  root.position.set(toM(pos[0]),toM(pos[2]),-toM(pos[1]));
  root.rotation.y = (Number(rotation||0) * Math.PI / 180);
  world.add(root);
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
      const provisional=Array.isArray(doc.assumptions) ? doc.assumptions.slice(0,6) : [];
      description.textContent=(rows.length
        ? "Browse your AI-designed arrangement in 3D or from above."
        : "This space is ready to be furnished by your agent.")
        + (provisional.length ? " Provisional design: " + provisional.join(" ") : "");
      roomGeometry(layout);
      const outcomes=await Promise.allSettled(rows.map(async(row,i)=>{
        setMessage("Loading furniture " + (i+1) + "/" + rows.length);
        await addAsset(row.glb_url,row.id,row.position_cm,row.rotation_deg);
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
