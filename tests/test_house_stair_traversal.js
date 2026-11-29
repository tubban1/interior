"use strict";
const assert=require("node:assert/strict");
const fs=require("node:fs");
const vm=require("node:vm");
const path=require("node:path");
const code=fs.readFileSync(path.join(__dirname,
  "../cloud/public/interior-house-traverse.js"),"utf8");
const scope=vm.createContext({});
vm.runInContext(code,scope);
const T=scope.InteriorHouseTraverse;

const floor=[[0,0],[1000,0],[1000,800],[0,800]];
const stairwell=[[290,110],[510,110],[510,660],[290,660]];
const levels=[
  {id:"ground",elevation_cm:0,outline_cm:floor,voids:[],fixed_obstacles:[]},
  {id:"upper",elevation_cm:300,outline_cm:floor,
   voids:[{outline_cm:stairwell}],fixed_obstacles:[]},
];
const lane=[[350,155],[450,155],[450,603],[350,603]];
const platform=[[350,603],[450,603],[450,665],[350,665]];
const treadHeights=Array.from({length:16},(_,i)=>({
  index:i+1,height_cm:(i+1)*18.75
}));
const stair={
  id:"stair_a",kind:"stair",from:"ground",to:"upper",
  geometry_status:"real_straight_treads_validated",
  stair:{status:"real_straight_treads_validated",run_start_cm:[400,155],
    run_end_cm:[400,603],steps:16,rise_cm:18.75,
    lower_elevation_cm:0,upper_elevation_cm:300,
    lane_polygon_cm:lane,top_platform_polygon_cm:platform,
    treads:treadHeights,mesh:{triangles:[[0,1,2]]}},
};
const climb=T.create(levels,[stair]);
assert.deepEqual([...climb.routes],["stair_a"]);
assert.equal(climb.surfaceAt([400,120],0).height_cm,0);
assert.equal(climb.surfaceAt([400,620],281).height_cm,300);
assert.equal(climb.surfaceAt([400,670],300).height_cm,300);
assert.equal(climb.canWalkTo([490,400],300),false,
  "no walking from upper level into an unsupported slab void");
assert.equal(climb.canWalkTo([400,400],0),false,
  "cannot jump from bottom floor into mid-stair tread from below");
let height=0,level="ground";
for(let y=120;y<=675;y+=4){
  const surf=climb.surfaceAt([400,y],height);
  assert.ok(surf,"missing real stair or floor surface at y="+y);
  assert.ok(Math.abs(surf.height_cm-height)<=21,
    "teleport or step too high at y="+y+": "+height+"->"+surf.height_cm);
  height=surf.height_cm;level=surf.level_id;
}
assert.equal(height,300);
assert.equal(level,"upper");
for(let y=675;y>=120;y-=4){
  const surf=climb.surfaceAt([400,y],height);
  assert.ok(surf,"missing reversed stair surface at y="+y);
  assert.ok(Math.abs(surf.height_cm-height)<=21,
    "downhill teleport at y="+y);
  height=surf.height_cm;level=surf.level_id;
}
assert.equal(height,0);
assert.equal(level,"ground");
const noStair={...stair,stair:null,geometry_status:"footprint_and_landings_only"};
const noProfile=T.create(levels,[noStair]);
assert.equal(noProfile.routes.length,0);
assert.equal(noProfile.canWalkTo([400,400],300),false);
assert.equal(noProfile.surfaceAt([400,400],0).height_cm,0);
console.log("HOUSE STAIR SURFACE/WALK 16+ geometric continuity checks PASS");
