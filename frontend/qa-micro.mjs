import {chromium} from 'playwright';
import assert from 'node:assert/strict';
import fs from 'node:fs';
const folder='../docs/screenshots/micro';fs.mkdirSync(folder,{recursive:true});
const browser=await chromium.launch({channel:'chrome'});
try{
const p=await browser.newPage({viewport:{width:1440,height:900}}),errors=[];
p.on('pageerror',e=>errors.push(e.message));
const cdp=await p.context().newCDPSession(p);
await cdp.send('Network.enable');
await p.addInitScript(()=>{
  window.sawLegacyPoster=false;
  const check=()=>{const host=document.querySelector('.sceneSurface [aria-label]');if(host&&getComputedStyle(host).backgroundImage.includes('showroom-poster'))window.sawLegacyPoster=true};
  new MutationObserver(check).observe(document,{attributes:true,childList:true,subtree:true});
});
const ready=async()=>{await p.waitForFunction(()=>document.querySelector('canvas')?.closest('[style*=opacity]')?.style.opacity==='1');assert.equal(await p.evaluate(()=>window.sawLegacyPoster),false);assert.equal(await p.locator('.signatureLoading').count(),0)};
const snap=name=>p.screenshot({path:folder+'/'+name+'.png'});
await cdp.send('Network.setCacheDisabled',{cacheDisabled:true});
await p.goto('http://localhost:3000');
await ready();await snap('01-first-reveal');
await p.waitForTimeout(1550);
await snap('02-signature');
const initial=await p.locator('.signatureType').boundingBox();
for(const [position,name] of [[.048,'03-beginning'],[.115,'04-midway'],[.2,'05-side-label'],[0,'06-restored']]){
 await p.evaluate(v=>scrollTo(0,Math.round((document.documentElement.scrollHeight-innerHeight)*v)),position);
 await p.waitForTimeout(250);await snap(name);
}
const box=await p.locator('.signatureType').boundingBox();
assert.ok(Math.abs(box.x-initial.x)<.5 && Math.abs(box.width-initial.width)<.5);
await cdp.send('Page.reload',{ignoreCache:true});await p.waitForLoadState('domcontentloaded');await ready();
await cdp.send('Network.setCacheDisabled',{cacheDisabled:false});
await p.reload();await ready();await p.reload();await ready();
await p.setViewportSize({width:390,height:844});
await p.route('**/models/458.glb',async route=>{await new Promise(r=>setTimeout(r,1500));await route.continue()});
await p.reload();await p.locator('.signatureLoading').waitFor();await snap('07-mobile-loading');await ready();
await p.unroute('**/models/458.glb');
await p.evaluate(()=>scrollTo(0,.2*(document.documentElement.scrollHeight-innerHeight)));
await p.waitForTimeout(350);await snap('08-mobile-side-label');
const before=await p.evaluate(()=>scrollY);
await p.getByRole('link',{name:'How it works'}).click();await p.waitForURL('**/about-model');
await p.goBack();await ready();await p.waitForTimeout(350);
const after=await p.evaluate(()=>scrollY);
assert.ok(Math.abs(after-before)<5,'Browser history did not restore chapter');
assert.equal(await p.locator('button[aria-current=step]').innerText(),'Awakening');
assert.deepEqual(errors,[]);
console.log('Cold, hard refresh, warm cache, delayed GLB, mobile, history restoration, reverse bounds and readiness passed.');
}finally{await browser.close()}
