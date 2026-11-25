import * as THREE from "three";
import {OrbitControls} from "three/addons/controls/OrbitControls.js";
import {GLTFLoader} from "three/addons/loaders/GLTFLoader.js";
const stage=document.getElementById("stage"),error=document.getElementById("error"),status=document.getElementById("status"),roomsEl=document.getElementById("rooms");
const M=n=>Number(n)/100;
function problem(s){error.textContent=s;error.style.display="block";status.textContent="Viewer unavailable";}
const handle=decodeURIComponent(location.pathname.split("/").pop()),token=new URLSearchParams(location.hash.substring(1)).get("v");
if(!/^imp_[0-9a-f]{32}$/.test(handle)||!token)problem("The read-only viewer link is missing its capability.");
else initialize().catch(e=>problem(e.message||"Unable to load whole-home"));
async function initialize(){
 const response=await fetch("/api/v2/scene/"+encodeURIComponent(handle),{headers:{"X-Viewer-Capability":token},cache:"no-store",credentials:"omit"});
 if(!response.ok)throw Error("This whole-home view is unavailable or its link has expired.");
 const data=await response.json();
 if(data.schema!=="interior.wholehome.scene.v2")throw Error("Unsupported scene version");
 document.getElementById("summary").textContent=data.rooms.length+" rooms · "+data.openings.length+" openings · "+data.items.length+" published furniture models";
 for(const room of data.rooms){const li=document.createElement("li"),name=document.createElement("span"),area=document.createElement("small");name.textContent=room.name||room.id;area.textContent=room.net_area_m2.toFixed(1)+" m²";li.append(name,area);roomsEl.append(li);}
 document.getElementById("gaps").textContent=data.asset_gaps.length?data.asset_gaps.map(x=>x.room+": "+(x.station||x.item||x.code||"asset unavailable")).join("; "):"No reported asset gaps";
 const scene=new THREE.Scene();scene.background=new THREE.Color("#e9edf0");
 const camera=new THREE.PerspectiveCamera(45,1,.05,500);
 const renderer=new THREE.WebGLRenderer({antialias:true});renderer.setPixelRatio(Math.min(devicePixelRatio||1,2));renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.shadowMap.enabled=true;stage.appendChild(renderer.domElement);
 scene.add(new THREE.HemisphereLight(0xffffff,0x97a1a7,2.5));
 const sun=new THREE.DirectionalLight(0xffffff,2.7);sun.position.set(-12,28,12);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);scene.add(sun);
 const orbit=new OrbitControls(camera,renderer.domElement);orbit.enableDamping=true;orbit.maxPolarAngle=Math.PI/2-.05;
 const pts=data.rooms.flatMap(r=>r.outline_cm),xmin=Math.min(...pts.map(x=>x[0])),xmax=Math.max(...pts.map(x=>x[0])),ymin=Math.min(...pts.map(x=>x[1])),ymax=Math.max(...pts.map(x=>x[1]));
 const mid=new THREE.Vector3(M((xmin+xmax)/2),.7,-M((ymin+ymax)/2)),radius=Math.max(M(xmax-xmin),M(ymax-ymin),4);
 camera.position.set(mid.x+radius*.9,radius*1.25,mid.z+radius*.95);orbit.target.copy(mid);orbit.update();
 const floorColors=["#c6b7a5","#b3c7c1","#d9cfba","#b8c8d0","#d0c1cb","#d3d3c2"];
 data.rooms.forEach((room,index)=>{
  const poly=new THREE.Shape();room.outline_cm.forEach(([x,y],i)=>i?poly.lineTo(M(x),M(y)):poly.moveTo(M(x),M(y)));poly.closePath();
  const mesh=new THREE.Mesh(new THREE.ShapeGeometry(poly),new THREE.MeshStandardMaterial({color:floorColors[index%floorColors.length],roughness:.8,side:THREE.DoubleSide}));
  mesh.rotation.x=-Math.PI/2;mesh.position.y=.001;mesh.name="floor_"+room.id;mesh.receiveShadow=true;scene.add(mesh);
 });
 const wallMaterial=new THREE.MeshStandardMaterial({color:"#f1eee6",roughness:.85});
 const glassMaterial=new THREE.MeshPhysicalMaterial({color:"#a7d4e1",metalness:.06,roughness:.2,transparent:true,opacity:.35,side:THREE.DoubleSide});
 function block(w,start,end,bottom,top,mat){
  if(end-start<.5||top-bottom<.5)return;
  const a=w.start_cm,b=w.end_cm,mid=(start+end)/(2*w.length_cm);
  const x=a[0]+(b[0]-a[0])*mid,y=a[1]+(b[1]-a[1])*mid;
  const brick=new THREE.Mesh(new THREE.BoxGeometry(M(end-start),M(top-bottom),M(w.thickness_cm)),mat);
  brick.position.set(M(x),M((bottom+top)/2),-M(y));
  brick.rotation.y=Math.atan2(b[1]-a[1],b[0]-a[0]);brick.castShadow=true;brick.receiveShadow=true;scene.add(brick);
 }
 for(const wall of data.walls){
  let cursor=0;
  for(const opening of wall.openings){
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
 // Geometry-only door leaves, placed at a sweep-verified open position.
 // The opening and the leaf come from the wall graph, never from a fake GLB.
 const doorMaterial=new THREE.MeshStandardMaterial({color:"#b88b59",roughness:.72});
 for(const door of (data.door_swing?.doors||[])){
  if(!door.pass||!door.selected)continue;
  const a=door.selected.hinge_cm,b=door.selected.open_to_cm,length=door.selected.leaf_width_cm;
  const mesh=new THREE.Mesh(new THREE.BoxGeometry(M(length),M(210),M(3)),doorMaterial);
  mesh.position.set(M((a[0]+b[0])/2),M(105),-M((a[1]+b[1])/2));
  mesh.rotation.y=Math.atan2(b[1]-a[1],b[0]-a[0]);
  mesh.name="door_leaf_"+door.id;mesh.castShadow=true;scene.add(mesh);
 }
 const loader=new GLTFLoader();let loaded=0,failed=0;
 await Promise.all(data.items.map(async item=>{
  try{const gltf=await loader.loadAsync(item.glb_url),p=item.position_cm;
   gltf.scene.position.set(M(p[0]),M(p[2]),-M(p[1]));gltf.scene.rotation.y=Number(item.rotation_deg||0)*Math.PI/180;
   gltf.scene.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;}});scene.add(gltf.scene);loaded++;
  }catch(e){failed++;console.warn("Published asset failed to load",item.asset_id||item.id,e);}
 }));
 function resize(){const w=stage.clientWidth,h=stage.clientHeight;renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix();}
 new ResizeObserver(resize).observe(stage);resize();
 (function render(){requestAnimationFrame(render);orbit.update();renderer.render(scene,camera);})();
 status.textContent=data.rooms.length+" rooms · "+data.openings.length+" openings · "+loaded+"/"+data.items.length+" GLBs";
 if(failed)problem(failed+" published furniture models could not be loaded. No substitute geometry was invented.");
}
