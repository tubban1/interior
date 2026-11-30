/* End-to-end native-card House UI QA against a locally audited fake
   specimen. Never accepts the specimen as production GLB or saved House. */
"use strict";
const {chromium}=require("playwright");
const assert=require("node:assert/strict");
const BASE=process.env.INTERIOR_UI_QA_URL||"http://127.0.0.1:8819";
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_BIN||undefined,
   headless:true,args:["--enable-unsafe-swiftshader","--use-angle=swiftshader",
                      "--disable-gpu-sandbox"]});
 const results=[];
 for(const viewport of [{width:1180,height:850},{width:390,height:844}]){
   const page=await browser.newPage({viewport,deviceScaleFactor:1});
   page.setDefaultTimeout(45000);
   const errors=[];
   page.on("pageerror",e=>errors.push(e.message));
   try{
     await page.goto(BASE+"/editor",{waitUntil:"domcontentloaded",timeout:60000});
     await page.evaluate(async()=>{
       const response=await fetch("/api/house");
       if(!response.ok)throw Error("missing synthetic audited House geometry");
       const data=await response.json();
       window.dispatchEvent(new MessageEvent("message",{
         source:window,data:{jsonrpc:"2.0",
           method:"ui/notifications/tool-result",
           params:{structuredContent:data}}}));
     });
     await page.waitForSelector('#houseStage [data-interior-house="geometry_only"]');
     assert.equal(await page.locator("#houseStage").isVisible(),true);
     assert.equal(await page.locator("#roomHomeLayout").isVisible(),false);
     assert.match(await page.locator("#status").textContent(),/House · Geometry preview, not saved/);
     await page.evaluate(()=>window.dispatchEvent(new MessageEvent("message",{source:window,data:{jsonrpc:"2.0",method:"ui/notifications/host-context-changed",params:{locale:"zh-CN"}}})));
     await page.waitForFunction(()=>document.querySelector("#houseStage button[data-view=plan]")?.textContent==="2D 平面");
     assert.match(await page.locator("#status").textContent(),/House · 仅几何预览，未保存/);
     await page.evaluate(()=>window.dispatchEvent(new MessageEvent("message",{source:window,data:{jsonrpc:"2.0",method:"ui/notifications/host-context-changed",params:{locale:"en-US"}}})));
     await page.waitForFunction(()=>document.querySelector("#houseStage button[data-view=plan]")?.textContent==="2D Plan");
     const floor=page.locator('#houseStage select[aria-label="House selected floor"]');
     assert.equal(await floor.locator("option").count(),2);
     const plan=page.locator("#houseStage canvas").first();
     assert.equal(await plan.getAttribute("data-house-level"),"ground");
     assert.equal(await plan.getAttribute("data-outside-segments"),"4");
     await floor.selectOption("upper");
     await page.waitForFunction(()=>document.querySelector("#houseStage canvas")?.dataset.houseLevel==="upper");
     const click=await page.evaluate(()=>{
       const canvas=document.querySelector("#houseStage canvas");
       const stage=canvas.getBoundingClientRect(),w=stage.width,h=stage.height;
       const scale=Math.min((w-130)/1000,(h-130)/800);
       const left=(w-1000*scale)/2,bottom=(h-800*scale)/2;
       return {x:stage.x+left+400*scale,y:stage.y+h-bottom-350*scale};
     });
     await page.mouse.click(click.x,click.y);
     await page.waitForFunction(()=>document.querySelector("#houseStage canvas")?.dataset.selectedStructuralItem==="real_stairwell");
     await page.mouse.click(click.x,click.y);
     await page.waitForFunction(()=>document.querySelector("#houseStage canvas")?.dataset.selectedStructuralItem==="");
     await page.click('#houseStage button[data-view="overview"]');
     await page.waitForSelector('#houseStage canvas[data-engine^="three.js"]',{timeout:60000});
     await page.click('#houseStage button[data-view="all"]');
     assert.equal(await page.locator('#houseStage button[data-view="all"]').getAttribute("aria-pressed"),"true");
     await page.click('#houseStage button[data-view="walk"]');
     await page.waitForSelector("#houseStage .interior-walk-pad",{timeout:60000});
     const ground3d=page.locator("#houseStage canvas[data-engine]").first();
     const before=await ground3d.getAttribute("data-interior-walk-xz-cm");
     assert.ok(before,"house walkthrough must start inside physical storey");
     await page.keyboard.down("w");
     await page.waitForTimeout(450);
     await page.keyboard.up("w");
     const after=await ground3d.getAttribute("data-interior-walk-xz-cm");
     assert.notEqual(after,before,"House camera must move on validated upper floor");
     await floor.selectOption("ground");
     assert.equal(await page.locator('#houseStage button[data-view="overview"]').getAttribute("aria-pressed"),"true");
     await page.click('#houseStage button[data-view="plan"]');
     assert.equal(await page.locator("#houseStage canvas").first().getAttribute("data-house-level"),"ground");
     assert.equal(errors.length,0,errors.join("\n"));
     console.log("HOUSE "+viewport.width+"x"+viewport.height+" PASS audited 2-storey floor hole selection, 3D all-level mesh, first-person motion and explicit level teleport");
     results.push(viewport.width);
   }finally{await page.close();}
 }
 await browser.close();
 assert.deepEqual(results,[1180,390]);
 console.log("HOUSE REAL CHROME QA 2/2 PASS");
})().catch(e=>{console.error(e.stack||e);process.exit(1);});
