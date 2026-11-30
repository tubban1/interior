/* Native-card WebGL regression with an actually published GLB, not mocked media. */
const {chromium}=require('playwright');
const assert=require('node:assert/strict');
(async()=>{
const browser=await chromium.launch({executablePath:process.env.CHROME_BIN||undefined,headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader','--disable-gpu-sandbox']});
try{
for(const width of [1180,390]){
 const page=await browser.newPage({viewport:{width,height:850},deviceScaleFactor:1});
 try{
  const errors=[], glb=[];page.on('pageerror',e=>errors.push(e.message));page.on('response',r=>{if(r.url().endsWith('.glb'))glb.push([r.status(),r.url()]);});
  await page.goto((process.env.INTERIOR_UI_QA_URL||'http://127.0.0.1:8819')+'/editor',{waitUntil:'domcontentloaded',timeout:60000});
  await page.evaluate(async()=>{const data=await (await fetch('/api/furnished-house')).json();window.dispatchEvent(new MessageEvent('message',{source:window,data:{jsonrpc:'2.0',method:'ui/notifications/tool-result',params:{structuredContent:data}}}));});
  await page.waitForSelector('#houseStage canvas[data-furniture-count="1"][data-partition-count="3"][data-facade-opening-count="1"]');
  await page.click('#houseStage button[data-view="overview"]');
  await page.waitForSelector('#houseStage canvas[data-house-models-loaded="1"][data-house-models-failed="0"]',{timeout:45000});
  assert.ok(glb.some(([code,url])=>code===200&&url.includes('chair/dining_wood')),'real Blob response required');
  await page.click('#houseStage button[data-view="all"]');
  await page.waitForSelector('#houseStage canvas[data-house-models-loaded="2"][data-house-models-failed="0"]',{timeout:45000});
  await page.click('#houseStage button[data-view="plan"]');
  await page.locator('#houseStage select').selectOption('upper');
  await page.waitForSelector('#houseStage canvas[data-house-level="upper"][data-furniture-count="1"][data-partition-count="3"]');
  assert.equal(errors.length,0,errors.join('\n'));
  console.log(`HOUSE ${width} real published GLB + partition/facade 2D/3D PASS`);
 }finally{await page.close();}
}
}finally{await browser.close();}
})().catch(e=>{console.error(e.stack||e);process.exit(1);});
