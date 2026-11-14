/** Real Chrome & reviewed GLB: editable wood finish and multi-material channels. */
const {chromium}=require('playwright');
const http=require('http'),fs=require('fs'),path=require('path');
const assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..');
const manifest=require('../cloud/manifest.json');
const asset=(family,form)=>manifest.assets.find(a=>a.family===family&&a.form===form&&a.reviewed&&a.public_url);
const table=asset('table','round'),cabinet=asset('cabinet','nightstand');
assert(table&&cabinet);
const rows=[
 {id:'table_original',family:'table',form:'round',asset_id:table.id,glb_url:table.public_url,
  position_cm:[-180,0,0],rotation_deg:0,extent_xy_cm:table.bbox.size.slice(0,2)},
 {id:'table_tinted',family:'table',form:'round',asset_id:table.id,glb_url:table.public_url,
  position_cm:[180,0,0],rotation_deg:0,extent_xy_cm:table.bbox.size.slice(0,2),
  appearance:{material_colors:{oak:'#F6F3EC'}},appearance_materials:{oak:'Interior/oak'}},
 {id:'cabinet_tinted',family:'cabinet',form:'nightstand',asset_id:cabinet.id,glb_url:cabinet.public_url,
  position_cm:[0,200,0],rotation_deg:0,extent_xy_cm:cabinet.bbox.size.slice(0,2),
  appearance:{material_colors:{brass:'#B0935A',oak:'#365344'}},
  appearance_materials:{brass:'Interior/brass',oak:'Interior/oak'}}
];
const doc={ok:true,title:'Verified material controls',expires_at:'2026-12-14T00:00:00Z',
  layout:{outline_cm:[[-400,-250],[400,-250],[400,300],[-400,300]],
    walls:[],parameters:{room_function:'dining',ceiling:{height_cm:250},surfaces:{
      floor:{color:'#E8DFCC'},wall:{color:'#EEE5DA'},ceiling:{color:'#F8F6F0'}}}},
  solution:{items:rows},completion:'furnished_scene',assumptions:[],unmet_requirements:[]};
const files={
 '/view/imd_qa':'cloud/ui/viewer.html','/viewer.css':'cloud/public/viewer.css',
 '/viewer.js':'cloud/public/viewer.js','/item_appearance.js':'cloud/public/item_appearance.js'
};
const server=http.createServer((req,res)=>{
 const pathname=req.url.split('?')[0];
 if(pathname==='/api/view/imd_qa'){
  res.writeHead(200,{'Content-Type':'application/json','Cache-Control':'no-store'});
  res.end(JSON.stringify(doc));return;
 }
 const file=files[pathname];if(!file){res.writeHead(404);res.end('Not Found');return}
 res.writeHead(200,{'Content-Type':pathname.endsWith('.js')?'application/javascript':
   pathname.endsWith('.css')?'text/css':'text/html'});
 fs.createReadStream(path.join(root,file)).pipe(res);
});
(async()=>{
 await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
 const host='http://127.0.0.1:'+server.address().port;
 const exe=process.platform==='darwin'?'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome':undefined;
 const browser=await chromium.launch({headless:true,executablePath:exe,
   args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader']});
 try{
  for(const width of [390,1440]){
   const page=await browser.newPage({viewport:{width,height:900}});
   const errors=[],failed=[];
   page.on('pageerror',err=>errors.push(err.message));
   page.on('requestfailed',req=>failed.push(req.url().slice(0,100)));
   await page.goto(host+'/view/imd_qa#v=qa',{waitUntil:'domcontentloaded'});
   await page.locator('#loading.hidden').waitFor({state:'attached',timeout:45000});
   assert.equal(await page.locator('#itemCount').textContent(),'3');
   const materials=await page.evaluate(async urls=>{
    const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js');
    const {applyVerifiedMaterials}=await import('/item_appearance.js');
    const load=new GLTFLoader();
    const results=[];
    for(const input of urls){
     const gltf=await load.loadAsync(input.url);
     const originals=new Map();
     gltf.scene.traverse(child=>{
       if(child.isMesh&&child.material&&child.material.name.startsWith('Interior/'))
         originals.set(child.material.name,child.material);
     });
     const counts=applyVerifiedMaterials(gltf.scene,input.row);
     const changed=new Map();
     gltf.scene.traverse(child=>{
       if(child.isMesh&&child.material&&child.material.name.startsWith('Interior/'))
         changed.set(child.material.name,child.material);
     });
     let allRequestedClone=true,allUntouchedIdentical=true,allTexturesPreserved=true;
     for(const [name,source] of originals){
       const wanted=input.row.appearance.material_colors[name.replace('Interior/','')];
       const m=changed.get(name);
       if(wanted){
         if(m===source||m.color.getHexString()!==wanted.slice(1).toLowerCase())
           allRequestedClone=false;
         if(m.normalMap!==source.normalMap||m.roughnessMap!==source.roughnessMap)
           allTexturesPreserved=false;
       }else if(m!==source)allUntouchedIdentical=false;
     }
     results.push({applied:counts.applied,materials:counts.materials,
       allRequestedClone,allUntouchedIdentical,allTexturesPreserved});
    }
    return results;
   },[
     {url:table.public_url,row:rows[1]},
     {url:cabinet.public_url,row:rows[2]}
   ]);
   assert(materials.every(m=>m.applied>0&&m.allRequestedClone&&
     m.allUntouchedIdentical&&m.allTexturesPreserved),JSON.stringify(materials));
   assert.equal(errors.length,0,errors.join('; '));
   assert.equal(failed.length,0,failed.join('; '));
   const dir=process.env.UNIFIED_PARAM_QA_DIR;
   if(dir){fs.mkdirSync(dir,{recursive:true});
    await page.screenshot({path:path.join(dir,'material-'+width+'.png'),fullPage:true})}
   const overflow=await page.evaluate(()=>document.documentElement.scrollWidth-window.innerWidth);
   assert(overflow<=1);
   console.log(JSON.stringify({width,materials,overflow,errors,failed},null,2));
   await page.close();
  }
  console.log('BROWSER_MULTI_FAMILY_REAL_GLB_PASS');
 }catch(e){console.error('BROWSER_MULTI_FAMILY_FAIL',e.stack||e);process.exitCode=1}
 finally{await browser.close();await new Promise(resolve=>server.close(resolve))}
})();
