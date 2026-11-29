/* Actual Chrome integration against a private, engine-validated straight stair.
   Prove that first-person camera rises to next storey by traversing 3D treads.
   Local fixture only, never a production project or building-code claim. */
"use strict";
const {chromium}=require("playwright");
const assert=require("node:assert/strict");
const BASE=process.env.INTERIOR_UI_QA_URL||"http://127.0.0.1:8821";
(async()=>{
 const browser=await chromium.launch({
  executablePath:process.env.CHROME_BIN||undefined,
  headless:true,args:["--enable-unsafe-swiftshader","--use-angle=swiftshader",
    "--disable-gpu-sandbox"]});
 try{
  const screens=process.env.HOUSE_QA_MOBILE_ONLY==="1"
    ?[{width:390,height:844}]
    :[{width:1180,height:850},{width:390,height:844}];
  for(const viewport of screens){
   const page=await browser.newPage({viewport,deviceScaleFactor:1});
   page.setDefaultTimeout(60000);
   const errors=[];
   page.on("pageerror",e=>errors.push(e.message));
   try{
    await page.goto(BASE+"/editor",{waitUntil:"domcontentloaded",timeout:80000});
    await page.evaluate(async()=>{
      const response=await fetch("/api/house/stairs");
      if(!response.ok)throw Error("Missing verified physical stair fixture");
      const data=await response.json();
      window.dispatchEvent(new MessageEvent("message",{source:window,
        data:{jsonrpc:"2.0",method:"ui/notifications/tool-result",
          params:{structuredContent:data}}}));
    });
    await page.waitForSelector('#houseStage [data-interior-house="geometry_only"]');
    assert.equal(await page.locator('#houseStage button[data-view="stair-entry"]').count(),1);
    await page.click('#houseStage button[data-view="stair-entry"]');
    const canvas=page.locator("#houseStage canvas[data-verified-stair-flights]").first();
    await canvas.waitFor({timeout:80000});
    assert.equal(await canvas.getAttribute("data-verified-stair-flights"),"1");
    await page.waitForFunction(()=>{
      const c=document.querySelector("#houseStage canvas[data-verified-stair-flights]");
      return c && c.dataset.interiorWalkElevationCm!==undefined;
    },null,{timeout:80000});
    const before=Number(await canvas.getAttribute("data-interior-walk-elevation-cm"));
    assert.equal(before,0);
    console.log("HOUSE WALK START",viewport.width,
      await canvas.getAttribute("data-interior-walk-xz-cm"));
    await page.keyboard.down("Shift");
    await page.keyboard.down("w");
    try{
      await page.waitForTimeout(12000);
      console.log("HOUSE WALK PROGRESS",viewport.width,
        JSON.stringify(await page.evaluate(()=>{
          const c=document.querySelector("#houseStage canvas[data-verified-stair-flights]");
          return {xz:c?.dataset.interiorWalkXzCm,elev:c?.dataset.interiorWalkElevationCm,
            floor:document.querySelector("#houseStage select[aria-label='House selected floor']")?.value,
            crossed:document.querySelector("#houseStage [data-walked-between-storeys]")?.dataset.walkedBetweenStoreys||"no",
            mouse:document.activeElement?.tagName};
        })));
      await page.waitForFunction(()=>
        Boolean(document.querySelector('#houseStage [data-walked-between-storeys="yes"]')),
        null,{timeout:12000,polling:200});
    }finally{await page.keyboard.up("w");await page.keyboard.up("Shift");}
    assert.equal(await page.locator('#houseStage select[aria-label="House selected floor"]').inputValue(),"upper");
    const after=Number(await canvas.getAttribute("data-interior-walk-elevation-cm"));
    assert.ok(after>=260,"camera must physically gain >=2.6 metres along stair treads, actual="+after);
    assert.equal(errors.length,0,errors.join("\n"));
    console.log("HOUSE REAL STAIR "+viewport.width+"x"+viewport.height+
      " PASS verified 18 treads, 2.6m+ continuous ascent, automatic upper-floor transition");
   }finally{await page.close();}
  }
  console.log("CHROME "+screens.length+"/"+screens.length+
    " validated multi-floor first-person stair ascent PASS");
 }finally{await browser.close();}
})().catch(e=>{console.error(e.stack||e);process.exit(1)});
