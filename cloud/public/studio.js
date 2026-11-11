import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";

// Read-only Studio. Browser fetches pre-baked GLB assets to render;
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
  renderer.toneMappingExposure = 1.35;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  world.add(new THREE.HemisphereLight(0xffffff, 0xb5aa95, 3.1));
  const sun = new THREE.DirectionalLight(0xfff4df, 2.2);
  sun.position.set(-4, 9, 6);
  sun.castShadow = true;
  sun.shadow.mapSize.set(1024, 1024);
  sun.shadow.camera.left = sun.shadow.camera.bottom = -12;
  sun.shadow.camera.right = sun.shadow.camera.top = 12;
  world.add(sun);
  const fill = new THREE.DirectionalLight(0xd5e7ff, 0.65);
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
function tick() {
  requestAnimationFrame(tick);
  if (orbit) orbit.update();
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
  const ground = new THREE.Mesh(new THREE.ShapeGeometry(shape),physicalMaterial("#c6ae8d"));
  ground.rotation.x = -Math.PI/2;
  ground.position.y = -0.015;
  ground.receiveShadow = true;
  ground.name = "interior_floor";
  world.add(ground);
  const ceilingCm = layout.parameters?.ceiling?.height_cm || 260;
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
      world.add(brick);
    }
    const mat=physicalMaterial("#f0e7d9",0.93,0.75);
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
async function loadStudio() {
  try {
    setupThree();
    const parts=location.pathname.split("/").filter(Boolean);
    const itemPage=parts[1]==="item";
    if (itemPage) {
      const assetId=parts[2];
      const res=await fetch("/api/assets/"+encodeURIComponent(assetId),{cache:"no-store"});
      const asset=await res.json();
      if(!res.ok || !asset.ok)throw new Error(asset.error?.message||"Asset not found");
      title.textContent=assetId.replaceAll("_"," ");
      sceneTitle.textContent="Single-item preview";
      description.textContent="This is a pre-generated Blender asset shown in a browser studio.";
      count.textContent="1";roomType.textContent="Individual furniture";expiry.textContent="Not applicable";
      fillItems([{id:assetId,family:"Catalog",form:"Item"}]);
      setMessage("Loading model");
      await addAsset(asset.glb_url,assetId,[0,0,0],0);
      const dims=asset.bbox_cm?.size||[100,100,100];
      extent=Math.max(...dims.map(toM),1.4);
      target=new THREE.Vector3(0,Math.max(0.2,toM(dims[2])*0.4),0);
      chooseView("interior");
    } else {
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
      count.textContent=rows.length;
      expiry.textContent=new Date(doc.expires_at).toLocaleString();
      fillItems(rows);
      description.textContent=rows.length
        ? "Browse your AI-designed arrangement in 3D or from above."
        : "This space is ready to be furnished by your agent.";
      roomGeometry(layout);
      await Promise.all(rows.map(async(row,i)=>{
        setMessage("Loading furniture " + (i+1) + "/" + rows.length);
        await addAsset(row.glb_url,row.id,row.position_cm,row.rotation_deg);
      }));
      chooseView("interior");
    }
    overlay.classList.add("hidden");
  } catch (e) {
    console.error("Studio load failed",e?.message || e);
    humanError(e);
  }
}
loadStudio();
