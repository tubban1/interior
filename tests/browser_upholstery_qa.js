/** Real QA-approved GLB test in Chrome, with the actual Viewer source. */
const { chromium } = require('playwright');
const http = require('http');
const fs = require('fs');
const path = require('path');
const assert = require('node:assert/strict');
const root = path.resolve(__dirname,'..');
const manifest = require('../cloud/manifest.json');
const sofa = manifest.assets.find(a=>a.family==='sofa'&&a.form==='three_seat'&&a.reviewed&&a.public_url);
assert(sofa && sofa.glb_sha256==='b540be287978e1ac1067bf9a53744d51b20a2f88b51a6b99b12abf1ccc310479');
const item=(id,x,white)=>({
 id,family:'sofa',form:'three_seat',asset_id:sofa.id,glb_url:sofa.public_url,
 position_cm:[x,0,0],rotation_deg:0,extent_xy_cm:[235,86],
 ...(white?{appearance:{upholstery_color:'#FFFFFF'},
   appearance_material:'Interior/sofa_fabric'}:{})
});
const doc={ok:true,title:'QA original/white sofa',expires_at:'2026-12-14T00:00:00+00:00',
 completion:'furnished_scene',assumptions:[],unmet_requirements:[],
 layout:{outline_cm:[[-480,-290],[480,-290],[480,290],[-480,290]],
  walls:[],parameters:{ceiling:{height_cm:270},room_function:'living',
   surfaces:{floor:{color:'#E5D8C4'},wall:{color:'#E8E2DA'},ceiling:{color:'#F9F9F7'}}}},
 solution:{items:[item('olive_original',-220,false),item('white_upholstery',220,true)]}};
const files={
 '/view/imd_qa':'cloud/ui/viewer.html',
 '/viewer.js':'cloud/public/viewer.js',
 '/viewer.css':'cloud/public/viewer.css',
 '/item_appearance.js':'cloud/public/item_appearance.js'
};
const server=http.createServer((req,res)=>{
 const route=(req.url||'').split('?')[0];
 if(route==='/api/view/imd_qa') {
  res.writeHead(200,{'Content-Type':'application/json','Cache-Control':'no-store'});
  res.end(JSON.stringify(doc));return;
 }
 if(!files[route]){res.writeHead(404);res.end('Not found');return;}
 res.writeHead(200,{'Content-Type':route.endsWith('.js')?'application/javascript':
  route.endsWith('.css')?'text/css':'text/html'});
 fs.createReadStream(path.join(root,files[route])).pipe(res);
});
(async()=>{
 await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
 const host='http://127.0.0.1:'+server.address().port;
 const chrome=process.platform==='darwin'?'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome':undefined;
 const browser=await chromium.launch({headless:true,executablePath:chrome,
  args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader']});
 try {
  for(const width of [390,1440]) {
   const page=await browser.newPage({viewport:{width,height:930},deviceScaleFactor:1});
   const errors=[],failures=[];
   page.on('pageerror',e=>errors.push(String(e.message)));
   page.on('requestfailed',r=>failures.push(r.url().slice(0,120)+' '+r.failure()?.errorText));
   await page.goto(host+'/view/imd_qa#v=synthetic_test_only',{waitUntil:'domcontentloaded'});
   await page.locator('#loading.hidden').waitFor({state:'attached',timeout:45000});
   assert.equal(await page.locator('#designStatus').textContent(),'Furnishing placed');
   assert.equal(await page.locator('#itemCount').textContent(),'2');
   assert.equal(errors.length,0,errors.join('; '));
   await page.locator('#planView').click();
   await page.waitForFunction(()=>Array.from(
     document.querySelectorAll('#planDimensions text'))
     .some(x=>x.textContent.includes('9.60')),{timeout:10000}).catch(()=>{});
   const labels=await page.locator('#planDimensions text').allTextContents();
   assert(labels.some(x=>x.includes('9.60')),'Floor plan dimensions missing: '+JSON.stringify(labels));
   await page.locator('#interiorView').click();
   const material=await page.evaluate(async url=>{
    const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js');
    const {applyVerifiedUpholstery}=await import('/item_appearance.js');
    const gltf=await new GLTFLoader().loadAsync(url);
    let fabric=null,wood=null;
    gltf.scene.traverse(child=>{
      if(!child.isMesh)return;
      if(child.material?.name==='Interior/sofa_fabric')fabric=child.material;
      if(child.material?.name==='Interior/walnut')wood=child.material;
    });
    if(!fabric?.map||!wood)return {error:'GLB fabric/wood materials not found'};
    const normal=fabric.normalMap,roughness=fabric.roughnessMap;
    const originalWood=wood;
    const result=applyVerifiedUpholstery(gltf.scene,{
      family:'sofa',form:'three_seat',appearance:{upholstery_color:'#FFFFFF'},
      appearance_material:'Interior/sofa_fabric'});
    let white=null,remainingWood=null;
    gltf.scene.traverse(child=>{
      if(!child.isMesh)return;
      if(child.material?.name==='Interior/sofa_fabric')white=child.material;
      if(child.material?.name==='Interior/walnut')remainingWood=child.material;
    });
    const canvas=white?.map?.image;
    const pixels=canvas?.getContext('2d')?.getImageData(0,0,canvas.width,canvas.height).data;
    let gray=true,min=255,max=0;
    if(pixels)for(let i=0;i<pixels.length;i+=4){
      if(Math.abs(pixels[i]-pixels[i+1])>1||Math.abs(pixels[i+1]-pixels[i+2])>1)gray=false;
      min=Math.min(min,pixels[i]);max=Math.max(max,pixels[i]);
    }
    return {applied:result.applied,color:white?.color?.getHexString(),
      clothCloned:white!==fabric,woodSame:remainingWood===originalWood,
      normalPreserved:normal===white?.normalMap,
      roughnessPreserved:roughness===white?.roughnessMap,
      gray,min,max,pixels:!!pixels,flipY:white?.map?.flipY===fabric.map.flipY};
   },sofa.public_url);
   assert(!material.error,JSON.stringify(material));
   assert.equal(material.color,'ffffff');
   assert(material.clothCloned&&material.woodSame&&material.normalPreserved);
   assert(material.roughnessPreserved&&material.gray&&material.pixels&&material.flipY);
   assert(material.applied>=10);
   const output=process.env.UPHOLSTERY_QA_SCREENSHOT_DIR;
   if(output){fs.mkdirSync(output,{recursive:true});
    await page.screenshot({path:path.join(output,'upholstery-'+width+'.png'),fullPage:true})}
   const overflow=await page.evaluate(()=>document.documentElement.scrollWidth-window.innerWidth);
   assert(overflow<=1);
   console.log(JSON.stringify({width,asset_sha:sofa.glb_sha256,
    material,overflow,page_errors:errors,network_failures:failures}));
   await page.close();
  }
  console.log('BROWSER_UPHOLSTERY_REAL_GLB_PASS');
 }catch(e){console.error('BROWSER_UPHOLSTERY_FAIL',e.stack||e);process.exitCode=1}
 finally{await browser.close();await new Promise(resolve=>server.close(resolve))}
})();
