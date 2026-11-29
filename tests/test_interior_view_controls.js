/* Node tests of the exact shared runtime embedded in MCP and public viewers. */
"use strict";
const assert=require("node:assert/strict");
const vm=require("node:vm");
const fs=require("node:fs");
const path=require("node:path");
const root=path.resolve(__dirname,"..","cloud","public");
function moduleFor(name,extra={}) {
  const context=vm.createContext({...extra});
  vm.runInContext(fs.readFileSync(path.join(root,name),"utf8"),context);
  return context;
}
const U=moduleFor("interior-ui-core.js").InteriorUiCore;
assert.equal(U.toggleItem("","home|sofa"),"home|sofa");
assert.equal(U.toggleItem("home|sofa","home|sofa"),"");
assert.equal(U.toggleItem("home|sofa","home|lamp"),"home|lamp");
assert.equal(U.itemSize({extent_xy_cm:[180,90]}).source,"footprint");
assert.equal(U.itemSize({extent_xy_cm:[180,90],measured_bbox_cm:{width:176,depth:88}}).width_cm,176);
assert.equal(U.itemSize({extent_xy_cm:[0,90]}),null);
const outline=[[0,0],[800,0],[800,400],[400,400],[400,800],[0,800]];
const wallSegments=U.perimeterSegments(outline);
assert.equal(wallSegments.length,6);
assert.ok(wallSegments.some(s=>s.length_cm===800));
const walls=[{id:"external",kind:"exterior",start_cm:[0,0],end_cm:[800,0],length_cm:800},
  {id:"partition",kind:"interior",start_cm:[400,0],end_cm:[400,400],length_cm:400}];
assert.equal(U.perimeterSegments(outline,walls).length,1,"never mark interior partitions as outside");
const projection=p=>[p[0]/3,p[1]/3];
const dims=U.perimeterLabels(outline,walls,projection,{minPixels:10});
assert.equal(dims.length,1);
assert.equal(dims[0].text,"8.00 m");
assert.ok(dims[0].line.every(p=>Number.isFinite(p[0])&&Number.isFinite(p[1])));
const arc=[{id:"arc",kind:"exterior",start_cm:[0,0],end_cm:[500,0],
   length_cm:785.4,curve:{radius_cm:500}}];
assert.match(U.perimeterLabels(outline,arc,projection,{minPixels:10})[0].text,/R 5.00 m/);
assert.equal(U.perimeterSegments(null,[]).length,0);
assert.equal(U.perimeterSegments([[0,0],[0,0],[10,0]],[]).length,0);

const keyListeners=new Map();
const document={
 activeElement:{tagName:"BODY"},
 pointerLockElement:null,
 addEventListener(n,cb){keyListeners.set(n,cb);},
 removeEventListener(n){keyListeners.delete(n);},
 createElement(tag) {
   return {tagName:tag.toUpperCase(),style:{},textContent:"",children:[],listeners:{},
     setAttribute(){},addEventListener(n,cb){this.listeners[n]=cb;},
     appendChild(c){this.children.push(c);},setPointerCapture(){},
     remove(){this.removed=true;}};
 }
};
const parent={style:{},children:[],appendChild(child){this.children.push(child);}};
const element={parentElement:parent,style:{},dataset:{},listeners:{},
 addEventListener(n,cb){this.listeners[n]=cb;},
 removeEventListener(n){delete this.listeners[n];},
 requestPointerLock:()=>Promise.resolve(),
};
class Vector3{
 constructor(x=0,y=0,z=0){this.x=x;this.y=y;this.z=z;}
 set(x,y,z){this.x=x;this.y=y;this.z=z;return this;}
 clone(){return new Vector3(this.x,this.y,this.z);}
 copy(v){return this.set(v.x,v.y,v.z);}
 add(v){this.x+=v.x;this.y+=v.y;this.z+=v.z;return this;}
 sub(v){this.x-=v.x;this.y-=v.y;this.z-=v.z;return this;}
 normalize(){const d=Math.hypot(this.x,this.y,this.z)||1;this.x/=d;this.y/=d;this.z/=d;return this;}
 lengthSq(){return this.x**2+this.y**2+this.z**2;}
 multiplyScalar(n){this.x*=n;this.y*=n;this.z*=n;return this;}
}
let block=false;
class Raycaster{
 set(origin,direction){this.origin=origin;this.direction=direction;}
 intersectObjects(){return block?[{distance:0.02}]:[];}
}
const C=moduleFor("interior-navigation.js",{document,getComputedStyle:()=>({position:"relative"})}).InteriorNavigation;
assert.equal(C.insidePolygon([600,500],outline),false,"concave void must be outside");
assert.equal(C.insidePolygon([100,500],outline),true);
const starting=C.startPoint([outline]);
assert.ok(C.insidePolygon(starting,outline),"walk must not spawn inside missing L corner");
const camera={position:new Vector3(),rotation:{order:"XYZ",set(){} }};
const nav=C.create({Vector3,Raycaster},{camera,element,
 polygons:()=>[outline],obstacles:()=>block?[{}]:[],onExit(){}});
assert.equal(nav.enter(),true);
assert.equal(nav.active,true);
assert.equal(camera.position.y,1.62);
const before=camera.position.z;
keyListeners.get("keydown")({code:"KeyW",preventDefault(){}});
nav.update(0.05);
assert.notEqual(camera.position.z,before,"W should move a collision-free camera");
const after=camera.position.z;
block=true;
nav.update(0.05);
assert.equal(camera.position.z,after,"actual obstruction should block forward movement");
keyListeners.get("keyup")({code:"KeyW"});
nav.exit();
assert.equal(nav.active,false);
assert.equal(parent.children[0].removed,true,"mobile pad should be removed on exit");
nav.dispose();
console.log("Interior UI core/navigation: 20+ behavior and collision checks PASS");
