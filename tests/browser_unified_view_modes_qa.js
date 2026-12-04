const {chromium}=require("playwright");
const os=require("node:os");
const path=require("node:path");
const assert=require("node:assert/strict");
const BASE=process.env.INTERIOR_UI_QA_URL||"http://127.0.0.1:8819";
const HANDLE="imp_"+"0".repeat(32);
const wait=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 const browser=await chromium.launch({
  executablePath:process.env.CHROME_BIN||undefined,
  headless:true,args:["--enable-unsafe-swiftshader","--use-angle=swiftshader","--disable-gpu-sandbox"]
 });
 let passed=0;
 async function newPage(viewport){
  const page=await browser.newPage({viewport,deviceScaleFactor:1});
  page.setDefaultTimeout(60000);
  const issues=[];
  page.on("pageerror",e=>issues.push(e.message));
  page.on("console",msg=>{if(msg.type()==="error"&& !/invalid\.example|GLB model loading failed|Failed to load resource/.test(msg.text()))issues.push("console:"+msg.text().slice(0,240));});
  return {page,issues};
 }
 async function checkRoom(viewport){
  const {page,issues}=await newPage(viewport);
  try{
   await page.goto(BASE+"/view/test#v=localqa",{waitUntil:"domcontentloaded",timeout:90000});
   await page.waitForFunction(()=>document.querySelector("#loading")?.classList.contains("hidden"),{timeout:35000});
   assert.equal(await page.locator(".brandMark").getAttribute("src"),"/logo.png");
   await page.click("#planView");
   const overlay=page.locator("#planDimensions");
   assert.equal(await overlay.getAttribute("hidden"),null,"plan annotations shown");
   assert.ok(Number(await overlay.getAttribute("data-room-width-cm"))===600);
   assert.ok((await overlay.locator("text").count())>=2,"perimeter measurements visible");
   assert.equal(await overlay.getAttribute("data-measured-furniture-count"),"0");
   const box=await overlay.locator('[data-object-id="room_sofa"]').boundingBox();
   assert.ok(box,"furniture selectable");
   const point={x:box.x+box.width/2,y:box.y+box.height/2};
   await page.mouse.click(point.x,point.y);
   await page.waitForFunction(()=>document.querySelector("#planDimensions")?.getAttribute("data-measured-furniture-count")==="1");
   assert.equal(await overlay.locator("[data-measured-item]").count(),1);
   await page.mouse.click(point.x,point.y);
   await page.waitForFunction(()=>document.querySelector("#planDimensions")?.getAttribute("data-measured-furniture-count")==="0");
   await page.click("#walkView");
   assert.equal(await page.locator("#walkView").getAttribute("aria-pressed"),"true");
   assert.equal(await page.locator(".interior-walk-pad").count(),1);
   const walkCanvas=page.locator("canvas").first();
   const posBefore=await walkCanvas.getAttribute("data-interior-walk-xz-cm");
   assert.ok(posBefore,"walk mode must expose a real scene position");
   await page.keyboard.down("w");
   await page.waitForFunction(before=>document.querySelector("canvas")?.dataset.interiorWalkXzCm!==before,
     posBefore,{timeout:20000});
   await page.keyboard.up("w");
   const posAfter=await walkCanvas.getAttribute("data-interior-walk-xz-cm");
   assert.notEqual(posBefore,posAfter,"W must move camera within real walkable floor");
   await page.screenshot({path:path.join(os.tmpdir(),"interior-qa-room-"+viewport.width+".png")});
   assert.deepEqual(issues.filter(x=>!/NetworkError|ERR_/i.test(x)),[],issues.join("\n"));
   console.log("ROOM "+viewport.width+"x"+viewport.height+" PASS perimeter+item toggle+walk; image recorded");
   passed++;
  }finally{await page.close();}
 }
 async function checkHome(viewport){
  const {page,issues}=await newPage(viewport);
  try{
   await page.goto(BASE+"/v2/view/"+HANDLE+"#v=localqa",{waitUntil:"domcontentloaded",timeout:90000});
   await page.waitForFunction(()=>document.querySelector("#status")?.dataset.renderStarted==="yes",{timeout:35000});
   assert.equal(await page.locator("header img").getAttribute("src"),"/logo.png");
   await page.click("#planView");
   const overlay=page.locator("#planDimensions");
   await page.waitForFunction(()=>document.querySelector("#planDimensions")?.dataset.perimeterSegmentCount==="4");
   assert.equal(await overlay.getAttribute("data-measured-furniture-count"),"0");
   const point=await page.evaluate(()=>{
     const svg=document.querySelector("#planDimensions");
     const marker=svg.querySelector('[data-item-key="living|sofa_01"]');
     if(!marker)throw Error("furniture measurement anchor missing");
     const bounds=svg.getBoundingClientRect();
     return {x:bounds.x+Number(marker.getAttribute("cx")),
             y:bounds.y+Number(marker.getAttribute("cy"))};
   });
   await page.mouse.click(point.x,point.y);
   await page.waitForFunction(()=>document.querySelector("#planDimensions")?.dataset.measuredFurnitureCount==="1");
   await page.mouse.click(point.x,point.y);
   await page.waitForFunction(()=>document.querySelector("#planDimensions")?.dataset.measuredFurnitureCount==="0");
   await page.click("#walkView");
   assert.equal(await page.locator("#walkView").getAttribute("aria-pressed"),"true");
   assert.equal(await page.locator(".interior-walk-pad").count(),1);
   const walkCanvas=page.locator("canvas").first();
   const posBefore=await walkCanvas.getAttribute("data-interior-walk-xz-cm");
   assert.ok(posBefore,"walk mode must expose a real scene position");
   await page.keyboard.down("w");
   await page.waitForFunction(before=>document.querySelector("canvas")?.dataset.interiorWalkXzCm!==before,
     posBefore,{timeout:20000});
   await page.keyboard.up("w");
   const posAfter=await walkCanvas.getAttribute("data-interior-walk-xz-cm");
   assert.notEqual(posBefore,posAfter,"W must move camera within real walkable floor");
   await page.screenshot({path:path.join(os.tmpdir(),"interior-qa-home-"+viewport.width+".png")});
   assert.deepEqual(issues.filter(x=>!/NetworkError|ERR_/i.test(x)),[],issues.join("\n"));
   console.log("HOME "+viewport.width+"x"+viewport.height+" PASS perimeter+item toggle+walk");
   passed++;
  }finally{await page.close();}
 }
 async function checkEditor(){
  const {page,issues}=await newPage({width:1112,height:800});
  try{
   await page.goto(BASE+"/editor",{waitUntil:"domcontentloaded",timeout:90000});
   await page.evaluate(async()=>{
      const data=await (await fetch("/api/v2/scene/"+("imp_"+"0".repeat(32)))).json();
      window.dispatchEvent(new MessageEvent("message",{
        source:window,data:{jsonrpc:"2.0",method:"ui/notifications/tool-result",
          params:{structuredContent:data}},
      }));
   });
   await page.waitForFunction(()=>document.querySelector("#info")?.textContent.includes("Rooms"),{timeout:9000});
   assert.equal(await page.locator("#plan").getAttribute("data-measured-item-id"),"");
   const point=await page.evaluate(()=>{
     const c=document.querySelector("#plan"),b=c.getBoundingClientRect(),
       w=Math.max(310,c.clientWidth||650),h=Math.max(280,c.clientHeight||345),
       s=Math.min((w-160)/800,(h-160)/400),
       dx=(w-800*s)/2,dy=(h-400*s)/2;
     return {x:b.x+dx+200*s,y:b.y+h-dy-175*s};
   });
   await page.mouse.click(point.x,point.y);
   await page.waitForFunction(()=>document.querySelector("#plan")?.dataset.measuredItemId==="sofa_01");
   await page.mouse.click(point.x,point.y);
   await page.waitForFunction(()=>document.querySelector("#plan")?.dataset.measuredItemId==="");
   await page.click("#bWalk");
   await page.waitForSelector("#three .interior-walk-pad",{timeout:35000});
   assert.equal(await page.locator("#bWalk").getAttribute("aria-pressed"),"true");
   await page.screenshot({path:path.join(os.tmpdir(),"interior-qa-embedded-card.png")});
   assert.deepEqual(issues.filter(x=>!/NetworkError|ERR_/i.test(x)),[],issues.join("\n"));
   console.log("CHATGPT CARD desktop PASS dimensions toggle + embedded first-person");
   passed++;
  }finally{await page.close();}
 }
 try{
  await checkRoom({width:1365,height:870});
  await checkHome({width:1280,height:850});
  await checkEditor();
  await checkRoom({width:390,height:844});
  await checkHome({width:390,height:844});
  console.log("PASS "+passed+" verified browser scenarios");
 }finally{await browser.close();}
})().catch(e=>{console.error(e.stack||e);process.exit(1)});
