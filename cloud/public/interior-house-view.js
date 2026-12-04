/* Verified multi-storey geometry in the SAME Interior UI.
   Architectural revisions persist via authorized unified tools; still do
   not invent any roof, furniture, window or stair certification. */
(function(root){
"use strict";
const schema="interior.house.scene.v1";
const validPoint=p=>Array.isArray(p)&&p.length===2&&p.every(Number.isFinite);
function validate(data){
 if(!data||data.schema!==schema||!["house","room","home","project"].includes(data.scope)||data.ok!==true||
    data.status!=="geometry_validated_only"||data.full_3d_complete!==false||
    data.release_approved!==false||!Array.isArray(data.levels)||
    data.levels.length<1||data.levels.length>12||(data.scope!=="house"&&data.levels.length!==1))throw Error("House requires verified geometry-only contract");
 const ids=new Set();
 for(const l of data.levels){
   if(typeof l.id!=="string"||ids.has(l.id)||!Number.isFinite(l.elevation_cm)||
     !Number.isFinite(l.clear_height_cm)||!Array.isArray(l.outline_cm)||
     l.outline_cm.length<3||!l.outline_cm.every(validPoint)||
     !l.mesh?.floor||!l.mesh?.outer_walls||!Array.isArray(l.exterior_walls))
     throw Error("Missing real House storey mesh or external walls");
   ids.add(l.id);
   const meshes=[l.mesh.floor,l.mesh.outer_walls,
      ...(l.mesh.partitions||[]).map(x=>x.mesh),
      ...(l.mesh.void_walls||[]).map(x=>x.mesh),
      ...(l.mesh.fixed_obstacle_volumes||[]).map(x=>x.mesh)];
   for(const part of l.mesh.partitions||[]){
     if(!Number.isFinite(part.thickness_cm)||part.thickness_cm<=0||!Array.isArray(part.solid_spans_cm)||!part.solid_spans_cm.every(s=>Array.isArray(s)&&s.length===2&&s.every(validPoint)))throw Error("Invalid House partition spans");
   }
   if(!Array.isArray(l.furniture||[])||(l.furniture||[]).length>40||!Array.isArray(l.fixtures||[])||(l.fixtures||[]).length>40)throw Error("Invalid furniture list");
   for(const item of [...(l.furniture||[]),...(l.fixtures||[])]){
     if(typeof item.asset_id!=="string"||typeof item.glb_url!=="string"||
       !/^https:\/\/vlwyg51hasygvszb\.public\.blob\.vercel-storage\.com\/interior\/[A-Za-z0-9_.\/-]+\.glb$/.test(item.glb_url)||
       !Array.isArray(item.position_cm)||item.position_cm.length!==3||!item.position_cm.every(Number.isFinite)||
       !Number.isFinite(item.rotation_deg)||!Array.isArray(item.footprint_cm)||item.footprint_cm.length!==4||!item.footprint_cm.every(validPoint))throw Error("Invalid published furniture scene");
   }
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
      !["stair","lift","ramp"].includes(c.kind)||
      !["footprint_and_landings_only",
         "parametric_stair_treads_geometry_verified"].includes(c.geometry_status))
      throw Error("House cannot fake a 3D stair connection");
   if(c.geometry_status==="parametric_stair_treads_geometry_verified"){
     const s=c.stair_run;
     if(!s||s.kind!=="straight_stair"||s.code_compliance_verified!==false||
        !validPoint(s.start_cm)||!validPoint(s.end_cm)||
        !Number.isFinite(s.width_cm)||s.width_cm<80||
        !Number.isInteger(s.riser_count)||!s.mesh?.vertices_cm||
        !Array.isArray(s.mesh.triangles)||
        !s.mesh.vertices_cm.every(p=>Array.isArray(p)&&p.length===3&&p.every(Number.isFinite))||
        !s.mesh.triangles.every(t=>Array.isArray(t)&&t.length===3&&t.every(
           i=>Number.isInteger(i)&&i>=0&&i<s.mesh.vertices_cm.length)))
       throw Error("House stair meshes must derive from real geometry");
   }else if(c.stair_run!=null){
     throw Error("A footprint-only connector cannot carry stair treads");
   }
 }
 return true;
}
const bounds=pts=>{
 const x=pts.map(p=>p[0]),y=pts.map(p=>p[1]);
 return {xmin:Math.min(...x),xmax:Math.max(...x),
         ymin:Math.min(...y),ymax:Math.max(...y)};
};
const HOUSE_WORDS={
 en:{plan:"2D Plan",overview:"3D Overview",walk:"First-person",all:"Show all floors",stairs:"Enter verified stairs",caution:"Architectural geometry only: ",realStairs:"Verified stair treads and inter-floor camera path. ",footprintStairs:"Connector footprints only; no inter-floor walking. ",limits:"Authored partitions and openings use physical geometry; floor furniture and installed fixtures use published models. Egress, operating door hardware, installation certification, rails and building-code compliance are not verified.",floors:"Building · {n} floors · ",level:" · Elevation ",area:"m · Floor ",links:" verified connector footprints",concept:" · Concept geometry",mixed:" · Mixed concept and declared measurements",measured:" · User-declared measurements (not independently surveyed)",steps:" steps",noStart:"No verified walkable starting point",loading:"Published GLB: {loaded}/{total} loaded, {failed} failed",failed:"3D House failed: "},
 zh:{plan:"2D 平面",overview:"3D 鸟瞰",walk:"第一人称",all:"显示所有楼层",stairs:"沿已验证楼梯进入",caution:"仅建筑几何验证：",realStairs:"明确参数化楼梯已有实体踏步与跨层相机路径；",footprintStairs:"楼梯仍只有连接足迹，不能跨层行走；",limits:"已声明的室内隔墙和洞口按实体几何展示；家具及明确安装的配件使用已发布模型；疏散、门窗活动五金、安装认证、扶手及当地建筑规范未获验证。",floors:"整栋 {n} 层 · ",level:" · 标高 ",area:"m · 地面 ",links:" 个已核验连接足迹",concept:" · 概念几何",mixed:" · 混合来源：部分概念、部分声明实测",measured:" · 用户声明实测（未独立测绘复核）",steps:" 级",noStart:"没有经验证的可行走起点，拒绝进入虚构空间",loading:"已发布 GLB：{loaded}/{total} 已加载，{failed} 失败",failed:"3D 加载失败："}
};
HOUSE_WORDS.de={"plan":"2D-Grundriss","overview":"3D-Übersicht","walk":"Ich-Perspektive","all":"Alle Geschosse","stairs":"Geprüfte Treppe betreten","caution":"Nur geprüfte Geometrie: ","realStairs":"Geprüfte Stufen und geschossübergreifender Kamerapfad. ","footprintStairs":"Nur Verbindungsflächen; kein Geschosswechsel zu Fuss. ","limits":"Trennwände, Öffnungen und Möbel entsprechen den geprüften Daten. Fluchtwege, bewegliche Türbeschläge, Installation, Geländer und Bauvorschriften sind nicht zertifiziert.","floors":"Gebäude · {n} Geschosse · ","level":" · Höhe ","area":"m · Fläche ","links":" geprüfte Verbindungen","concept":" · Konzeptgeometrie","mixed":" · Konzept und deklarierte Messungen","measured":" · Vom Nutzer angegebene Masse (nicht unabhängig vermessen)","steps":" Stufen","noStart":"Kein geprüfter begehbarer Startpunkt","loading":"GLB: {loaded}/{total} geladen, {failed} Fehler","failed":"3D fehlgeschlagen: "};
HOUSE_WORDS.fr={"plan":"Plan 2D","overview":"Vue 3D","walk":"Vue subjective","all":"Tous les niveaux","stairs":"Emprunter l’escalier vérifié","caution":"Géométrie vérifiée uniquement : ","realStairs":"Marches et trajet entre niveaux vérifiés. ","footprintStairs":"Emprises de liaison uniquement ; pas de déplacement entre niveaux. ","limits":"Cloisons, ouvertures et mobilier suivent les données vérifiées. Évacuation, quincaillerie mobile, installation, garde-corps et normes du bâtiment non certifiés.","floors":"Bâtiment · {n} niveaux · ","level":" · Altitude ","area":"m · Surface ","links":" liaisons vérifiées","concept":" · Géométrie conceptuelle","mixed":" · Concept et mesures déclarées","measured":" · Mesures déclarées par l’utilisateur (non relevées indépendamment)","steps":" marches","noStart":"Aucun point de départ praticable vérifié","loading":"GLB : {loaded}/{total} chargés, {failed} échecs","failed":"Échec 3D : "};
function mount(host,data,locale="en"){
 let lang=HOUSE_WORDS[locale]?locale:"en";
 const t=(k,args={})=>HOUSE_WORDS[lang][k].replace(/\{(\w+)\}/g,(_,n)=>String(args[n]??""));
 let assetProgress=null;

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
 let stairEntry=null;
 let renderer=null,scene=null,camera=null,orbit=null,walk=null,raf=0,observer3d=null;
 let rendererGeneration=0;
 host.replaceChildren();
 const panel=dom("section","display:grid;gap:8px;min-width:0");
 panel.dataset.interiorHouse="geometry_only";
 const toolbar=dom("div","display:flex;flex-wrap:wrap;gap:6px;align-items:center");
 const floorSelect=dom("select","max-width:190px;border:1px solid #b4c8ba;padding:7px;border-radius:7px;color:#23573f;background:#fff");
 floorSelect.dataset.interiorFloor="";floorSelect.setAttribute("aria-label","House selected floor");
 levels.forEach(l=>{const option=dom("option","",l.name+" · "+(l.elevation_cm/100).toFixed(2)+"m");
   option.value=l.id;floorSelect.append(option);});
 const buttons=[button(t("plan"),"plan"),button(t("overview"),"overview"),button(t("walk"),"walk")];
 const allButton=button(t("all"),"all");
 const stairButton=button(t("stairs"),"stairs");
 toolbar.append(floorSelect,...buttons,allButton,stairButton);
 const stage=dom("div","position:relative;height:340px;min-height:250px;background:#eef1ed;overflow:hidden;border:1px solid #bdcfc3;border-radius:10px");
 const plan=dom("canvas","width:100%;height:100%;display:block");
 plan.setAttribute("aria-label","Verified House floorplan with architectural perimeter and openings");
 const three=dom("div","position:absolute;inset:0;display:none");
 stage.append(plan,three);
 const status=dom("div","font:12px/1.5 system-ui;color:#405f4a");
 status.setAttribute("role","status");
 const trueFlights=(data.vertical_connections||[]).filter(c=>c.stair_run&&
    c.geometry_status==="parametric_stair_treads_geometry_verified");
 const assetStatus=dom("div","font:12px/1.5 system-ui;color:#405f4a");
 assetStatus.setAttribute("role","status");assetStatus.dataset.houseAssetStatus="";
 const caution=dom("div","padding:8px;background:#fff4df;color:#86562b;font:11px/1.5 system-ui;border-radius:7px",
   t("caution")+t(trueFlights.length?"realStairs":"footprintStairs")+t("limits"));
 panel.append(toolbar,stage,status,assetStatus,caution);
 host.append(panel);
 let proj=null;
 const current=()=>levels[index];
 const byId=new Map(levels.map(l=>[l.id,l]));
 function inside(p,polygon){return nav.insidePolygon(p,polygon);}
 function partitionClear(l,p){
   return !(l.mesh.partitions||[]).some(w=>w.solid_spans_cm.some(([a,b])=>{
     const dx=b[0]-a[0],dy=b[1]-a[1],d=dx*dx+dy*dy;
     const t=d?Math.max(0,Math.min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/d)):0;
     return Math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dy)<w.thickness_cm/2+25;
   }));
 }
 function furnitureClear(l,p){
   return ![...(l.furniture||[]),...(l.fixtures||[]).filter(x=>x.blocks_walk===true)].some(item=>{
     const poly=item.footprint_cm;
     return inside(p,poly)||poly.some((a,i)=>{
       const b=poly[(i+1)%poly.length],dx=b[0]-a[0],dy=b[1]-a[1];
       const t=Math.max(0,Math.min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/(dx*dx+dy*dy||1)));
       return Math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dy)<25;
     });
   });
 }
 function onFloor(l,p){
   return furnitureClear(l,p)&&partitionClear(l,p)&&inside(p,l.outline_cm)&&!(l.voids||[]).some(v=>inside(p,v.outline_cm))&&
      !(l.fixed_obstacles||[]).some(x=>inside(p,x.outline_cm));
 }
 function stairPoint(p,c){
   const s=c.stair_run;if(!s)return null;
   const dx=s.end_cm[0]-s.start_cm[0],dy=s.end_cm[1]-s.start_cm[1];
   const len2=dx*dx+dy*dy;
   if(len2<1)return null;
   const raw=((p[0]-s.start_cm[0])*dx+(p[1]-s.start_cm[1])*dy)/len2;
   if(raw<0||raw>1)return null;
   const sideways=Math.abs((p[0]-s.start_cm[0])*dy-
                           (p[1]-s.start_cm[1])*dx)/Math.sqrt(len2);
   // Require true 50cm clearance in the stair's 80–220cm width.
   if(sideways>s.width_cm/2-25)return null;
   return {t:raw,c,s,sideways};
 }
 function stairAt(p){
   for(const c of trueFlights){
     if(c.from!==current().id && c.to!==current().id)continue;
     const loc=stairPoint(p,c);
     if(loc)return loc;
   }
   return null;
 }
 function walkable(p){
   return onFloor(current(),p)||Boolean(stairAt(p));
 }
 function groundHeightAt(p){
   const loc=stairAt(p);
   if(loc){
     // Shoe height follows the top surface of the actual discrete tread
     // meshes, rather than a fictional continuous ramp cutting through steps.
     // At t=0 the walker stands on the true lower landing.
     const count=loc.s.riser_count;
     const step=loc.t<=0?0:Math.min(count,Math.ceil(loc.t*count));
     return loc.s.bottom_elevation_cm+
            (loc.s.top_elevation_cm-loc.s.bottom_elevation_cm)*step/count;
   }
   return onFloor(current(),p)?current().elevation_cm:NaN;
 }
 function positionChanged(p,height){
   const loc=stairAt(p);
   if(!loc)return;
   const other=loc.c.from===current().id?loc.c.to:loc.c.from;
   const target=byId.get(other);if(!target)return;
   const end=loc.c.to===other?loc.t:1-loc.t;
   if(end<.985||!onFloor(target,p)||Math.abs(height-target.elevation_cm)>12)return;
   index=levels.findIndex(l=>l.id===other);
   floorSelect.value=other;
   updateStatus(); // continuous vertical travel, no view switch/teleport
 }
 function updateStatus(){
   const l=current(),links=(data.vertical_connections||[])
     .filter(c=>c.from===l.id||c.to===l.id).length;
   status.textContent=(all&&view!=="plan"?t("floors",{n:levels.length}):"")+
      l.name+t("level")+(l.elevation_cm/100).toFixed(2)+t("area")+
      Number(l.floor_area_m2).toFixed(2)+"m² · "+links+t("links")+
      (data.plan_basis==="agent_concept"?t("concept"):
       data.plan_basis==="mixed_declared_sources"?t("mixed"):
       t("measured"));
   buttons.forEach(b=>b.setAttribute("aria-pressed",String(b.dataset.view===view)));
   allButton.disabled=view!=="overview";allButton.setAttribute("aria-pressed",String(all));
   stairButton.disabled=!trueFlights.some(c=>c.from===l.id||c.to===l.id);
   stairButton.setAttribute("aria-pressed","false");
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
   for(const wall of l.mesh.partitions||[]){
     ctx.strokeStyle="#53685b";ctx.lineWidth=Math.max(2,wall.thickness_cm*s);
     for(const [a,b] of wall.solid_spans_cm){ctx.beginPath();ctx.moveTo(...proj.pos(a));ctx.lineTo(...proj.pos(b));ctx.stroke();}
   }
   for(const item of [...(l.furniture||[]),...(l.fixtures||[])]){
     outline({outline_cm:item.footprint_cm},"#94b1a0","#456753");
   }
   ctx.beginPath();l.outline_cm.forEach((p,i)=>i?ctx.lineTo(...proj.pos(p)):ctx.moveTo(...proj.pos(p)));
   ctx.closePath();ctx.strokeStyle="#263f32";ctx.lineWidth=2;ctx.stroke();
   for(const opening of l.facade_openings||[]){
     if(!Array.isArray(opening.outline_cm)||opening.outline_cm.length<2)continue;
     ctx.beginPath();opening.outline_cm.forEach((p,i)=>i?ctx.lineTo(...proj.pos(p)):ctx.moveTo(...proj.pos(p)));
     ctx.strokeStyle=opening.kind==="window"?"#347ea2":"#edf1ee";ctx.lineWidth=4;ctx.stroke();
   }
   const picked=[...(l.voids||[]),...(l.fixed_obstacles||[])].find(x=>x.id===selected);
   let selection=null;
   if(picked){
     const b=bounds(picked.outline_cm);
     selection={position_cm:[(b.xmin+b.xmax)/2,(b.ymin+b.ymax)/2],
       extent_xy_cm:[b.xmax-b.xmin,b.ymax-b.ymin]};
   }
   // Real parametric straight-stair centerline, not a default stair icon.
   for(const c of trueFlights){
     if(c.from!==l.id&&c.to!==l.id)continue;
     const s=c.stair_run,a=proj.pos(s.start_cm),b=proj.pos(s.end_cm);
     ctx.beginPath();ctx.moveTo(...a);ctx.lineTo(...b);
     ctx.strokeStyle="#ad7235";ctx.lineWidth=3;ctx.stroke();
     ctx.fillStyle="#784d23";ctx.font="600 11px system-ui";
     ctx.fillText(s.riser_count+t("steps"),a[0]+6,(a[1]+b[1])/2);
   }
   ui.drawCanvasCallouts(ctx,proj,l.outline_cm,l.exterior_walls,selection);
   plan.dataset.houseLevel=l.id;
   plan.dataset.furnitureCount=String((l.furniture||[]).length);
   plan.dataset.partitionCount=String((l.mesh.partitions||[]).length);
   plan.dataset.facadeOpeningCount=String((l.facade_openings||[]).length);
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
   ++rendererGeneration;
   assetStatus.textContent="";assetProgress=null;
   walk?.dispose();walk=null;orbit?.dispose();orbit=null;
   observer3d?.disconnect();observer3d=null;
   if(raf){cancelAnimationFrame(raf);raf=0;}
   // Level selector can rebuild 3D many times. Dispose actual GPU buffers
   // and materials, not only the WebGLRenderer, to avoid persistent leaks.
   if(scene)scene.traverse(object=>{
     object.geometry?.dispose?.();
     const materials=Array.isArray(object.material)?object.material:
       object.material?[object.material]:[];
     for(const material of materials)material.dispose?.();
   });
   if(renderer){renderer.dispose();renderer=null;}
   three.replaceChildren();scene=null;camera=null;
 }
 function mesh3d(THREE,mesh,material){
   const coords=new Float32Array(mesh.vertices_cm.length*3);
   mesh.vertices_cm.forEach(([x,y,z],i)=>coords.set([x/100,z/100,-y/100],i*3));
   const geo=new THREE.BufferGeometry();geo.setAttribute("position",new THREE.BufferAttribute(coords,3));
   geo.setIndex(mesh.triangles.flat());geo.computeVertexNormals();
   return new THREE.Mesh(geo,material);
 }
 async function display3d(next){
   stop3d();
   const requestId=rendererGeneration;
   const {THREE,OrbitControls,GLTFLoader}=root.InteriorThreeRuntime;
   if(destroyed||view!==next||rendererGeneration!==requestId)return;
   const r=new THREE.WebGLRenderer({antialias:true});
   renderer=r;r.setPixelRatio(Math.min(root.devicePixelRatio||1,2));
   r.outputColorSpace=THREE.SRGBColorSpace;three.append(r.domElement);
   scene=new THREE.Scene();scene.background=new THREE.Color("#edf2ef");
   scene.add(new THREE.HemisphereLight(0xffffff,0x849687,2.3));
   const sun=new THREE.DirectionalLight(0xffffff,1.5);sun.position.set(-15,27,11);scene.add(sun);
   camera=new THREE.PerspectiveCamera(46,1,.03,900);
   // When physically validated stairs exist the walker must see both real
   // slabs/walls across a flight, rather than invisible upper floors.
   const shapes=(all&&next==="overview"||next==="walk"&&trueFlights.length)?
     levels:[current()],colliders=[];
   const mat=(color,opacity=1)=>new THREE.MeshStandardMaterial({
     color,side:THREE.DoubleSide,transparent:opacity<1,opacity,depthWrite:opacity>=1,roughness:.83});
   for(const l of shapes){
     scene.add(mesh3d(THREE,l.mesh.floor,mat("#c4d8ca")));
     for(const [block,color,opacity] of [
       [l.mesh.outer_walls,"#e8e6da",.65],
       ...(l.mesh.partitions||[]).map(x=>[x.mesh,"#e1dfd5",.95]),
       ...(l.mesh.void_walls||[]).map(x=>[x.mesh,"#cf8f70",.9]),
       ...(l.mesh.fixed_obstacle_volumes||[]).map(x=>[x.mesh,"#768d7b",1])]){
       const obj=mesh3d(THREE,block,mat(color,opacity));scene.add(obj);
       if(l.id===current().id||next==="walk")colliders.push(obj);
     }
   }
   // Generate actual stair tread triangles only when server verified them.
   // No invented railings, ramps, lift cabins or 3D staircase for
   // footprint-only links.
   for(const c of trueFlights){
     if(!shapes.some(l=>l.id===c.from||l.id===c.to))continue;
     const obj=mesh3d(THREE,c.stair_run.mesh,mat("#b58b5c",.99));
     obj.name="verified_stair_"+c.id;
     scene.add(obj);
     // Step tread tops define shoe height through floorHeightAt; adding the
     // same treads to forward-obstacle rays would block the next real riser.
   }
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
     isWalkable:walkable,floorHeightAt:groundHeightAt,onPosition:positionChanged,
     obstacles:()=>colliders,
     onExit:()=>{if(view==="walk")changeView("overview");}});
   if(next==="walk"){
     const preferred=stairEntry;
     stairEntry=null;
     const fallback=nav.startPoint([l.outline_cm],p=>onFloor(l,p));
     if(walk.enter({start:preferred?.start||fallback,
                    yawDeg:preferred?.yawDeg||0}))orbit.enabled=false;
     else {view="overview";updateStatus();
       status.textContent=t("noStart");}
   }
   const clock=new THREE.Clock();
   const loop=()=>{if(destroyed||renderer!==r)return;
     raf=requestAnimationFrame(loop);
     const dt=clock.getDelta();
     if(walk?.active)walk.update(dt);else orbit.update();
     renderer.render(scene,camera);};
   loop();
   const items=shapes.flatMap(l=>[...(l.furniture||[]),...(l.fixtures||[])]),loader=new GLTFLoader();
   let loaded=0,failed=0,nextAsset=0;
   const active=()=>!destroyed&&renderer===r&&rendererGeneration===requestId;
   const progress=()=>{if(active()){assetProgress=items.length?{loaded,total:items.length,failed}:null;assetStatus.textContent=assetProgress?t("loading",assetProgress):"";r.domElement.dataset.houseModelsLoaded=String(loaded);r.domElement.dataset.houseModelsFailed=String(failed);}};
   progress();
   async function loadItem(it){
     let timer;
     try{
       const result=await Promise.race([loader.loadAsync(it.glb_url),new Promise((_,reject)=>{timer=setTimeout(()=>reject(Error("GLB_TIMEOUT")),20000);})]);
       if(!active()){result.scene.traverse(obj=>{obj.geometry?.dispose?.();for(const m of Array.isArray(obj.material)?obj.material:obj.material?[obj.material]:[])m.dispose?.();});return;}
       result.scene.position.set(it.position_cm[0]/100,it.position_cm[2]/100,-it.position_cm[1]/100);
       result.scene.rotation.y=it.rotation_deg*Math.PI/180;
       scene.add(result.scene);colliders.push(result.scene);loaded++;
     }catch{failed++;}finally{clearTimeout(timer);progress();}
   }
   void Promise.all(Array.from({length:Math.min(4,items.length)},async()=>{while(active()&&nextAsset<items.length)await loadItem(items[nextAsset++]);}));
 }
 function changeView(next){
   if(destroyed)return;
   if(next==="walk"&&view==="walk")next="overview";
   // Set the new view BEFORE closing walk; the user-escape callback should
   // not re-enter changeView and create a second, racing WebGL renderer.
   view=next;
   if(walk?.active)walk.exit();
   plan.style.display=next==="plan"?"block":"none";
   three.style.display=next==="plan"?"none":"block";
   if(next==="plan"){stop3d();draw2d();}
   else void display3d(next).catch(e=>{if(destroyed||view!==next)return;view="plan";stop3d();plan.style.display="block";three.style.display="none";draw2d();updateStatus();status.textContent=t("failed")+(e.message||String(e));});
   updateStatus();
 }
 floorSelect.addEventListener("change",()=>{
   const idx=levels.findIndex(l=>l.id===floorSelect.value);
   if(idx<0)return;index=idx;selected="";
   // Floor switching is an explicit teleport by menu, NEVER stair traversal.
   changeView(view==="walk"?"overview":view);
 });
 buttons.forEach(b=>b.addEventListener("click",()=>changeView(b.dataset.view)));
 allButton.addEventListener("click",()=>{if(view!=="overview")return;
   all=!all;changeView("overview");});
 stairButton.addEventListener("click",()=>{
   const l=current();
   const connection=trueFlights.find(c=>c.from===l.id||c.to===l.id);
   if(!connection)return;
   const run=connection.stair_run;
   const forward=connection.from===l.id;
   const start=forward?run.start_cm:run.end_cm;
   const end=forward?run.end_cm:run.start_cm;
   const dx=end[0]-start[0],dy=end[1]-start[1];
   stairEntry={start,yawDeg:Math.atan2(-dx,dy)*180/Math.PI};
   changeView("walk");
 });
 const observer=new ResizeObserver(()=>{if(!destroyed&&view==="plan")draw2d();});
 observer.observe(stage);updateStatus();draw2d();
 return {setLevel(id){floorSelect.value=id;floorSelect.dispatchEvent(new Event("change"));},
   setView:changeView,
   setLocale(locale){lang=HOUSE_WORDS[locale]?locale:"en";for(const b of [...buttons,allButton,stairButton])b.textContent=t(b.dataset.view);caution.textContent=t("caution")+t(trueFlights.length?"realStairs":"footprintStairs")+t("limits");assetStatus.textContent=assetProgress?t("loading",assetProgress):"";updateStatus();draw2d();},
   get state(){return {level_id:current().id,view,all};},
   dispose(){destroyed=true;observer.disconnect();stop3d();host.replaceChildren();}};
}
root.InteriorHouseView=Object.freeze({validate,mount,bounds});
})(globalThis);
