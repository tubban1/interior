"use strict";
/* Real Chrome movement on engine-validated multi-level stair mesh. A local
   synthetic fixture, not a production home or building code certification. */
const {chromium}=require("playwright");
const assert=require("node:assert/strict");
const BASE=process.env.INTERIOR_UI_QA_URL||"http://127.0.0.1:8821";
const WIDTH=Number(process.env.INTERIOR_UI_QA_WIDTH||1180);
const HEIGHT=Number(process.env.INTERIOR_UI_QA_HEIGHT||850);
(async()=>{
 const browser=await chromium.launch({
   executablePath:process.env.CHROME_BIN||undefined,
   headless:true,
   args:["--enable-unsafe-swiftshader","--use-angle=swiftshader",
         "--disable-gpu-sandbox"]
 });
 const page=await browser.newPage({viewport:{width:WIDTH,height:HEIGHT},deviceScaleFactor:1});
 page.setDefaultTimeout(75000);
 const errors=[];
 page.on("pageerror",e=>errors.push(e.message));
 try{
   await page.goto(BASE+"/editor",{waitUntil:"domcontentloaded",timeout:90000});
   await page.evaluate(async()=>{
     const source=await fetch("/api/stair-house");
     if(!source.ok)throw Error("Stair fixture unavailable");
     const data=await source.json();
     window.dispatchEvent(new MessageEvent("message",{
       source:window,data:{
         jsonrpc:"2.0",method:"ui/notifications/tool-result",
         params:{structuredContent:data}
       }
     }));
   });
   await page.waitForSelector('#houseStage [data-interior-house="geometry_only"]');
   const start=page.locator('#houseStage button[data-view="stair-start"]');
   assert.equal(await start.isVisible(),true);
   const stage=page.locator("#houseStage");
   assert.match(await stage.textContent(),/真实直梯踏步路径/);
   await start.click();
   const canvas=page.locator("#houseStage canvas[data-engine]").first();
   await page.waitForSelector("#houseStage .interior-walk-pad");
   assert.equal(await page.locator("#houseStage .interior-walk-pad button").count(),4);
   await page.waitForFunction(()=>{
     const c=document.querySelector("#houseStage canvas[data-engine]");
     return c?.dataset?.interiorWalkXzCm==="400,120"&&
            c?.dataset?.interiorWalkHeightCm==="0";
   });
   console.log("STAIR_WALK_START 0cm ground x400,y120");
   await page.keyboard.down("w");
   try{
     await page.waitForFunction(()=>{
       const c=document.querySelector("#houseStage canvas[data-engine]");
       return c?.dataset?.interiorWalkHeightCm==="300" &&
          document.querySelector("#houseStage select[aria-label='House selected floor']")?.value==="upper";
     },null,{timeout:55000,polling:150});
   }finally{await page.keyboard.up("w");}
   const result=await page.evaluate(()=>{
     const c=document.querySelector("#houseStage canvas[data-engine]");
     return {height:c?.dataset.interiorWalkHeightCm,
       pos:c?.dataset.interiorWalkXzCm,
       floor:document.querySelector("#houseStage select[aria-label='House selected floor']")?.value,
       traversal:document.querySelector("#houseStage [role='status']")?.dataset.stairTraversalLevel};
   });
   assert.equal(result.height,"300");
   assert.equal(result.floor,"upper");
   assert.equal(result.traversal,"upper");
   console.log("STAIR_WALK_REAL_RISERS_PASS",JSON.stringify(result));
   await page.screenshot({path:"/tmp/interior-stair-real-browser-"+WIDTH+".png"});
   await page.locator("#houseStage select[aria-label='House selected floor']").selectOption("ground");
   assert.equal(await page.locator('#houseStage button[data-view="overview"]')
                         .getAttribute("aria-pressed"),"true");
   assert.equal(errors.length,0,errors.join("; "));
   console.log("HOUSE STAIR CHROME PASS "+WIDTH+"x"+HEIGHT+" real 0->300cm vertical motion, no teleport, level selection");
 }finally{await page.close();await browser.close();}
})().catch(e=>{console.error(e.stack||e);process.exit(1);});
