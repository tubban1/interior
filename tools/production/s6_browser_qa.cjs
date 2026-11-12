#!/usr/bin/env node
/* S6: real read-only browser GLB QA. Local-only SHA-pinned HTTP, Playwright/Chrome,
   screenshots; never approve, stage, publish or call external agents.
   Transfer GLB to the browser host through an authorized channel first. */
"use strict";
const fs=require("fs"),path=require("path"),http=require("http"),os=require("os"),crypto=require("crypto");
const hash=p=>crypto.createHash("sha256").update(fs.readFileSync(p)).digest("hex");
function argsOf(a){const v={};for(let i=0;i<a.length;i+=2){if(!a[i]?.startsWith("--")||!a[i+1])throw Error("Need --key value pairs");v[a[i].slice(2)]=a[i+1];}return v}
function loadPlaywright(){try{return require("playwright")}catch{return require(path.join(os.homedir(),"node_modules/playwright"))}}
const html=`<!doctype html><html><head><meta charset="utf-8"><title>Interior independent S6</title>
<style>html,body{margin:0;width:100%;height:100%;background:#e7e2d9}canvas{width:100%;height:100%;display:block}</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.180.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.180.0/examples/jsm/"}}</script></head><body><canvas id="c"></canvas>
<script type="module">
import * as THREE from "three";
import {GLTFLoader} from "three/addons/loaders/GLTFLoader.js";
window.__qa={status:"initializing"};
try {
 const canvas=document.getElementById("c"),renderer=new THREE.WebGLRenderer({canvas,antialias:true,preserveDrawingBuffer:true});
 renderer.setSize(innerWidth,innerHeight,false);renderer.setPixelRatio(1);
 renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.ACESFilmicToneMapping;
 const scene=new THREE.Scene();scene.background=new THREE.Color("#e7e2d9");
 scene.add(new THREE.HemisphereLight(0xffffff,0xb5aa95,3.1));
 const sun=new THREE.DirectionalLight(0xfff4df,2.2);sun.position.set(-4,9,6);scene.add(sun);
 const response=await fetch("/asset.glb",{cache:"no-store"});
 if(!response.ok)throw Error("HTTP "+response.status);
 const buffer=await response.arrayBuffer();
 const gltf=await new Promise((resolve,reject)=>new GLTFLoader().parse(buffer,"",resolve,reject));
 scene.add(gltf.scene);
 const box=new THREE.Box3().setFromObject(gltf.scene),size=new THREE.Vector3(),center=new THREE.Vector3();
 box.getSize(size);box.getCenter(center);
 if(box.isEmpty()||!size.toArray().every(Number.isFinite))throw Error("invalid bounding box");
 let meshes=0,materials=0,triangles=0,untextured=0;
 gltf.scene.traverse(n=>{if(!n.isMesh)return;meshes++;
   if(n.geometry?.getAttribute("position"))triangles+=n.geometry.index?n.geometry.index.count/3:n.geometry.getAttribute("position").count/3;
   for(const m of Array.isArray(n.material)?n.material:[n.material])if(m){materials++;if(!m.map)untextured++;}
 });
 if(!meshes)throw Error("no meshes");
 const span=Math.max(size.length(),.5),camera=new THREE.PerspectiveCamera(40,innerWidth/innerHeight,.01,Math.max(100,span*20));
 window.__renderView=which=>{
   const r=span*1.2+.3;
   const offset=which==="top"?new THREE.Vector3(0,r*1.35,r*.03):which==="side"?new THREE.Vector3(r,r*.45,0):new THREE.Vector3(r*.65,r*.55,r*.85);
   camera.position.copy(center).add(offset);camera.lookAt(center);camera.updateProjectionMatrix();
   renderer.render(scene,camera);const err=renderer.getContext().getError();if(err!==0)throw Error("WebGL error "+err);return err;
 };
 window.__renderView("front");
 window.__qa={status:"rendered",meshes,materials,triangles,untextured_material_assignments:untextured,glb_byte_length:buffer.byteLength,bbox_size_m:size.toArray(),webgl_version:renderer.getContext().getParameter(renderer.getContext().VERSION)};
}catch(e){window.__qa={status:"error",error:String(e.stack||e)}}
</script></body></html>`;
async function main(){
 const a=argsOf(process.argv.slice(2));
 for(const k of ["glb","out","expected-sha","run-id"])if(!a[k])throw Error("Missing --"+k);
 if(!/^[a-zA-Z0-9][a-zA-Z0-9_-]{0,140}$/.test(a["run-id"]))throw Error("unsafe run_id");
 if(!/^[a-f0-9]{64}$/.test(a["expected-sha"]))throw Error("invalid expected SHA");
 const glb=path.resolve(a.glb),out=path.resolve(a.out);
 if(path.extname(glb)!==".glb"||!fs.statSync(glb).isFile())throw Error("not GLB");
 const actual=hash(glb);if(actual!==a["expected-sha"])throw Error("SHA mismatch");
 fs.mkdirSync(out,{recursive:true});
 const {chromium}=loadPlaywright();const errs=[];let browser,server;
 let result;
 try{
  server=http.createServer((req,res)=>{
   const u=new URL(req.url,"http://127.0.0.1");res.setHeader("Cache-Control","no-store");res.setHeader("X-Content-Type-Options","nosniff");
   if(req.method==="GET"&&u.pathname==="/favicon.ico"){res.writeHead(204);res.end();return}
   if(req.method!=="GET"||!(u.pathname==="/"||u.pathname==="/asset.glb")){res.writeHead(404);res.end();return}
   if(u.pathname==="/"){res.setHeader("Content-Type","text/html;charset=utf-8");res.end(html);return}
   res.setHeader("Content-Type","model/gltf-binary");res.setHeader("Content-Length",fs.statSync(glb).size);fs.createReadStream(glb).pipe(res);
  });
  await new Promise((ok,fail)=>{server.once("error",fail);server.listen(0,"127.0.0.1",ok)});
  const chrome=process.platform==="darwin"?"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome":"C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe";
  const opts={headless:true,args:["--enable-webgl","--disable-dev-shm-usage"]};
  if(fs.existsSync(chrome))opts.executablePath=chrome;
  browser=await chromium.launch(opts);
  const ctx=await browser.newContext({viewport:{width:1000,height:680}});
  const page=await ctx.newPage();
  page.on("pageerror",e=>errs.push(String(e)));
  page.on("console",m=>{if(m.type()==="error")errs.push("console:"+m.text())});
  await page.goto("http://127.0.0.1:"+server.address().port+"/",{waitUntil:"domcontentloaded"});
  await page.waitForFunction(()=>window.__qa&&["rendered","error"].includes(window.__qa.status),null,{timeout:Math.max(3000,Math.min(150000,Number(a.timeout||60000)))});
  const qa=await page.evaluate(()=>window.__qa);
  const shots=[];
  if(qa.status==="rendered")for(const view of ["front","side","top"]){
   await page.evaluate(v=>window.__renderView(v),view);
   const file=path.join(out,a["run-id"]+"-"+view+".png");await page.screenshot({path:file});
   shots.push({view,path:file,sha256:hash(file),bytes:fs.statSync(file).size});
  }
  await ctx.close();
  result={schema_version:1,stage:"S6_browser",run_id:a["run-id"],host:os.hostname(),
   glb_sha256:actual,glb_path:glb,observed_at:new Date().toISOString(),
   browser_pass:qa.status==="rendered"&&qa.meshes>0&&shots.length===3&&errs.length===0,
   visual_approved:false,human_approved:false,published:false,metrics:qa,
   console_errors:errs,screenshots:shots};
 }catch(e){
  result={schema_version:1,stage:"S6_browser",run_id:a["run-id"],host:os.hostname(),glb_sha256:actual,
    observed_at:new Date().toISOString(),browser_pass:false,visual_approved:false,
    human_approved:false,published:false,error:String(e.stack||e),console_errors:errs};
 }finally{
  if(browser)await browser.close().catch(()=>{});
  if(server)await new Promise(ok=>server.close(ok));
 }
 const report=path.join(out,a["run-id"]+"-browser.v1.json");
 fs.writeFileSync(report,JSON.stringify(result,null,2)+"\n");
 console.log(JSON.stringify({run_id:a["run-id"],browser_pass:result.browser_pass,report,error:result.error||result.metrics?.error||null}));
 if(!result.browser_pass)process.exitCode=2;
}
main().catch(e=>{console.error(String(e.stack||e));process.exitCode=2});
