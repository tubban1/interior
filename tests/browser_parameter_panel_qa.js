const {chromium}=require('playwright');
const fs=require('fs'),os=require('os'),path=require('path');
const assert=require('node:assert/strict');
const card=path.resolve(__dirname,'../cloud/ui/scene-card-v1.html');
const id='imd_'+'a'.repeat(32),secret='unexposed-owner-secret-qa';
const source={ok:true,design_id:id,revision:1,status:'ready',completion:'furnished_scene',
 viewer_url:'https://interior.world2.co/view/'+id+'#v=SIGNED',
 room:{outline_cm:[[0,0],[600,0],[600,500],[0,500]],
   zones:[{id:'zone_01',polygon_cm:[[0,0],[600,0],[600,500],[0,500]]}],
   room_function:'dining',floor_color:'#e8ddcd',wall_color:'#faf8f2'},
 objects:[{id:'table_main',family:'table',form:'round',asset_id:'approved_exact',
   position_cm:[210,160,0],rotation_deg:0,extent_xy_cm:[112,112],zone:'zone_01',
   params:{base:'pedestal',diameter:112,height:75,wood:'oak'},
   parameter_contract:{source_parameters:{
     base:{type:'string',current:'pedestal',enum:['pedestal','four_legs'],renderable_values:['pedestal']},
     diameter:{type:'number',unit:'cm',minimum:78,maximum:155,current:112,renderable_values:[112]},
     height:{type:'number',unit:'cm',minimum:65,maximum:82,current:75,renderable_values:[75]},
     wood:{type:'string',current:'oak',enum:['oak','walnut'],renderable_values:['oak']}
   },current_material_slots:[{slot:'oak',color_edit:'ready'}]}}]};
const harness=path.join(os.tmpdir(),'interior-param-panel-qa-20261114.html');
const prefix='<!doctype html><html><meta name="viewport" content="width=device-width,initial-scale=1">'+
 '<style>body{margin:0}iframe{display:block;width:100%;max-width:640px;height:500px;margin:auto;border:0}</style>'+
 '<iframe src="file://'+card+'" id="app"></iframe><script>window.trace=[];window.current=';
const suffix=';window.addEventListener("message",e=>{'+
 'if(e.source!==document.querySelector("iframe").contentWindow)return;'+
 'const m=e.data;window.trace.push(m);'+
 'if(m.method==="ui/initialize")e.source.postMessage({jsonrpc:"2.0",id:m.id,result:{protocolVersion:"2026-01-26",hostCapabilities:{}}},"*");'+
 'if(m.method==="tools/call"){let result={ok:false};'+
 'if(m.params.name==="refine_design"){const a=m.params.arguments,o=a.operations[0];'+
 'if(o.changes.params?.diameter && o.changes.params.diameter!==112)result={ok:true,status:"needs_generation",saved:false};'+
 'else if(o.changes.appearance?.material_colors?.oak){window.current={...window.current,revision:2,objects:[{...window.current.objects[0],appearance:o.changes.appearance,appearance_materials:{oak:"Interior/oak"}}]};result={ok:true,status:"ready",revision:2};}}'+
 'else if(m.params.name==="get_scene")result=window.current;'+
 'e.source.postMessage({jsonrpc:"2.0",id:m.id,result:{structuredContent:result}},"*");'+
 '}});</script>';
fs.writeFileSync(harness,prefix+JSON.stringify(source)+suffix);
(async()=>{
 const exe=process.platform==='darwin'?'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome':undefined;
 const browser=await chromium.launch({headless:true,executablePath:exe});
 try{
  for(const width of [390,1440]){
   const page=await browser.newPage({viewport:{width,height:880}});
   const errors=[];page.on('pageerror',e=>errors.push(e.message));
   await page.goto('file://'+harness);
   const app=page.frameLocator('#app');
   await app.locator('#floor').waitFor({state:'visible'});
   await page.evaluate(({scene,id,key})=>{
    const win=document.querySelector('#app').contentWindow;
    win.postMessage({jsonrpc:'2.0',method:'ui/notifications/tool-input',params:{arguments:{design_id:id,design_key:key}}},'*');
    win.postMessage({jsonrpc:'2.0',method:'ui/notifications/tool-result',params:scene},'*');
   },{scene:source,id,key:secret});
   await app.locator('#items button').first().click();
   await app.locator('#paramToggle').click();
   assert.equal(await app.locator('#paramPanel').isVisible(),true);
   assert.equal(await app.locator('#paramPanel input[type=number]').count(),2);
   assert.equal(await app.locator('#paramPanel select').count(),2);
   assert.equal(await app.locator('#paramPanel input[type=color]').count(),1);
   await app.locator('#paramPanel input[type=number]').first().fill('132');
   await app.locator('#paramPanel input[type=number]').first().dispatchEvent('change');
   await app.locator('#saveEdit').click();
   await app.locator('#hint').getByText('需 Blender 生成审核',{exact:false}).waitFor();
   let calls=await page.evaluate(()=>window.trace.filter(x=>x.method==='tools/call'));
   assert.equal(calls.length,1);
   assert.equal(calls[0].params.arguments.operations[0].changes.params.diameter,132);
   assert.equal(await page.evaluate(()=>window.current.revision),1);
   await app.locator('#cancelEdit').click();
   await app.locator('#paramPanel input[type=color]').fill('#f6f3ec');
   await app.locator('#saveEdit').click();
   await page.waitForFunction(()=>window.trace.some(x=>x.method==='tools/call'&&x.params.name==='get_scene'));
   await app.locator('#hint').getByText('修改已验证并保存',{exact:false}).waitFor();
   calls=await page.evaluate(()=>window.trace.filter(x=>x.method==='tools/call'));
   assert.deepEqual(calls.map(x=>x.params.name),['refine_design','refine_design','get_scene']);
   assert.equal(calls[1].params.arguments.operations[0].changes.appearance.material_colors.oak,'#F6F3EC');
   assert.equal(calls[1].params.arguments.design_key,secret);
   assert.equal(await page.evaluate(()=>window.current.revision),2);
   assert.equal((await app.locator('body').textContent()).includes(secret),false);
   assert.equal(errors.length,0,errors.join('; '));
   const overflow=await page.evaluate(()=>document.documentElement.scrollWidth-window.innerWidth);
   assert(overflow<=1);
   console.log(JSON.stringify({width,source_controls:4,material_controls:1,needs_generation_no_mutation:true,material_saved:true,overflow,errors}));
   await page.close();
  }
  console.log('BROWSER_PARAM_PANEL_SAVE_QA_PASS');
 }catch(e){console.error('BROWSER_PARAM_PANEL_FAIL',e.stack||e);process.exitCode=1}
 finally{await browser.close()}
})();
