/* Browser-independent House UI trust boundary; real mesh required. */
const assert=require("node:assert/strict");
const fs=require("node:fs");
const vm=require("node:vm");
const path=require("node:path");
const code=fs.readFileSync(path.join(__dirname,"../cloud/public/interior-house-view.js"),"utf8");
const context=vm.createContext({});
vm.runInContext(code,context);
const H=context.InteriorHouseView;
const mesh={vertices_cm:[[0,0,0],[500,0,0],[0,400,0]],
            triangles:[[0,1,2]]};
const level=(id,z)=>({
  id,name:id,elevation_cm:z,clear_height_cm:270,floor_area_m2:10,
  outline_cm:[[0,0],[500,0],[500,400],[0,400]],
  exterior_walls:[{kind:"exterior",id:"w1",length_cm:500,
                   start_cm:[0,0],end_cm:[500,0]}],
  mesh:{floor:mesh,outer_walls:mesh,void_walls:[],fixed_obstacle_volumes:[]},
  voids:[],fixed_obstacles:[],
});
const sample={
 schema:"interior.house.scene.v1",scope:"house",ok:true,saved:false,
 status:"geometry_validated_only",full_3d_complete:false,release_approved:false,
 levels:[level("lower",0),level("upper",300)],
 vertical_connections:[{id:"stair",kind:"stair",from:"lower",to:"upper",
   geometry_status:"footprint_and_landings_only"}]
};
assert.equal(H.validate(sample),true);
function rejects(transform){
 const changed=JSON.parse(JSON.stringify(sample));transform(changed);
 assert.throws(()=>H.validate(changed));
}
rejects(s=>s.full_3d_complete=true);
rejects(s=>s.release_approved=true);
rejects(s=>s.status="complete");
rejects(s=>s.levels[1].id="lower");
rejects(s=>s.levels[0].mesh.floor=null);
rejects(s=>s.levels[0].mesh.floor.triangles=[[0,1,999]]);
rejects(s=>s.levels[0].outline_cm=[[0,0],[1,0]]);
rejects(s=>s.vertical_connections[0].from="missing");
rejects(s=>s.vertical_connections[0].geometry_status="real_3d_stair");
rejects(s=>s.levels[0].elevation_cm=NaN);
rejects(s=>s.levels[0].mesh.partitions=[{mesh,thickness_cm:20,solid_spans_cm:[[[],[1,2]]]}]);
rejects(s=>s.levels[0].mesh.partitions=[{mesh:null,thickness_cm:20,solid_spans_cm:[]}]);
const b=H.bounds([[5,9],[-1,-7],[12,3]]);
assert.equal(b.xmin,-1);
assert.equal(b.ymin,-7);
console.log("HOUSE_VIEW TRUST BOUNDARY 12+ checks PASS");
