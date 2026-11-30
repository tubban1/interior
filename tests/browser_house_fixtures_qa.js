const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const BASE=process.env.INTERIOR_UI_QA_URL||'http://127.0.0.1:8819';
(async()=>{
const browser=await chromium.launch({executablePath:process.env.CHROME_BIN||undefined,headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader','--disable-gpu-sandbox']});
try{
for(const width of [1180,390]){
 const page=await browser.newPage({viewport:{width,height:850}});
 const errors=[],urls=new Set();page.on('pageerror',e=>errors.push(e.message));page.on('response',r=>{if(r.status()===200&&r.url().endsWith('.glb'))urls.add(r.url());});
 try{
  await page.addInitScript(()=>{const pid='imp_'+'a'.repeat(32);window.rev=1;window.calls=[];window.openai={locale:'en-US',toolInput:{arguments:{project_id:pid}},callTool:async(name,args)=>{
   if(args.project_id!==pid||'project_key' in args||'owner_id' in args)throw Error('credential exposure');
   window.calls.push({name,args});
   if(name==='edit_design'){
    if(args.expected_revision!==window.rev)throw Error('wrong revision');
    if(window.rev===1){
     if(args.operation.kind!=='house_set_furniture'||args.operation.furniture[0].position_cm[0]!==380)throw Error('wrong furniture operation');
    }else if(window.rev===2){
     if(args.operation.kind!=='house_set_facade_openings')throw Error('wrong opening operation');
     const door=args.operation.facade_openings.find(o=>o.id==='entrance');
     if(door.offset_cm!==120||door.width_cm!==91.65)return {ok:false,error:{code:'FIXTURE_PRODUCT_FIT',message:'Opening cannot fit existing product'}};
    }else throw Error('unexpected edit');
    window.rev++;return {ok:true,saved:true,revision:window.rev};
   }
   if(name==='get_design')return {ok:true,project:{revision:window.rev}};
   if(name==='get_scene'){const data=await(await fetch(window.rev===3?'/api/fixture-house-opening':window.rev===2?'/api/fixture-house-updated':'/api/fixture-house')).json();return {...data,saved:true,revision:window.rev,project_id:pid};}
   throw Error('unknown tool');
  }};});
  await page.goto(BASE+'/editor',{waitUntil:'domcontentloaded',timeout:60000});
  await page.evaluate(async()=>{const data=await(await fetch('/api/fixture-house')).json();window.dispatchEvent(new MessageEvent('message',{source:window,data:{jsonrpc:'2.0',method:'ui/notifications/tool-result',params:{structuredContent:{...data,saved:true,revision:1,project_id:'imp_'+'a'.repeat(32)}}}}));});
  await page.waitForSelector('#analyticMove:enabled');
  await page.locator('#analyticItem').selectOption('desk');
  await page.locator('#analyticX').fill('380');
  await page.click('#analyticMove');
  await page.waitForFunction(()=>document.querySelector('#status').textContent.includes('revision 2'));
  assert.equal(await page.locator('#analyticX').inputValue(),'380');
  await page.locator('#analyticOpening').selectOption('facade|entrance');
  await page.locator('#analyticWidth').fill('100');
  await page.locator('#analyticOffset').fill('120');
  await page.click('#analyticSaveOpening');
  await page.waitForFunction(()=>document.querySelector('#analyticNotice').textContent.includes('Opening cannot fit existing product'));
  assert.ok((await page.locator('#status').textContent()).includes('revision 2'));
  await page.locator('#analyticWidth').fill('91.65');
  await page.locator('#analyticOffset').fill('120');
  await page.click('#analyticSaveOpening');
  await page.waitForFunction(()=>document.querySelector('#status').textContent.includes('revision 3'));
  assert.equal(await page.locator('#analyticOffset').inputValue(),'120');
  await page.click('#houseStage button[data-view="overview"]');
  await page.waitForSelector('#houseStage canvas[data-house-models-loaded="6"][data-house-models-failed="0"]',{timeout:65000});
  assert.ok(urls.size>=6,'All six actual GLB network responses required');
  assert.equal(errors.length,0,errors.join('\n'));
  console.log('HOUSE FIXTURES '+width+' six actual GLBs + native move + rejected/accepted opening edits + refresh PASS');
 }finally{await page.close();}
}
}finally{await browser.close();}
})().catch(e=>{console.error(e.stack||e);process.exit(1);});
