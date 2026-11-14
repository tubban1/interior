/** Manual browser E2E for the embedded MCP App's actual HTML resource.
 * Run on an authorized developer machine with playwright installed:
 *   node tests/browser_icon_ui_qa.js
 * No external server, credentials, or production user designs.
 */
const { chromium } = require('playwright');
const fs = require('fs');
const os = require('os');
const path = require('path');
const assert = require('assert/strict');
const http = require('http');

const root = path.resolve(__dirname, '..');
const card = path.join(root, 'cloud/ui/scene-card-v1.html');
const viewer = path.join(root, 'cloud/ui/viewer.html');
const scene = {
  ok: true, status: 'ready', completion: 'furnished_scene',
  revision: 4, design_id: 'imd_aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa',
  viewer_url: 'https://interior.world2.co/view/imd_browser_icon_qa#v=test-signed-view-only',
  room: {zones:[{id:'zone_01',polygon_cm:[[0,0],[400,0],[400,350],[0,350]]}],outline_cm:[[0,0],[400,0],[400,350],[0,350]],
    floor_color:'#795640', wall_color:'#647184', room_function:'bedroom'},
  objects: [
    {id:'child_bed', family:'child_bed', form:'low', position_cm:[115,95,0],rotation_deg:0,zone:'zone_01',extent_xy_cm:[155,83]},
    {id:'children_desk',family:'children_desk',form:'adjustable',position_cm:[310,80,0],extent_xy_cm:[110,65]},
    {id:'wardrobe',family:'wardrobe',form:'sliding',position_cm:[120,270,0],extent_xy_cm:[180,68]},
    {id:'bookcase',family:'shelf',form:'bookcase',position_cm:[335,255,0],extent_xy_cm:[80,32]},
  ],
};
const harnessPath = path.join(os.tmpdir(), 'interior-card-icon-harness-20261114.html');
const encodedCard = 'file://' + card;
fs.writeFileSync(harnessPath, `<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1">
<style>html,body{margin:0;padding:0;background:#ddd}iframe{display:block;width:100%;max-width:640px;height:480px;margin:auto;border:0}</style></head>
<body><iframe id="app" title="Interior MCP App" src="${encodedCard}"></iframe>
<script>window.__hostMessages=[];window.addEventListener('message',e=>{if(e.source!==document.querySelector('iframe').contentWindow)return;window.__hostMessages.push(e.data);if(e.data.method==='ui/initialize')e.source.postMessage({jsonrpc:'2.0',id:e.data.id,result:{protocolVersion:'2026-01-26',hostCapabilities:{}}},'*');});</script>
</body></html>`);

(async()=>{
  const chrome = process.platform === 'darwin' ? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome' : undefined;
  const browser = await chromium.launch({headless:true,executablePath:chrome});
  const results = [];
  const server=http.createServer((req,res)=>{
    const url=(req.url||'').split('?')[0];
    const target=url.startsWith('/view/') ? viewer :
      url==='/viewer.css' ? path.join(root,'cloud/public/viewer.css') :
      url==='/viewer.js' ? path.join(root,'cloud/public/viewer.js') :
      url==='/item_appearance.js' ? path.join(root,'cloud/public/item_appearance.js') : null;
    if(!target){res.writeHead(404);res.end('Not found');return;}
    res.writeHead(200,{'Content-Type':target.endsWith('.css')?'text/css':target.endsWith('.js')?'text/javascript':'text/html'});
    fs.createReadStream(target).pipe(res);
  });
  await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
  const origin='http://127.0.0.1:'+server.address().port;
  try {
    for(const width of [390,1440]) {
      const page=await browser.newPage({viewport:{width,height:900}});
      const errors=[];
      page.on('pageerror',e=>errors.push(e.message));
      await page.goto('file://' + harnessPath);
      const frame = page.frameLocator('#app');
      await frame.locator('#floor').waitFor({state:'visible'});
      await page.evaluate(s=>document.querySelector('#app').contentWindow.postMessage(
        {jsonrpc:'2.0',method:'ui/notifications/tool-result',params:s},'*'),scene);
      await frame.locator('#items button').first().waitFor({state:'visible'});
      const buttonInfo=await frame.locator('#floor,#iso,#open').evaluateAll(buttons=>buttons.map(b=>({
        id:b.id,label:b.getAttribute('aria-label'),title:b.getAttribute('title'),
        visibleText:b.textContent.trim(), iconHref:b.querySelector('svg use')?.getAttribute('href'),
        boxWidth:b.getBoundingClientRect().width, iconWidth:b.querySelector('svg')?.getBoundingClientRect().width
      })));
      assert.deepEqual(buttonInfo.map(x=>x.id),['floor','iso','open']);
      assert.deepEqual(buttonInfo.map(x=>x.visibleText),['','','']);
      assert(buttonInfo.every(x=>x.label&&x.title&&x.iconHref&&x.boxWidth>=38&&x.iconWidth>=18));
      assert.equal(await frame.locator('#items button').count(),scene.objects.length);
      assert.equal(await frame.locator('#items button').first().getAttribute('title'),'child bed · low · child bed');
      assert.equal(await frame.locator('#items button').first().locator('svg use').getAttribute('href'),'#ic-bed');
      await frame.locator('#iso').click();
      assert.equal(await frame.locator('#iso').getAttribute('aria-pressed'),'true');
      assert.equal(await frame.locator('#floor').getAttribute('aria-pressed'),'false');
      await frame.locator('#floor').focus();
      await page.keyboard.press('Enter');
      assert.equal(await frame.locator('#floor').getAttribute('aria-pressed'),'true');
      await frame.locator('#items button').first().click();
      assert.equal(await frame.locator('#items button').first().getAttribute('aria-pressed'),'true');
      assert.match(await frame.locator('#hint').innerText(),/child bed/i);
      assert.equal(await frame.locator('#open').isDisabled(),false);
      await frame.locator('#open').click();
      await page.waitForTimeout(100);
      const opens=await page.evaluate(()=>window.__hostMessages.filter(x=>x.method==='ui/open-link'));
      assert.equal(opens.length,1);
      assert.equal(opens[0].params.url,scene.viewer_url);
      // MCP Apps host tool-input grants editing only to this first-party
      // in-memory widget. No URL or DOM ever receives the owner key.
      await page.evaluate((seed)=>{
        window.__qaScene=seed;
        window.addEventListener('message',event=>{
          if(event.source!==document.querySelector('iframe').contentWindow) return;
          const m=event.data;
          if(m.method!=='tools/call')return;
          let payload;
          if(m.params.name==='refine_design') {
            const op=m.params.arguments.operations[0];
            window.__qaScene={...window.__qaScene,revision:5,
              objects:window.__qaScene.objects.map(o=>o.id===op.item_id?{
                ...o,position_cm:[
                  200+op.changes.place.offset_cm[0],
                  175+op.changes.place.offset_cm[1],0],
                rotation_deg:op.changes.rotation.yaw_quadrant*90
              }:o)};
            payload={ok:true,status:'ready',revision:5};
          } else if (m.params.name==='get_scene')payload=window.__qaScene;
          else payload={ok:false,error:{code:'UNKNOWN_TOOL'}};
          event.source.postMessage({jsonrpc:'2.0',id:m.id,
            result:{structuredContent:payload}},'*');
        });
        document.querySelector('iframe').contentWindow.postMessage({
          jsonrpc:'2.0',method:'ui/notifications/tool-input',
          params:{arguments:{design_id:seed.design_id,design_key:'private-test-owner-key'}}},'*');
      },scene);
      const canvas=frame.locator('#plan');
      const clickPoint=await canvas.evaluate(el=>{
        const rect=el.getBoundingClientRect();
        const scale=Math.min(370/400,160/350);
        const tx=(450-scale*400)/2,ty=(220-scale*350)/2+8;
        return {x:rect.x+(tx+115*scale)*rect.width/450,
                y:rect.y+(ty+95*scale)*rect.height/220};
      });
      const frameBox=await page.locator('#app').boundingBox();
      await page.mouse.move(frameBox.x+clickPoint.x,frameBox.y+clickPoint.y);
      await page.mouse.down();
      await page.mouse.move(frameBox.x+clickPoint.x+15,frameBox.y+clickPoint.y,{steps:3});
      await page.mouse.up();
      assert.equal(await frame.locator('#saveEdit').isDisabled(),false);
      await frame.locator('#rotate').click();
      await frame.locator('#saveEdit').click();
      await page.waitForFunction(()=>window.__hostMessages.some(
        x=>x.method==='tools/call'&&x.params.name==='get_scene'));
      const edits=await page.evaluate(()=>window.__hostMessages.filter(
        x=>x.method==='tools/call'));
      assert.deepEqual(edits.map(x=>x.params.name),['refine_design','get_scene']);
      assert.equal(edits[0].params.arguments.design_key,'private-test-owner-key');
      assert.equal(edits[0].params.arguments.expected_revision,4);
      assert.equal(edits[0].params.arguments.operations[0].changes.place.zone,'zone_01');
      assert.equal(edits[0].params.arguments.operations[0].changes.place.at,'editor');
      assert.equal(edits[0].params.arguments.operations[0].changes.rotation.yaw_quadrant,1);
      await frame.locator('#hint').getByText('修改已验证并保存',{exact:false}).waitFor();
      assert.equal(await frame.locator('#saveEdit').isDisabled(),true);
      const visibleBody=await frame.locator('body').textContent();
      assert(!visibleBody.includes('private-test-owner-key'));
      const widthInfo=await page.evaluate(()=>{
        const f=document.querySelector('#app');
        return {outer:document.documentElement.scrollWidth, viewport:window.innerWidth, iframe:f.getBoundingClientRect().width};
      });
      assert(widthInfo.outer<=widthInfo.viewport+1,JSON.stringify(widthInfo));
      const cardWidth=await frame.locator('main.card').evaluate(el=>({
        scrollWidth:el.scrollWidth,clientWidth:el.clientWidth
      }));
      assert(cardWidth.scrollWidth<=cardWidth.clientWidth+1,JSON.stringify(cardWidth));
      await page.screenshot({path:path.join(os.tmpdir(),`interior-card-icons-${width}.png`),fullPage:true});
      results.push({surface:'mcp_card_iframe',width,buttons:buttonInfo,furniture_count:scene.objects.length,opened_links:opens.length,overflow:widthInfo.outer-widthInfo.viewport,errors});
      assert.equal(errors.length,0,errors.join('; '));
      await page.close();
    }
    for(const width of [390,1440]){
      const page=await browser.newPage({viewport:{width,height:900}});
      await page.goto(origin+'/view/test-icon-ui');
      // Viewer requires a signed real scene API to render; here verify the
      // actual document, CSS, icon controls and responsive layout.
      const info=await page.locator('#interiorView,#planView,.iconLink').evaluateAll(nodes=>nodes.map(n=>({
        id:n.id||'iconLink',label:n.getAttribute('aria-label'),
        title:n.title,icon:n.querySelector('svg use')?.getAttribute('href'),
        rect:{width:n.getBoundingClientRect().width,height:n.getBoundingClientRect().height}
      })));
      assert.deepEqual(info.map(i=>i.icon),['#ic-info','#ic-cube','#ic-plan']);
      assert(info.every(i=>i.label && i.title && i.rect.width>=40 && i.rect.height>=40),JSON.stringify(info));
      const overflow=await page.evaluate(()=>document.documentElement.scrollWidth-window.innerWidth);
      assert(overflow<=1,`Viewer horizontal overflow at ${width}: ${overflow}`);
      results.push({surface:'viewer_html',width,controls:info,overflow});
      await page.close();
    }
    console.log(JSON.stringify({ok:true,results},null,2));
  }catch(e){console.error('UI_QA_FAIL',e.stack||e);process.exitCode=1;}
  finally {await browser.close(); await new Promise(resolve=>server.close(resolve));}
})();
