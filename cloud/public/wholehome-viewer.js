import * as THREE from "three";
import {OrbitControls} from "three/addons/controls/OrbitControls.js";
import {GLTFLoader} from "three/addons/loaders/GLTFLoader.js";
import "./interior-ui-core.js";
import "./interior-navigation.js";

const UI=globalThis.InteriorUiCore;
const stage=document.getElementById("stage");
const error=document.getElementById("error");
const status=document.getElementById("status");
const roomsEl=document.getElementById("rooms");
const planOverlay=document.getElementById("planDimensions");
const buttons={plan:document.getElementById("planView"),
  overview:document.getElementById("birdView"),walk:document.getElementById("walkView")};
const M=n=>Number(n)/100;
const SVG="http://www.w3.org/2000/svg";
const handle=decodeURIComponent(location.pathname.split("/").pop());
const token=new URLSearchParams(location.hash.substring(1)).get("v");
function problem(s){error.textContent=s;error.style.display="block";status.textContent="3D 查看器不可用";}
if(!/^imp_[0-9a-f]{32}$/.test(handle)||!token)
  problem("该链接缺少只读访问凭证。请从 ChatGPT 中重新打开全屋设计。");
else initialize().catch(e=>problem(e.message||"无法加载全屋设计"));

async function initialize(){
 const response=await fetch("/api/v2/scene/"+encodeURIComponent(handle),{
   headers:{"X-Viewer-Capability":token},cache:"no-store",credentials:"omit"});
 if(!response.ok)throw Error("无法读取全屋项目，或只读链接已经过期。请重新获取查看链接。");
 const data=await response.json();
 if(data.schema!=="interior.wholehome.scene.v2")throw Error("当前场景数据版本不兼容");
 if(!Array.isArray(data.rooms)||!data.rooms.length||!Array.isArray(data.walls)||
    !Array.isArray(data.items))throw Error("全屋场景缺少必要的结构数据");
 document.getElementById("summary").textContent=data.rooms.length+
  " 间房间 · "+(data.openings||[]).length+" 处门窗 · "+data.items.length+" 件已发布家具模型";
 for(const room of data.rooms){
   const li=document.createElement("li"),name=document.createElement("span"),area=document.createElement("small");
   name.textContent=room.name||room.id;
   area.textContent=Number(room.net_area_m2).toFixed(1)+" ㎡";
   li.append(name,area);roomsEl.append(li);
 }
 const roomLabels={kitchen:"厨房",bathroom:"卫生间",living:"客厅",dining:"餐厅",bedroom:"卧室"};
 const assetLabels={sink:"水槽",cooking:"灶具",cooktop:"灶具",faucet:"水龙头",countertop:"台面"};
 document.getElementById("gaps").textContent=(data.asset_gaps||[]).length?
   data.asset_gaps.map(x=>(roomLabels[x.room]||x.room||"空间")+": "+
    (assetLabels[x.station]||assetLabels[x.item]||x.station||x.item||x.code||"模型暂不可用")).join("; "):
   "暂无模型缺口";
 const scene=new THREE.Scene();scene.background=new THREE.Color("#e9edf0");
 const camera3d=new THREE.PerspectiveCamera(45,1,.05,500);
 const floorCamera=new THREE.OrthographicCamera(-5,5,5,-5,.01,600);
 let camera=camera3d,orbit,mode="overview",selectedKey="",walk=null,lastDown=null;
 const colliders=[],clock=new THREE.Clock();
 const renderer=new THREE.WebGLRenderer({antialias:true});
 renderer.setPixelRatio(Math.min(devicePixelRatio||1,2));
 renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.shadowMap.enabled=true;
 renderer.shadowMap.type=THREE.PCFSoftShadowMap;
 stage.appendChild(renderer.domElement);
 scene.add(new THREE.HemisphereLight(0xffffff,0x97a1a7,2.5));
 const sun=new THREE.DirectionalLight(0xffffff,2.7);
 sun.position.set(-12,28,12);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);scene.add(sun);

 const coords=data.rooms.flatMap(r=>r.outline_cm||[]);
 if(!coords.length)throw Error("全屋场景缺少真实的平面轮廓");
 const xmin=Math.min(...coords.map(p=>p[0])),xmax=Math.max(...coords.map(p=>p[0]));
 const ymin=Math.min(...coords.map(p=>p[1])),ymax=Math.max(...coords.map(p=>p[1]));
 const mid=new THREE.Vector3(M((xmin+xmax)/2),.7,-M((ymin+ymax)/2));
 const radius=Math.max(M(xmax-xmin),M(ymax-ymin),4);
 const overviewPosition=new THREE.Vector3(mid.x+radius*.9,radius*1.25,mid.z+radius*.95);
 camera3d.position.copy(overviewPosition);
 const floorColors=["#c6b7a5","#b3c7c1","#d9cfba","#b8c8d0","#d0c1cb","#d3d3c2"];
 for(const [i,room] of data.rooms.entries()){
   const poly=new THREE.Shape();
   room.outline_cm.forEach(([x,y],n)=>n?poly.lineTo(M(x),M(y)):poly.moveTo(M(x),M(y)));
   poly.closePath();
   const floor=new THREE.Mesh(new THREE.ShapeGeometry(poly),
     new THREE.MeshStandardMaterial({color:floorColors[i%floorColors.length],roughness:.8,side:THREE.DoubleSide}));
   floor.rotation.x=-Math.PI/2;floor.position.y=.001;floor.name="floor_"+room.id;
   floor.receiveShadow=true;scene.add(floor);
 }
 const wallMaterial=new THREE.MeshStandardMaterial({color:"#f1eee6",roughness:.85});
 const glassMaterial=new THREE.MeshPhysicalMaterial({color:"#a7d4e1",metalness:.06,roughness:.2,
   transparent:true,opacity:.35,side:THREE.DoubleSide});
 function block(w,start,end,bottom,top,material){
   if(end-start<.5||top-bottom<.5)return;
   const a=w.start_cm,b=w.end_cm,t=(start+end)/(2*w.length_cm);
   const x=a[0]+(b[0]-a[0])*t,y=a[1]+(b[1]-a[1])*t;
   const mesh=new THREE.Mesh(
     new THREE.BoxGeometry(M(end-start),M(top-bottom),M(w.thickness_cm)),material);
   mesh.position.set(M(x),M((bottom+top)/2),-M(y));
   mesh.rotation.y=Math.atan2(b[1]-a[1],b[0]-a[0]);
   mesh.castShadow=true;mesh.receiveShadow=true;scene.add(mesh);colliders.push(mesh);
 }
 for(const wall of data.walls){
   let cursor=0;
   for(const opening of wall.openings||[]){
     const start=opening.offset_cm,end=start+opening.width_cm;
     block(wall,cursor,start,0,data.ceiling_height_cm,wallMaterial);
     block(wall,start,end,0,opening.sill_cm,wallMaterial);
     block(wall,start,end,opening.sill_cm+opening.height_cm,data.ceiling_height_cm,wallMaterial);
     if(opening.type==="window"||opening.type==="french_window")
       block(wall,start,end,opening.sill_cm,opening.sill_cm+opening.height_cm,glassMaterial);
     cursor=end;
   }
   block(wall,cursor,wall.length_cm,0,data.ceiling_height_cm,wallMaterial);
 }
 const doorMaterial=new THREE.MeshStandardMaterial({color:"#b88b59",roughness:.72});
 for(const door of data.door_swing?.doors||[]){
   if(!door.pass||!door.selected)continue;
   const a=door.selected.hinge_cm,b=door.selected.open_to_cm,len=door.selected.leaf_width_cm;
   const leaf=new THREE.Mesh(new THREE.BoxGeometry(M(len),M(210),M(3)),doorMaterial);
   leaf.position.set(M((a[0]+b[0])/2),M(105),-M((a[1]+b[1])/2));
   leaf.rotation.y=Math.atan2(b[1]-a[1],b[0]-a[0]);
   leaf.name="door_leaf_"+door.id;leaf.castShadow=true;scene.add(leaf);colliders.push(leaf);
 }

 const polygons=()=>data.rooms.map(r=>r.outline_cm).filter(p=>Array.isArray(p)&&p.length>=3);
 walk=globalThis.InteriorNavigation.create(THREE,{
   camera:camera3d,element:renderer.domElement,polygons,obstacles:()=>colliders,
   onExit:()=>{if(mode==="walk")setView("overview");},
 });
 function project2d(p){
   floorCamera.updateMatrixWorld();
   const v=new THREE.Vector3(M(p[0]),.015,-M(p[1])).project(floorCamera);
   return [(v.x+1)*stage.clientWidth/2,(1-v.y)*stage.clientHeight/2];
 }
 function addSvg(tag,attrs,parent=planOverlay){
   const el=document.createElementNS(SVG,tag);
   for(const [key,value] of Object.entries(attrs))el.setAttribute(key,String(value));
   parent.appendChild(el);return el;
 }
 function renderDimensions(){
   if(mode!=="plan")return;
   const w=stage.clientWidth,h=stage.clientHeight;
   if(!w||!h)return;
   planOverlay.setAttribute("viewBox",`0 0 ${w} ${h}`);
   planOverlay.replaceChildren();
   const dim=UI.perimeterLabels(data.site_outline_cm||coords,data.walls,project2d,
       {offsetPx:22,minPixels:30});
   const occupied=[];
   function label(text,x,y){
     const width=Math.max(54,text.length*6.2+14),height=20;
     const box={l:x-width/2,r:x+width/2,t:y-height/2,b:y+height/2};
     if(occupied.some(other=>other.l<box.r+5&&other.r+5>box.l&&
                           other.t<box.b+5&&other.b+5>box.t))return false;
     occupied.push(box);
     addSvg("rect",{x:box.l,y:box.t,width,height,rx:5,fill:"#fffefa",stroke:"#c2c8c0"});
     const t=addSvg("text",{x,y:y+4,"text-anchor":"middle",fill:"#344c3d",
         "font-size":11,"font-family":"system-ui"});
     t.textContent=text;return true;
   }
   const lenLabel=UI.perimeterSegments(data.site_outline_cm||coords,data.walls);
   // Overall envelope measurements remain visible at all zoom levels.
   const envelope=[
     {a:[xmin,ymin],b:[xmax,ymin],text:((xmax-xmin)/100).toFixed(2)+" m"},
     {a:[xmin,ymin],b:[xmin,ymax],text:((ymax-ymin)/100).toFixed(2)+" m"}];
   for(const e of envelope){
     const a=project2d(e.a),b=project2d(e.b);
     const x=(a[0]+b[0])/2,y=(a[1]+b[1])/2;
     const offset=e.a[1]===e.b[1]?36:-36;
     if(e.a[1]===e.b[1])label(e.text,x,y+offset);
     else label(e.text,x+offset,y);
   }
   for(const row of dim){
     if(!label(row.text,row.pos[0],row.pos[1]))continue;
     addSvg("line",{x1:row.line[0][0],y1:row.line[0][1],
       x2:row.line[1][0],y2:row.line[1][1],stroke:"#638071","stroke-width":1});
   }
   for(const item of data.items){
     if(!Array.isArray(item.position_cm))continue;
     const [cx,cy]=project2d(item.position_cm);
     addSvg("circle",{cx,cy,r:0.5,fill:"none",
       "data-item-key":UI.itemKey(item.room_id,item.id)});
   }
   if(selectedKey){
     const item=data.items.find(it=>UI.itemKey(it.room_id,it.id)===selectedKey);
     if(item&&Array.isArray(item.position_cm)){
       const size=UI.itemSize(item);
       if(size){
         const xy=project2d(item.position_cm),labelText=
           (size.source==="footprint"?"占用 ":"")+size.width_cm.toFixed(1)+" × "+
            size.depth_cm.toFixed(1)+" cm";
         const labelX=Math.min(w-75,Math.max(75,xy[0]+35));
         const labelY=Math.max(35,Math.min(h-25,xy[1]-32));
         addSvg("line",{x1:xy[0],y1:xy[1],x2:labelX,y2:labelY,stroke:"#2a6543","stroke-width":1.3});
         label(labelText,labelX,labelY);
       }
     }
   }
   planOverlay.dataset.measuredFurnitureCount=selectedKey?"1":"0";
   planOverlay.dataset.perimeterSegmentCount=String(lenLabel.length);
 }
 function fitPlan(){
   const width=Math.max(1,stage.clientWidth),height=Math.max(1,stage.clientHeight);
   const aspect=width/height;
   const half=Math.max((M(ymax-ymin)+2.4)/2,
     (M(xmax-xmin)+2.4)/(2*aspect),2);
   floorCamera.left=-half*aspect;floorCamera.right=half*aspect;
   floorCamera.top=half;floorCamera.bottom=-half;floorCamera.updateProjectionMatrix();
 }
 function resize(){
   const w=Math.max(1,stage.clientWidth),h=Math.max(1,stage.clientHeight);
   renderer.setSize(w,h,false);
   camera3d.aspect=w/h;camera3d.updateProjectionMatrix();
   if(mode==="plan")fitPlan();
   renderDimensions();
 }
 function connectOrbit(view){
   orbit?.dispose();
   camera=view==="plan"?floorCamera:camera3d;
   orbit=new OrbitControls(camera,renderer.domElement);
   orbit.enableDamping=true;orbit.enableRotate=view!=="plan";
   orbit.maxPolarAngle=view==="plan"?Math.PI:Math.PI/2-.05;
   orbit.target.copy(mid);
   orbit.addEventListener("change",()=>{if(mode==="plan")renderDimensions();});
   orbit.update();
 }
 function setView(view){
   if(view==="walk"){
     if(mode==="plan")setView("overview");
     if(walk?.active)return;
     camera=camera3d;
     if(!walk.enter()) {problem("没有可确认的可行走室内起点");return;}
     mode="walk";orbit.enabled=false;
   }else{
     const previous=mode;mode=view;
     if(previous==="walk"&&walk?.active)walk.exit();
     if(view==="plan"){
       camera=floorCamera;floorCamera.up.set(0,0,-1);
       floorCamera.position.set(mid.x,Math.max(16,radius*2),mid.z);
       floorCamera.lookAt(mid);
       fitPlan();
     }else{
       camera=camera3d;camera.up.set(0,1,0);
       camera3d.position.copy(overviewPosition);
       camera3d.lookAt(mid);
     }
     connectOrbit(view);
   }
   for(const [name,button] of Object.entries(buttons))
     button.setAttribute("aria-pressed",String(mode===name));
   // SVGElement.hidden is not consistently reflected to the HTML attribute.
   planOverlay.toggleAttribute("hidden",mode!=="plan");
   planOverlay.setAttribute("aria-hidden",String(mode!=="plan"));
   resize();
 }
 for(const [name,button] of Object.entries(buttons))
   button.addEventListener("click",()=>setView(name==="walk"&&mode==="walk"?"overview":name));
 renderer.domElement.addEventListener("pointerdown",ev=>{
   if(mode==="plan"&&ev.isPrimary)lastDown=[ev.clientX,ev.clientY];
 });
 renderer.domElement.addEventListener("pointerup",ev=>{
   if(mode!=="plan"||!lastDown)return;
   const prev=lastDown;lastDown=null;
   if(Math.hypot(prev[0]-ev.clientX,prev[1]-ev.clientY)>7)return;
   const box=renderer.domElement.getBoundingClientRect();
   let chosen="",best=25;
   for(const item of data.items){
     if(!Array.isArray(item.position_cm))continue;
     const xy=project2d(item.position_cm),dist=Math.hypot(
       xy[0]-(ev.clientX-box.left),xy[1]-(ev.clientY-box.top));
     if(dist<best){best=dist;chosen=UI.itemKey(item.room_id,item.id);}
   }
   selectedKey=UI.toggleItem(selectedKey,chosen);renderDimensions();
 });
 new ResizeObserver(resize).observe(stage);
 setView("overview");
 (function frame(){
   requestAnimationFrame(frame);
   const dt=clock.getDelta();
   if(walk?.active)walk.update(dt);else orbit?.update();
   renderer.render(scene,camera);
 })();
 status.dataset.renderStarted="yes";

 const loader=new GLTFLoader(),items=data.items;let loaded=0,failed=0,next=0;
 function progress(){
   status.textContent=data.rooms.length+" 间房间 · "+(data.openings||[]).length+
    " 处门窗 · 家具模型 "+(loaded+failed)+"/"+items.length+
    (failed?" · "+failed+" 件加载失败":"");
 }
 progress();
 async function loadOne(item){
   try{
     const gltf=await Promise.race([
       loader.loadAsync(item.glb_url),
       new Promise((_,reject)=>setTimeout(()=>reject(Error("asset_timeout")),20000)),
     ]);
     const pos=item.position_cm;
     gltf.scene.position.set(M(pos[0]),M(pos[2]),-M(pos[1]));
     gltf.scene.rotation.y=Number(item.rotation_deg||0)*Math.PI/180;
     gltf.scene.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;}});
     gltf.scene.userData.itemKey=UI.itemKey(item.room_id,item.id);
     scene.add(gltf.scene);colliders.push(gltf.scene);loaded++;
   }catch(e){failed++;console.warn("GLB model loading failed",item.asset_id||item.id,e);}
   progress();
 }
 await Promise.all(Array.from({length:Math.min(4,items.length)},async()=>{
   while(next<items.length)await loadOne(items[next++]);
 }));
 if(failed){error.textContent=failed+" 件已发布的模型加载失败，没有生成虚假替代模型。";
   error.style.display="block";}
}
