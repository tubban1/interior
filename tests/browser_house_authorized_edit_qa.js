/* Browser contract of the native House editor with simulated tool
   transport and server-audited geometry. Full SQL tested independently. */
"use strict";
const {chromium}=require("playwright");
const assert=require("node:assert/strict");
const BASE=process.env.INTERIOR_UI_QA_URL||"http://127.0.0.1:8830";
const PID="imp_"+"a".repeat(32);
const KEY="idk1_"+"Z".repeat(43);
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_BIN||undefined,
   headless:true,args:["--enable-unsafe-swiftshader","--use-angle=swiftshader",
                      "--disable-gpu-sandbox"]});
 try{
  const page=await browser.newPage({viewport:{width:1180,height:850}});
  page.setDefaultTimeout(60000);
  const errors=[];page.on("pageerror",e=>errors.push(e.message));
  await page.addInitScript(({PID,KEY})=>{
    window.__houseCalls=[];
    window.__rev=1;
    window.openai={locale:"zh-CN",toolInput:{arguments:{
       project_id:PID,project_key:KEY}},
      callTool:async(name,args)=>{
       window.__houseCalls.push({name,args});
       if(args.project_id!==PID||args.project_key!==KEY)throw Error("wrong project capability");
       if(name==="edit_design"){
         if(args.expected_revision!==1||
            args.operation.kind!=="house_set_level_elevation"||
            args.operation.level_id!=="upper"||
            args.operation.elevation_cm!==320||
            args.operation.confirm_geometry_change!==true)
            throw Error("unverified house editor edit request");
         window.__rev=2;return {ok:true,saved:true,revision:2};
       }
       if(name==="undo_design"){
         if(args.expected_revision!==2)throw Error("stale undo");
         window.__rev=3;return {ok:true,saved:true,revision:3};
       }
       if(name==="get_scene"){
         const path=window.__rev===2?"/api/house-updated":"/api/house";
         const scene=await (await fetch(path)).json();
         return {...scene,saved:true,revision:window.__rev,project_id:PID};
       }
       if(name==="get_design")return {ok:true,plan:{
         schema:"interior.house.plan.v1",plan_scope:"house"}};
       throw Error("unexpected tool "+name);
      }};
  },{PID,KEY});
  await page.goto(BASE+"/editor",{waitUntil:"domcontentloaded",timeout:65000});
  const initial=await (await page.request.get(BASE+"/api/house")).json();
  await page.evaluate(scene=>window.dispatchEvent(new MessageEvent("message",{
    source:window,data:{jsonrpc:"2.0",method:"ui/notifications/tool-result",
      params:{structuredContent:{...scene,saved:true,revision:1,
                                  project_id:"imp_"+"a".repeat(32)}}}
  })),initial);
  await page.waitForSelector('#houseStage [data-interior-house="geometry_only"]');
  assert.equal(await page.locator("#houseSave").isEnabled(),true,
    "authorized House geometry edit must be enabled");
  assert.equal(await page.locator("#houseUndo").isDisabled(),true);
  const floor=page.locator('#houseStage select[aria-label="House selected floor"]');
  await floor.selectOption("upper");
  assert.equal(await page.locator("#houseElevation").inputValue(),"300");
  await page.locator("#houseElevation").fill("320");
  await page.click("#houseSave");
  await page.waitForFunction(()=>document.querySelector("#status")?.textContent.includes("版本 2"));
  assert.equal(await page.locator("#houseUndo").isEnabled(),true);
  assert.equal(await floor.inputValue(),"ground","refresh returned audited scene");
  await floor.selectOption("upper");
  assert.equal(await page.locator("#houseElevation").inputValue(),"320",
    "editor must display the server revalidated upper level");
  await page.click("#houseUndo");
  await page.waitForFunction(()=>document.querySelector("#status")?.textContent.includes("版本 3"));
  await floor.selectOption("upper");
  assert.equal(await page.locator("#houseElevation").inputValue(),"300",
    "undo must restore saved architecture, not locally repaint numbers");
  const calls=await page.evaluate(()=>window.__houseCalls);
  assert.deepEqual(calls.map(c=>c.name),[
    "edit_design","get_scene","get_design","undo_design","get_scene","get_design"]);
  assert.equal((await page.locator("body").innerText()).includes(KEY),false,
    "project key must never enter UI prose");
  assert.equal(errors.length,0,errors.join("\n"));
  console.log("HOUSE_EDITOR_CHROME authorized create scene → level edit → server revalidate → undo → reload PASS");
  await page.close();
 }finally{await browser.close();}
})().catch(e=>{console.error(e.stack||e);process.exit(1);});
