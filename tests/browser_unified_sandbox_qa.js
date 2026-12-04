const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const BASE=process.env.INTERIOR_UI_QA_URL||'http://127.0.0.1:8819';
(async()=>{
const browser=await chromium.launch({executablePath:process.env.CHROME_BIN,headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader','--disable-gpu-sandbox']});
try{
for(const width of [1180,390]){
 const page=await browser.newPage({viewport:{width,height:900}});
 const errors=[],remoteScripts=[],models=new Set();
 page.on('pageerror',e=>errors.push(e.message));
 page.on('request',r=>{if(r.resourceType()==='script'&&r.url().startsWith('https:'))remoteScripts.push(r.url());});
 page.on('response',r=>{if(r.status()===200&&r.url().endsWith('.glb'))models.add(r.url());});
 try{
  await page.goto(BASE+'/sandbox-host',{waitUntil:'domcontentloaded'});
  const f=page.frameLocator('#card');
  await f.locator('#localeChoice').waitFor();
  await page.waitForFunction(()=>typeof window.deliver==='function');
  for(const scope of ['room','home']){
   const result=await (await page.request.get(BASE+'/api/preview-'+scope,{timeout:90000})).json();
   assert.equal(result.ok,true,JSON.stringify(result.error));
   assert.ok(result.previews.length>0);
   const expected=result.previews[0].scene.items.length;
   assert.ok(expected>0,'Real published assets expected');
   await page.evaluate(data=>window.deliver(data),result);
   await f.locator('#status').getByText('Unsaved proposal',{exact:true}).waitFor();
   await f.locator('#b3d').click();
   await f.locator('#three canvas[data-render-started="yes"]').waitFor({timeout:45000});
   await f.locator('#three canvas[data-models-loaded="'+expected+'"][data-models-failed="0"]').waitFor({timeout:120000});
   await f.locator('#b2d').click();
   assert.equal(await f.locator('#three canvas').count(),0);
   await f.locator('#localeChoice').selectOption('zh');
   assert.equal(await f.locator('#b3d').textContent(),'3D 鸟瞰');
   assert.equal(await f.locator('#status').textContent(),'未保存方案');
   await f.locator('#localeChoice').selectOption('de');
   assert.equal(await f.locator('#b3d').textContent(),'3D-Übersicht');
   await f.locator('#localeChoice').selectOption('fr');
   assert.equal(await f.locator('#b3d').textContent(),'Vue 3D');
   await f.locator('#localeChoice').selectOption('en');
   if(result.previews.length>1){await f.locator('#previewRank').selectOption(String(result.previews[1].rank));assert.equal(await f.locator('#status').textContent(),'Unsaved proposal');}
   console.log('SANDBOX',width,scope,'PASS',expected,'actual models',result.previews.length,'proposals');
  }
  const house=await (await page.request.get(BASE+'/api/fixture-house')).json();
  await page.evaluate(data=>window.deliver(data),house);
  await f.locator('#houseStage button[data-view="overview"]').click();
  await f.locator('#houseStage canvas[data-house-models-loaded="6"][data-house-models-failed="0"]').waitFor({timeout:90000});
  await f.locator('#localeChoice').selectOption('zh');
  assert.equal(await f.locator('#houseStage button[data-view="overview"]').textContent(),'3D 鸟瞰');
  await f.locator('#localeChoice').selectOption('de');
  assert.equal(await f.locator('#houseStage button[data-view="overview"]').textContent(),'3D-Übersicht');
  await f.locator('#localeChoice').selectOption('fr');
  assert.equal(await f.locator('#houseStage button[data-view="overview"]').textContent(),'Vue 3D');
  assert.equal(remoteScripts.length,0,remoteScripts.join('\n'));
  assert.equal(errors.length,0,errors.join('\n'));
  assert.ok(models.size>=6);
  console.log('SANDBOX',width,'house PASS, no external scripts, no uncaught errors');
 }finally{await page.close();}
}
}finally{await browser.close();}
})().catch(e=>{console.error(e.stack||e);process.exit(1)});
