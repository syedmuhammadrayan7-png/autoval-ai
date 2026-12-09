import {chromium} from 'playwright';
import assert from 'node:assert/strict';
const base=process.env.QA_ORIGIN||'http://localhost:3000';
for(const fallback of [false,true]){
 const browser=await chromium.launch({channel:'chrome',args:fallback?['--disable-webgl']:[]});
 try{
 const page=await browser.newPage({viewport:{width:820,height:860},reducedMotion:'reduce'});
 await page.goto(base);
 if(fallback)await page.getByText(/3D unavailable|cannot display the interactive/).first().waitFor({timeout:20000});
 else {
   await page.locator('canvas').waitFor();
   await page.waitForTimeout(3500);
 }
 await page.getByRole('button',{name:'Horizon',exact:true}).click();
 await page.getByRole('link',{name:'Launch AI Workspace'}).waitFor();
 assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);
 await page.getByRole('link',{name:'Launch AI Workspace'}).click();
 await page.waitForURL('**/login?next=*');
 console.log(fallback?'No-WebGL fallback and workspace CTA passed':'Reduced-motion navigation and tablet width passed');
 }finally{await browser.close()}
}
