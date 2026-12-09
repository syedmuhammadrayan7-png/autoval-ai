import {chromium} from 'playwright';
import fs from 'node:fs';
import assert from 'node:assert/strict';
import {randomUUID} from 'node:crypto';
const email='qa'+Date.now()+'@example.com';
const password=randomUUID()+'Aa1';
fs.mkdirSync('../docs/screenshots',{recursive:true});
const browser=await chromium.launch({channel:'chrome',headless:true});
const page=await browser.newPage({viewport:{width:1440,height:1000}});
const errors=[];page.on('pageerror',e=>errors.push(e.message));
await page.goto('http://localhost:3000');
await page.waitForTimeout(7000);
for(let i=0;i<6;i++){
 await page.evaluate(i=>window.scrollTo(0,(document.documentElement.scrollHeight-innerHeight)*i/5),i);
 await page.waitForTimeout(700);
 await page.screenshot({path:'../docs/screenshots/chapter-'+(i+1)+'.png'});
}
await page.getByRole('button',{name:'Ignition',exact:true}).click();
await page.waitForFunction(()=>scrollY<2);
for(const route of ['about-model','login']){
 await page.goto('http://localhost:3000/'+route);
 await page.screenshot({path:'../docs/screenshots/'+route+'.png'});
}
await page.goto('http://localhost:3000/register');
await page.getByLabel('Full name').fill('QA Driver');
await page.getByLabel('Email address').fill(email);
await page.getByLabel('Password',{exact:true}).fill(password);
await page.getByRole('button',{name:'Create account',exact:true}).click();
await page.waitForURL('**/dashboard');
await page.getByRole('button',{name:'Calculate valuation'}).click();
await page.getByRole('button',{name:'Save vehicle',exact:true}).waitFor();
await page.screenshot({path:'../docs/screenshots/prediction.png',fullPage:true});
await page.getByRole('button',{name:'Save vehicle',exact:true}).click();
await page.getByRole('button',{name:'Saved to garage'}).waitFor();
for(const route of ['garage','history','metrics']){
 await page.goto('http://localhost:3000/'+route);
 await page.waitForTimeout(1500);
 await page.screenshot({path:'../docs/screenshots/'+route+'.png',fullPage:true});
}
await page.goto('http://localhost:3000/garage');
await page.getByRole('button',{name:/^Edit /}).first().click();
await page.getByLabel('Vehicle name').fill('QA road test');
await page.getByRole('button',{name:'Save changes'}).click();
await page.getByRole('button',{name:'Delete QA road test'}).click();
await page.getByRole('button',{name:'Confirm delete'}).click();
await page.getByText('Your garage is empty.',{exact:false}).waitFor();
await page.route('**/api/metrics',route=>route.fulfill({status:503,json:{detail:'Evaluation temporarily unavailable'}}));
await page.goto('http://localhost:3000/metrics');
await page.getByText('Evaluation temporarily unavailable',{exact:false}).waitFor();
await page.unroute('**/api/metrics');
await page.getByRole('button',{name:'Try again'}).click();
await page.getByText('Residual errors',{exact:true}).waitFor();
await page.getByRole('button',{name:'Sign out'}).click();
await page.waitForURL('**/login');
await page.getByLabel('Email address').fill(email);
await page.getByLabel('Password',{exact:true}).fill(password);
await page.getByRole('button',{name:'Sign in',exact:true}).click();
await page.waitForURL('**/dashboard');
await page.setViewportSize({width:390,height:844});
await page.goto('http://localhost:3000');
await page.waitForFunction(()=>{
 const canvas=document.querySelector('canvas');
 const layer=canvas?.closest('[style*=opacity]');
 return layer && getComputedStyle(layer).opacity==='1';
});
await page.waitForTimeout(1300);
await page.screenshot({path:'../docs/screenshots/mobile-showroom.png'});
console.log(JSON.stringify({errors,overflow:await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),result:'Registration, prediction, save, history and metrics completed'}));
assert.equal(errors.length,0);
await browser.close();
