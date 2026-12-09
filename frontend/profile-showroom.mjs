import { chromium } from 'playwright';
const b=await chromium.launch({channel:'chrome'});
try{
const p=await b.newPage({viewport:{width:1366,height:768}});
await p.addInitScript(()=>{window.draws=0;for(const k of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced']){
 const fn=WebGL2RenderingContext.prototype[k];WebGL2RenderingContext.prototype[k]=function(...args){window.draws++;return fn.apply(this,args)}
}});
await p.goto('http://localhost:3000');
await p.waitForFunction(()=>document.querySelector('canvas')?.closest('[style*=opacity]')?.style.opacity==='1');
await p.waitForTimeout(1800);
console.log(await p.evaluate(async()=>{
const gl=document.querySelector('canvas').getContext('webgl2'),ext=gl.getExtension('WEBGL_debug_renderer_info');
const deltas=[],draws=[];let prev=performance.now(),before=window.draws;
for(let i=0;i<90;i++){scrollTo(0,(document.documentElement.scrollHeight-innerHeight)*i/89);const t=await new Promise(requestAnimationFrame);if(i>4){deltas.push(t-prev);draws.push(window.draws-before)}prev=t;before=window.draws}
deltas.sort((a,b)=>a-b);return {renderer:ext?gl.getParameter(ext.UNMASKED_RENDERER_WEBGL):'unknown',meanFPS:1000*deltas.length/deltas.reduce((a,b)=>a+b),medianMs:deltas[42],p95Ms:deltas[80],drawsPerTick:draws.reduce((a,b)=>a+b)/draws.length}
}));
}finally{await b.close()}
