/* Physical House floor/stair surface resolver. No imaginary stairs,
   level teleports, scene mutation, network or persistence. */
(function(root){
"use strict";
function contains(p,poly){
 if(!Array.isArray(poly)||poly.length<3)return false;
 let inside=false;
 for(let i=0,j=poly.length-1;i<poly.length;j=i++){
   const a=poly[i],b=poly[j];
   if((a[1]>p[1])!==(b[1]>p[1]) &&
      p[0]<(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0])inside=!inside;
 }
 return inside;
}
function validStair(row){
 const s=row?.stair;
 return row?.kind==="stair" &&
  row.geometry_status==="real_straight_treads_validated" &&
  s?.status==="real_straight_treads_validated" &&
  Array.isArray(s.lane_polygon_cm) && s.lane_polygon_cm.length===4 &&
  Array.isArray(s.top_platform_polygon_cm) &&
  s.top_platform_polygon_cm.length===4 &&
  Number.isInteger(s.steps)&&s.steps>=10&&s.steps<=40&&
  Number.isFinite(s.lower_elevation_cm)&&Number.isFinite(s.upper_elevation_cm)&&
  Number.isFinite(s.rise_cm)&&s.rise_cm>0&&
  Array.isArray(s.run_start_cm)&&Array.isArray(s.run_end_cm)&&
  Array.isArray(s.treads)&&s.treads.length===s.steps &&
  s.treads.every(t=>Number.isFinite(t.height_cm)) &&
  s.mesh?.triangles?.length>0;
}
function create(levels,connections){
 if(!Array.isArray(levels)||!Array.isArray(connections))
   throw Error("Physical House floor geometry required");
 const byId=new Map(levels.map(l=>[l.id,l]));
 const routes=connections.filter(validStair);
 for(const row of routes){
   if(!byId.has(row.from)||!byId.has(row.to))
     throw Error("Physical stair connects missing House storey");
 }
 function onFloor(level,p){
   return contains(p,level.outline_cm) &&
    !(level.voids||[]).some(v=>contains(p,v.outline_cm)) &&
    !(level.fixed_obstacles||[]).some(v=>contains(p,v.outline_cm));
 }
 function stairSurface(row,p){
   const s=row.stair;
   if(contains(p,s.top_platform_polygon_cm)){
     return {height_cm:s.upper_elevation_cm,level_id:row.to,
       kind:"platform",connector_id:row.id};
   }
   if(!contains(p,s.lane_polygon_cm))return null;
   const start=s.run_start_cm,end=s.run_end_cm,
     dx=end[0]-start[0],dy=end[1]-start[1],lengthSq=dx*dx+dy*dy;
   if(lengthSq<1)return null;
   const t=Math.max(0,Math.min(1,
     ((p[0]-start[0])*dx+(p[1]-start[1])*dy)/lengthSq));
   const step=Math.min(s.steps,Math.max(0,Math.ceil(t*s.steps-1e-7)));
   const height=step===0?s.lower_elevation_cm:s.treads[step-1].height_cm;
   return {height_cm:height,level_id:height>=s.upper_elevation_cm-0.05?
      row.to:row.from,kind:"tread",connector_id:row.id,step};
 }
 function surfaceAt(p,currentHeightCm=0){
   if(!Array.isArray(p)||p.length!==2||!p.every(Number.isFinite))
     return null;
   // Source-declared stair always owns its footprint; do not fall through
   // to the lower storey underneath a high solid tread (or jump into voids).
   for(const row of routes){
     const stair=stairSurface(row,p);
     if(stair)return stair;
   }
   const possible=levels.filter(l=>onFloor(l,p));
   if(!possible.length)return null;
   const target=Number.isFinite(currentHeightCm)?currentHeightCm:0;
   possible.sort((a,b)=>
     Math.abs(a.elevation_cm-target)-Math.abs(b.elevation_cm-target));
   return {height_cm:possible[0].elevation_cm,level_id:possible[0].id,
     kind:"floor",connector_id:null};
 }
 return Object.freeze({
   routes:routes.map(r=>r.id),
   surfaceAt,
   onFloor,
   canWalkTo(p,currentHeightCm,maxStepCm=21){
     const s=surfaceAt(p,currentHeightCm);
     return Boolean(s&&Math.abs(s.height_cm-currentHeightCm)<=maxStepCm);
   }
 });
}
root.InteriorHouseTraverse=Object.freeze({create,contains,validStair});
})(globalThis);
