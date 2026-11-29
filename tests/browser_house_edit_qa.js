/* Chrome contract QA for the SAME native MCP card's private House controls.
   UI tool backend is a local mock; real transactions are independently tested
   against local PostgreSQL in test_house_real_store_e2e.py. */
const {chromium}=require("playwright"),assert=require("node:assert/strict");
const BASE=process.env.INTERIOR_UI_QA_URL||"http://127.0.0.1:8821";
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_BIN||undefined,
  headless:true,args:["--enable-unsafe-swiftshader","--use-angle=swiftshader","--disable-gpu-sandbox"]});
 const page=await browser.newPage({viewport:{width:1130,height:820}});
 page.setDefaultTimeout(50000);
 const errors=[];page.on("pageerror",e=>errors.push(e.message));
 try{
  await page.goto(BASE+"/editor-unified",{waitUntil:"domcontentloaded",timeout:70000});
  await page.evaluate(async()=>{
   const base=await (await fetch("/api/house/saved")).json();
   const state={scene:base,original:structuredClone(base),calls:[]};
   window.__houseQA=state;
   window.openai={locale:"zh",callTool:async(name,args)=>{
     state.calls.push({name,args});
     if(name==="edit_design"){
       if(args.expected_revision!==state.scene.revision)throw Error("wrong revision");
       if(args.operation?.kind!=="set_house_level")throw Error("wrong House operation");
       const id=args.operation.level_id;
       const incoming=args.operation.level;
       const target=state.scene.levels.find(l=>l.id===id);
       if(!target)throw Error("unknown level");
       target.elevation_cm=incoming.elevation_cm;
       target.clear_height_cm=incoming.clear_height_cm;
       state.scene.edit_source.storeys=state.scene.edit_source.storeys.map(l=>
         l.id===id?structuredClone(incoming):l);
       state.scene.revision++;
       return {structuredContent:{ok:true,saved:true,revision:state.scene.revision}};
     }
     if(name==="undo_design"){
       if(args.expected_revision!==state.scene.revision)throw Error("stale undo");
       const next=state.scene.revision+1;
       state.scene=structuredClone(state.original);state.scene.revision=next;
       return {structuredContent:{ok:true,saved:true,revision:next}};
     }
     if(name==="get_scene")return {structuredContent:state.scene};
     if(name==="get_design")return {structuredContent:{ok:true,plan:{site:state.scene.edit_source}}};
     throw Error("unexpected tool "+name);
   }};
   window.dispatchEvent(new MessageEvent("message",{source:window,data:{
     jsonrpc:"2.0",method:"ui/notifications/tool-input",
     params:{arguments:{project_id:base.project_id,project_key:"secret-card-test-only"}}}}));
   window.dispatchEvent(new MessageEvent("message",{source:window,data:{
     jsonrpc:"2.0",method:"ui/notifications/tool-result",
     params:{structuredContent:base}}}));
  });
  await page.waitForSelector("#houseEditControls:visible");
  assert.equal(await page.locator("#houseEditHeight").inputValue(),"270");
  await page.locator("#houseEditHeight").fill("260");
  await page.click("#houseSaveLevel");
  await page.waitForFunction(()=>document.querySelector("#houseEditMessage")?.textContent.includes("已验证并保存"),null,{timeout:20000});
  assert.equal(await page.locator("#houseEditHeight").inputValue(),"260");
  assert.match(await page.locator("#status").textContent(),/Saved geometry draft/);
  await page.click("#houseUndo");
  await page.waitForFunction(()=>document.querySelector("#houseEditMessage")?.textContent.includes("已撤销"),null,{timeout:20000});
  assert.equal(await page.locator("#houseEditHeight").inputValue(),"270");
  const tools=await page.evaluate(()=>window.__houseQA.calls.map(c=>({name:c.name,
    revision:c.args.expected_revision,kind:c.args.operation?.kind,hasKey:!!c.args.project_key})));
  assert.equal(tools[0].name,"edit_design");
  assert.equal(tools[0].revision,1);
  assert.equal(tools[0].kind,"set_house_level");
  assert.equal(tools[0].hasKey,true);
  assert.ok(tools.some(t=>t.name==="undo_design"&&t.revision===2));
  assert.equal(await page.locator("#houseStage").isVisible(),true);
  assert.equal(await page.locator("#roomHomeLayout").isVisible(),false);
  assert.equal(errors.length,0,errors.join("\n"));
  console.log("NATIVE HOUSE CARD PASS verified-only floor height edit, private tool invocation, read-back revision and undo");
 }finally{await page.close();await browser.close();}
})().catch(e=>{console.error(e.stack||e);process.exit(1)});
