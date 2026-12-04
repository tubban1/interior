/* Real-browser verification: explicit stair treads + continuous inter-level
   camera interpolation. Local audited synthetic site, NOT compliance approval. */
"use strict";
const {chromium}=require("playwright");
const assert=require("node:assert/strict");
const BASE=process.env.INTERIOR_UI_QA_URL||"http://127.0.0.1:8830";
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_BIN||undefined,
   headless:true,args:["--enable-unsafe-swiftshader","--use-angle=swiftshader",
                      "--disable-gpu-sandbox"]});
 try{
 for(const viewport of [{width:1180,height:850},{width:390,height:844}]){
   const page=await browser.newPage({viewport,deviceScaleFactor:1,locale:"en-US"});
   page.setDefaultTimeout(60000);
   const errors=[];page.on("pageerror",e=>errors.push(e.message));
   try{
     await page.goto(BASE+"/editor",{waitUntil:"domcontentloaded",timeout:65000});
     await page.evaluate(async()=>{
       const data=await (await fetch("/api/stairhouse")).json();
       window.dispatchEvent(new MessageEvent("message",{source:window,
         data:{jsonrpc:"2.0",method:"ui/notifications/tool-result",
               params:{structuredContent:data}}}));
     });
     await page.waitForSelector('#houseStage [data-interior-house="geometry_only"]');
     const floor=page.locator('#houseStage select[aria-label="House selected floor"]');
     assert.equal(await floor.inputValue(),"ground");
     const stairs=page.locator('#houseStage button[data-view="stairs"]');
     assert.equal(await stairs.isDisabled(),false,"verified explicit stair must expose traversal");
     assert.match(await page.locator("#houseStage").textContent(),/Verified stair treads and inter-floor camera path/);
     await stairs.click();
     await page.waitForSelector("#houseStage .interior-walk-pad",{timeout:65000});
     const canvas=page.locator('#houseStage canvas[data-engine^="three.js"]').first();
     let start=await canvas.evaluate(c=>({
       xy:c.dataset.interiorWalkXzCm,shoe:Number(c.dataset.interiorWalkYcm)}));
     assert.ok(start.xy);assert.ok(Math.abs(start.shoe)<2,
       "stair starts at lower landing height");
     await page.keyboard.down("Shift");
     await page.keyboard.down("w");
     await page.waitForFunction(()=>document.querySelector(
         '#houseStage select[aria-label="House selected floor"]')?.value==="upper",
       null,{timeout:60000});
     await page.keyboard.up("w");await page.keyboard.up("Shift");
     const heights=await canvas.evaluate(c=>(c.dataset.interiorWalkHeightTraceCm||"")
       .split(",").filter(Boolean).map(Number));
     const end=Number(await canvas.evaluate(c=>c.dataset.interiorWalkYcm));
     assert.ok(end>287&&end<=310,"must end near real upper elevation, got "+end);
     assert.ok(heights.some(h=>h>60&&h<250),
       "must pass through intermediate physical elevations, not teleport");
     const distinct=heights.filter((h,i)=>i===0||h!==heights[i-1]);
     assert.ok(distinct.length>8,"collision-checked stair motion needs 8+ real substeps");
     for(let i=1;i<distinct.length;i++)
       assert.ok(Math.abs(distinct[i]-distinct[i-1])<50,
         "unexpected vertical jump: "+distinct[i-1]+" to "+distinct[i]);
     assert.equal(await floor.inputValue(),"upper");
     assert.equal(await page.locator('#houseStage button[data-view="walk"]').getAttribute("aria-pressed"),"true");
     await page.click('#houseStage button[data-view="overview"]');
     assert.equal(await page.locator('#houseStage button[data-view="overview"]').getAttribute("aria-pressed"),"true");
     assert.deepEqual(errors,[],errors.join("\n"));
     console.log("STAIR_BROWSER "+viewport.width+" PASS continuous climbed "+end+
                 "cm; "+distinct.length+" collision-checked real shoe heights; upper floor reached");
   }finally{await page.close();}
 }
 }finally{await browser.close();}
 console.log("HOUSE STAIR CHROME 2/2 PASS");
})().catch(e=>{console.error(e.stack||e);process.exit(1);});
