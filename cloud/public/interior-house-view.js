/* Real multi-storey geometry in the SAME Interior UI. Read-only:
   NEVER invent a staircase, opening, roof, furniture or edit capability. */
(function(root){
"use strict";
const schema="interior.house.scene.v1";
const validPoint=p=>Array.isArray(p)&&p.length===2&&p.every(Number.isFinite);
function validate(data){
 if(!data||data.schema!==schema||data.scope!=="house"||data.ok!==true||
    data.status!=="geometry_validated_only"||data.full_3d_complete!==false||
    data.release_approved!==false||!Array.isArray(data.levels)||
    data.levels.length<1||data.levels.length>12)throw Error("House requires verified geometry-only contract");
 const ids=new Set();
 for(const l of data.levels){
   if(typeof l.id!=="string"||ids.has(l.id)||!Number.isFinite(l.elevation_cm)||
     !Number.isFinite(l.clear_height_cm)||!Array.isArray(l.outline_cm)||
     l.outline_cm.length<3||!l.outline_cm.every(validPoint)||
     !l.mesh?.floor||!l.mesh?.outer_walls||!Array.isArray(l.exterior_walls))
     throw Error("Missing real House storey mesh or external walls");
   ids.add(l.id);
   const meshes=[l.mesh.floor,l.mesh.outer_walls,
      ...(l.mesh.void_walls||[]).map(x=>x.mesh),
      ...(l.mesh.fixed_obstacle_volumes||[]).map(x=>x.mesh)];
   for(const m of meshes){
     if(!m||!Array.isArray(m.vertices_cm)||!Array.isArray(m.triangles)||
       !m.vertices_cm.every(p=>Array.isArray(p)&&p.length===3&&p.every(Number.isFinite))||
       !m.triangles.every(t=>Array.isArray(t)&&t.length===3&&
         t.every(i=>Number.isInteger(i)&&i>=0&&i<m.vertices_cm.length)))
       throw Error("Invalid physical House mesh");
   }
 }
 for(const c of data.vertical_connections||[]){
   if(!ids.has(c.from)||!ids.has(c.to)||c.from===c.to||
      !["stair","lift","ramp"].includes(c.kind))
      throw Error("House connector must refer to two genuine levels");
   if(c.geometry_status==="verified_straight_flight_3d"){
     const s=c.stair_geometry;
     if(c.kind!=="stair"||s?.vertical_3d_geometry_verified!==true||
        !validPoint(s.run_start_cm)||!validPoint(s.run_end_cm)||
        !Number.isFinite(s.width_cm)||s.width_cm<75||
        !Number.isInteger(s.riser_count)||s.riser_count<4||
        !Number.isFinite(s.start_elevation_cm)||
        !Number.isFinite(s.riser_height_cm)||s.riser_height_cm<=0||
        !s.mesh?.vertices_cm?.length||!s.mesh?.triangles?.length||
        !s.mesh.vertices_cm.every(p=>Array.isArray(p)&&p.length===3&&p.every(Number.isFinite))||
        !s.mesh.triangles.every(t=>Array.isArray(t)&&t.length===3&&
          t.every(i=>Number.isInteger(i)&&i>=0&&i<s.mesh.vertices_cm.length)))
       throw Error("Verified stairs require real geometry and source flight dimensions");
   }else if(c.geometry_status!=="footprint_and_landings_only"){
     throw Error("House cannot fake a 3D stair connection");
   }
 }
 return true;
}
const bounds=pts=>{
 const x=pts.map(p=>p[0]),y=pts.map(p=>p[1]);
 return {xmin:Math.min(...x),xmax:Math.max(...x),
         ymin:Math.min(...y),ymax:Math.max(...y)};
};
function flightAt(connection,p){
  if(connection?.geometry_status!=="verified_straight_flight_3d"||
     connection.stair_geometry?.vertical_3d_geometry_verified!==true)return null;
  const s=connection.stair_geometry,a=s.run_start_cm,b=s.run_end_cm,
    dx=b[0]-a[0],dy=b[1]-a[1],den=dx*dx+dy*dy;
  if(den<1)return null;
  const t=((p[0]-a[0])*dx+(p[1]-a[1])*dy)/den;
  if(t<0||t>1)return null;
  const perp=Math.abs((p[0]-a[0])*dy-(p[1]-a[1])*dx)/Math.sqrt(den);
  if(perp>Math.max(0,s.width_cm/2-17))return null;
  const riser=Math.min(s.riser_count,Math.floor(t*s.riser_count));
  const heightCm=s.start_elevation_cm+riser*s.riser_height_cm;
  return {t,heightCm,from:connection.from,to:connection.to};
}
function mount(host,data){
 validate(data);
 if(!root.InteriorNavigation||!root.InteriorUiCore||!host)throw Error("Interior shared runtime missing");
 const ui=root.InteriorUiCore,nav=root.InteriorNavigation;
 const levels=[...data.levels].sort((a,b)=>a.elevation_cm-b.elevation_cm);
 const doc=host.ownerDocument,dom=(tag,style="",label="")=>{
   const el=doc.createElement(tag);el.style.cssText=style;el.textContent=label;return el;};
 const button=(label,mode)=>{
   const b=dom("button","font:600 12px system-ui;padding:7px 10px;border:1px solid #b4c8ba;border-radius:7px;color:#23573f;background:#fff;cursor:pointer",label);
   b.type="button";b.dataset.view=mode;return b;};
 let index=0,all=false,view="plan",selected="",destroyed=false;
 let renderer=null,scene=null,camera=null,orbit=null,walk=null,raf=0,observer3d=null;
 let walkTimer=null;
 host.replaceChildren();
 const panel=dom("section","display:grid;gap:8px;min-width:0");
 panel.dataset.interiorHouse="geometry_only";
 const toolbar=dom("div","display:flex;flex-wrap:wrap;gap:6px;align-items:center");
 const floorSelect=dom("select","max-width:190px;border:1px solid #b4c8ba;padding:7px;border-radius:7px;color:#23573f;background:#fff");
 floorSelect.setAttribute("aria-label","House selected floor");
 levels.forEach(l=>{const option=dom("option","",l.name+" · "+(l.elevation_cm/100).toFixed(2)+"m");
   option.value=l.id;floorSelect.append(option);});
 const buttons=[button("2D 平面","plan"),button("3D 整栋","overview"),button("第一人称","walk")];
 const allButton=button("显示所有楼层","all");
 const stairEntry=button("从楼梯入口进入","stair-entry");
 toolbar.append(floorSelect,...buttons,allButton);
 const stage=dom("div","position:relative;height:340px;min-height:250px;background:#eef1ed;overflow:hidden;border:1px solid #bdcfc3;border-radius:10px");
 const plan=dom("canvas","width:100%;height:100%;display:block");
 plan.setAttribute("aria-label","Verified House floorplan with architectural perimeter and openings");
 const three=dom("div","position:absolute;inset:0;display:none");
 stage.append(plan,three);
 const status=dom("div","font:12px/1.5 system-ui;color:#405f4a");
 status.setAttribute("role","status");
 const walkFlights=(data.vertical_connections||[]).filter(c=>
     c.geometry_status==="verified_straight_flight_3d");
 if(walkFlights.length)toolbar.append(stairEntry);
 const caution=dom("div","padding:8px;background:#fff4df;color:#86562b;font:11px/1.5 system-ui;border-radius:7px",
   (data.saved===true?"私有建筑几何草稿已保存；": "建筑几何临时预览；")+
   (walkFlights.length?"仅已核验的直跑楼梯支持跨楼层第一人称；":"尚无真实三维踏步，跨楼层只可切换视图；")+
   "尚未完成内部房间、门窗、家具、建筑规范认证。");
 panel.append(toolbar,stage,status,caution);
 host.append(panel);
 let proj=null;
 const current=()=>levels[index];
 function inside(p,polygon){return nav.insidePolygon(p,polygon);}
 function walkable(p){
   const stair=walkFlights.some(c=>(c.from===current().id||c.to===current().id)&&flightAt(c,p));
   if(stair)return true;
   const l=current();
   return inside(p,l.outline_cm)&&!(l.voids||[]).some(v=>inside(p,v.outline_cm))&&
      !(l.fixed_obstacles||[]).some(x=>inside(p,x.outline_cm));
 }
 function updateStatus(){
   const l=current(),links=(data.vertical_connections||[])
     .filter(c=>c.from===l.id||c.to===l.id).length;
   status.textContent=(all&&view!=="plan"?"整栋 "+levels.length+" 层 · ":"")+
      l.name+" · 标高 "+(l.elevation_cm/100).toFixed(2)+"m · 地面 "+
      Number(l.floor_area_m2).toFixed(2)+"m² · "+links+" 个已核验连接足迹"+
      (data.plan_basis==="agent_concept"?" · 概念几何":
       data.plan_basis==="mixed_declared_sources"?" · 混合来源：部分概念、部分声明实测":
       " · 用户声明实测（未独立测绘复核）");
   buttons.forEach(b=>b.setAttribute("aria-pressed",String(b.dataset.view===view)));
   allButton.disabled=view!=="overview";allButton.setAttribute("aria-pressed",String(all));
 }
 function draw2d(){
   if(destroyed||view!=="plan")return;
   const w=Math.max(1,stage.clientWidth),h=Math.max(1,stage.clientHeight),
     ratio=Math.min(root.devicePixelRatio||1,2);
   plan.width=w*ratio;plan.height=h*ratio;
   const ctx=plan.getContext("2d");if(!ctx)return;
   ctx.setTransform(ratio,0,0,ratio,0,0);
   ctx.fillStyle="#edf1ee";ctx.fillRect(0,0,w,h);
   const l=current(),b=bounds(l.outline_cm);
   const margin=65,s=Math.max(.0001,Math.min((w-2*margin)/Math.max(1,b.xmax-b.xmin),
      (h-2*margin)/Math.max(1,b.ymax-b.ymin)));
   const left=(w-(b.xmax-b.xmin)*s)/2,bottom=(h-(b.ymax-b.ymin)*s)/2;
   proj={w,h,pos:p=>[left+(p[0]-b.xmin)*s,h-bottom-(p[1]-b.ymin)*s]};
   // Triangulated real floor: voids must stay physically empty.
   const mesh=l.mesh.floor;
   ctx.fillStyle="#d2e4d7";
   for(const triangle of mesh.triangles){
     const points=triangle.map(i=>proj.pos(mesh.vertices_cm[i].slice(0,2)));
     ctx.beginPath();points.forEach((p,i)=>i?ctx.lineTo(...p):ctx.moveTo(...p));
     ctx.closePath();ctx.fill();
   }
   function outline(shape,fill,stroke,dash=[]){
     const pts=(shape.outline_cm||[]).map(proj.pos);
     if(!pts.length)return;
     ctx.beginPath();pts.forEach((p,i)=>i?ctx.lineTo(...p):ctx.moveTo(...p));
     ctx.closePath();ctx.fillStyle=fill;ctx.fill();
     ctx.strokeStyle=stroke;ctx.lineWidth=2;ctx.setLineDash(dash);ctx.stroke();
     ctx.setLineDash([]);
   }
   (l.voids||[]).forEach(v=>outline(v,"#fff","#bd7154",[5,3]));
   (l.fixed_obstacles||[]).forEach(v=>outline(v,"#778e7c","#46604c"));
   ctx.beginPath();l.outline_cm.forEach((p,i)=>i?ctx.lineTo(...proj.pos(p)):ctx.moveTo(...proj.pos(p)));
   ctx.closePath();ctx.strokeStyle="#263f32";ctx.lineWidth=2;ctx.stroke();
   const picked=[...(l.voids||[]),...(l.fixed_obstacles||[])].find(x=>x.id===selected);
   let selection=null;
   if(picked){
     const b=bounds(picked.outline_cm);
     selection={position_cm:[(b.xmin+b.xmax)/2,(b.ymin+b.ymax)/2],
       extent_xy_cm:[b.xmax-b.xmin,b.ymax-b.ymin]};
   }
   ui.drawCanvasCallouts(ctx,proj,l.outline_cm,l.exterior_walls,selection);
   plan.dataset.houseLevel=l.id;
   plan.dataset.selectedStructuralItem=picked?.id||"";
   plan.dataset.outsideSegments=String(l.exterior_walls.length);
 }
 plan.addEventListener("click",ev=>{
   if(view!=="plan"||!proj)return;
   const r=plan.getBoundingClientRect(),xy=[ev.clientX-r.left,ev.clientY-r.top];
   let key="",nearest=25;
   for(const obj of [...(current().voids||[]),...(current().fixed_obstacles||[])]){
     const b=bounds(obj.outline_cm),p=proj.pos([(b.xmin+b.xmax)/2,(b.ymin+b.ymax)/2]);
     const dist=Math.hypot(xy[0]-p[0],xy[1]-p[1]);
     if(dist<nearest){nearest=dist;key=obj.id;}
   }
   selected=ui.toggleItem(selected,key);draw2d();
 });
 function stop3d(){
   if(walkTimer!==null){clearInterval(walkTimer);walkTimer=null;}
   walk?.dispose();walk=null;orbit?.dispose();orbit=null;
   observer3d?.disconnect();observer3d=null;
   if(renderer){renderer.dispose();renderer=null;}
   if(raf){cancelAnimationFrame(raf);raf=0;}
   three.replaceChildren();scene=null;camera=null;
 }
 function mesh3d(THREE,mesh,material){
   const coords=new Float32Array(mesh.vertices_cm.length*3);
   mesh.vertices_cm.forEach(([x,y,z],i)=>coords.set([x/100,z/100,-y/100],i*3));
   const geo=new THREE.BufferGeometry();geo.setAttribute("position",new THREE.BufferAttribute(coords,3));
   geo.setIndex(mesh.triangles.flat());geo.computeVertexNormals();
   return new THREE.Mesh(geo,material);
 }
 async function display3d(next,walkOptions=null){
   stop3d();
   const [THREE,{OrbitControls}]=await Promise.all([
     import("three"),import("three/addons/controls/OrbitControls.js")]);
   if(destroyed||view!==next)return;
   const r=new THREE.WebGLRenderer({antialias:true});
   renderer=r;r.setPixelRatio(Math.min(root.devicePixelRatio||1,2));
   r.outputColorSpace=THREE.SRGBColorSpace;three.append(r.domElement);
   scene=new THREE.Scene();scene.background=new THREE.Color("#edf2ef");
   scene.add(new THREE.HemisphereLight(0xffffff,0x849687,2.3));
   const sun=new THREE.DirectionalLight(0xffffff,1.5);sun.position.set(-15,27,11);scene.add(sun);
   camera=new THREE.PerspectiveCamera(46,1,.03,900);
   const shapes=(all&&next==="overview"||next==="walk"&&walkFlights.length)?levels:[current()],colliders=[];
   const mat=(color,opacity=1)=>new THREE.MeshStandardMaterial({
     color,side:THREE.DoubleSide,transparent:opacity<1,opacity,depthWrite:opacity>=1,roughness:.83});
   for(const l of shapes){
     scene.add(mesh3d(THREE,l.mesh.floor,mat("#c4d8ca")));
     for(const [block,color,opacity] of [
       [l.mesh.outer_walls,"#e8e6da",.65],
       ...(l.mesh.void_walls||[]).map(x=>[x.mesh,"#cf8f70",.9]),
       ...(l.mesh.fixed_obstacle_volumes||[]).map(x=>[x.mesh,"#768d7b",1])]){
       const obj=mesh3d(THREE,block,mat(color,opacity));scene.add(obj);
       if(l.id===current().id||next==="walk")colliders.push(obj);
     }
   }
   let renderedFlights=0;
   for(const c of data.vertical_connections||[]){
     if(c.geometry_status==="verified_straight_flight_3d"&&
        shapes.some(l=>l.id===c.from)&&shapes.some(l=>l.id===c.to)){
       scene.add(mesh3d(THREE,c.stair_geometry.mesh,mat("#b99466")));
       renderedFlights++;
       // Verified 3D treads are the user's foot heightfield, not wall collisions.
     }
   }
   r.domElement.dataset.verifiedStairFlights=String(renderedFlights);
   const b=bounds(current().outline_cm),l=current();
   const x=(b.xmin+b.xmax)/200,z=-(b.ymin+b.ymax)/200;
   const span=Math.max((b.xmax-b.xmin)/100,(b.ymax-b.ymin)/100,5);
   const high=Math.max(...shapes.map(v=>(v.elevation_cm+v.clear_height_cm)/100));
   const target=new THREE.Vector3(x,(l.elevation_cm/100+high)/2,z);
   camera.position.set(x+span*.9,high+span*.9,z+span*.85);
   orbit=new OrbitControls(camera,r.domElement);orbit.target.copy(target);
   orbit.enableDamping=true;orbit.update();
   const resize=()=>{if(destroyed||renderer!==r)return;
     const w=Math.max(1,three.clientWidth),h=Math.max(1,three.clientHeight);
     r.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix();};
   observer3d=new ResizeObserver(resize);observer3d.observe(three);resize();
   walk=nav.create(THREE,{camera,element:r.domElement,
     floorHeightM:l.elevation_cm/100,polygons:()=>[l.outline_cm],
     isWalkable:walkable,obstacles:()=>colliders,
     floorHeightAt:p=>{
       const flight=walkFlights.find(c=>
         (c.from===current().id||c.to===current().id)&&flightAt(c,p));
       if(!flight)return current().elevation_cm/100;
       return flightAt(flight,p).heightCm/100;
     },
     onMove:p=>{
       if(view!=="walk")return;
       for(const c of walkFlights){
         if(c.from!==current().id&&c.to!==current().id)continue;
         const step=flightAt(c,p);if(!step)continue;
         let nextLevel=null;
         if(step.t>=.955&&current().id===c.from)nextLevel=c.to;
         if(step.t<=.045&&current().id===c.to)nextLevel=c.from;
         if(nextLevel){const idx=levels.findIndex(x=>x.id===nextLevel);
           if(idx>=0){index=idx;floorSelect.value=nextLevel;
             updateStatus();stage.dataset.walkedBetweenStoreys="yes";}}
         break;
       }
     },
     onExit:()=>{if(view==="walk")changeView("overview");}});
   if(next==="walk"){
     if(walk.enter(walkOptions||{}))orbit.enabled=false;
     else {view="overview";updateStatus();
       status.textContent="没有经验证的可行走起点，拒绝进入虚构空间";}
   }
   // Decouple actual walking from WebGL frame rate. SwiftShader and low-end
   // phones may draw only a few frames per second, but keyboard motion must
   // still reflect elapsed time. The navigator substeps all collision rays.
   let lastWalk=performance.now();
   walkTimer=setInterval(()=>{
     const now=performance.now();
     const dt=Math.min(.25,Math.max(0,(now-lastWalk)/1000));
     lastWalk=now;
     if(!destroyed&&renderer===r&&walk?.active)walk.update(dt);
   },50);
   const loop=()=>{if(destroyed||renderer!==r)return;
     raf=requestAnimationFrame(loop);
     if(!walk?.active)orbit.update();
     renderer.render(scene,camera);};
   loop();
 }
 function changeView(next,walkOptions=null){
   if(destroyed)return;
   if(next==="walk"&&view==="walk")next="overview";
   // Set the new view BEFORE closing walk; the user-escape callback should
   // not re-enter changeView and create a second, racing WebGL renderer.
   view=next;
   if(walk?.active)walk.exit();
   plan.style.display=next==="plan"?"block":"none";
   three.style.display=next==="plan"?"none":"block";
   if(next==="plan"){stop3d();draw2d();}
   else void display3d(next,walkOptions).catch(e=>{status.textContent="3D House failed: "+(e.message||String(e));});
   updateStatus();
 }
 floorSelect.addEventListener("change",()=>{
   const idx=levels.findIndex(l=>l.id===floorSelect.value);
   if(idx<0)return;index=idx;selected="";
   // Floor switching is an explicit teleport by menu, NEVER stair traversal.
   changeView(view==="walk"?"overview":view);
 });
 buttons.forEach(b=>b.addEventListener("click",()=>changeView(b.dataset.view)));
 stairEntry.addEventListener("click",()=>{
   if(!walkFlights.length)return;
   const c=walkFlights.find(c=>c.from===current().id)||walkFlights[0];
   const idx=levels.findIndex(l=>l.id===c.from);
   if(idx<0)return;
   index=idx;selected="";floorSelect.value=c.from;
   const start=c.stair_geometry.run_start_cm;
   const end=c.stair_geometry.run_end_cm;
   const yawDeg=Math.atan2(start[0]-end[0],end[1]-start[1])*180/Math.PI;
   changeView("walk",{start,yawDeg});
 });
 allButton.addEventListener("click",()=>{if(view!=="overview")return;
   all=!all;changeView("overview");});
 const observer=new ResizeObserver(()=>{if(!destroyed&&view==="plan")draw2d();});
 observer.observe(stage);updateStatus();draw2d();
 return {setLevel(id){floorSelect.value=id;floorSelect.dispatchEvent(new Event("change"));},
   setView:changeView,
   get state(){return {level_id:current().id,view,all};},
   dispose(){destroyed=true;observer.disconnect();stop3d();host.replaceChildren();}};
}
root.InteriorHouseView=Object.freeze({validate,mount,bounds,flightAt});
})(globalThis);
