const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const root=path.resolve(__dirname,'..');process.env.TEMP=process.env.TMP=path.join(root,'.tmp/task-temp');process.env.PLAYWRIGHT_BROWSERS_PATH=path.join(root,'.cache/playwright-browsers');
const {chromium}=require('../frontend/node_modules/@playwright/test'); const out=path.join(root,'design-demos/apple-glass-refinement-20261114');
const report={role:'GPT 原型开发自检，非 GLM / Deepseek 独立验收',startedAt:new Date().toISOString(),url:'http://127.0.0.1:8898/',priorReport:'verification/render-round-1.json',scope:'CSS 限定响应式修复后复验三色 768 Home、三色 1440 Home、蓝色 390 Home，共七个受影响组合；刷新最终 desktop/mobile 截图。其它 29 组合与交互保留首轮证据；不将未重跑项计作本轮实测。',checks:[],errors:[],externalRequests:[],screenshots:[]};
function hash(s){return crypto.createHash('sha256').update(s).digest('hex')}
function save(){fs.writeFileSync(path.join(out,'verification/render-round-3.json'),JSON.stringify(report,null,2))}
function check(name,pass,evidence){report.checks.push({name,pass,evidence});console.log(JSON.stringify({name,pass,evidence}));save()}
async function shot(page,name,fullPage=false){await page.screenshot({path:path.join(out,'previews',name+'.png'),fullPage});report.screenshots.push('previews/'+name+'.png')}
async function ready(page){await page.evaluate(()=>document.fonts.ready);await page.waitForTimeout(300)}
async function geometry(page,name){const evidence=await page.evaluate(()=>{const box=el=>{const r=el.getBoundingClientRect();return {left:r.left,right:r.right,width:r.width}};return {width:innerWidth,scrollWidth:document.documentElement.scrollWidth,palette:document.documentElement.dataset.palette,card:box(document.querySelector('.ph-slice-detection')),chart:box(document.querySelector('.ph-preview-chart')),chartSvg:box(document.querySelector('.ph-preview-chart>svg'))}});check(name,evidence.scrollWidth<=evidence.width&&(evidence.width<=560||evidence.card.right<=evidence.width)&&evidence.chartSvg.right<=evidence.chart.right+1,evidence)}
(async()=>{
 const source=fs.readFileSync(path.join(out,'index.html'),'utf8'); report.sourceSha256Start=hash(source);
 const old=fs.readFileSync(path.join(root,'.tmp/apple-v3-before-responsive.html'),'utf8'); const strip=s=>s.replace(/<style\b[^>]*>[\s\S]*?<\/style>/g,'<style>[CSS omitted]</style>');
 report.priorSourceSha256=hash(old);check('source changes limited to CSS',strip(old)===strip(source),{before:report.priorSourceSha256,after:report.sourceSha256Start});
 const browser=await chromium.launch({headless:true}),page=await browser.newPage({viewport:{width:768,height:1024}});
 page.on('pageerror',e=>report.errors.push(e.message));page.on('request',r=>{if(!r.url().startsWith(report.url)&&!r.url().startsWith('data:')&&!r.url().startsWith('blob:'))report.externalRequests.push(r.url())});
 for(const palette of ['blue','jade','graphite']){
  await page.goto(report.url+'?palette='+palette+'#home');await ready(page);
  const evidence=await page.evaluate(()=>{const box=el=>{const r=el.getBoundingClientRect();return {left:r.left,right:r.right,width:r.width}};return {width:innerWidth,scrollWidth:document.documentElement.scrollWidth,palette:document.documentElement.dataset.palette,card:box(document.querySelector('.ph-slice-detection')),chart:box(document.querySelector('.ph-preview-chart')),chartSvg:box(document.querySelector('.ph-preview-chart>svg'))}});
  check(palette+' tablet Home geometry',evidence.scrollWidth<=evidence.width&&evidence.card.right<=evidence.width&&evidence.chartSvg.right<=evidence.chart.right+1,{...evidence});await shot(page,'qa-final-'+palette+'-tablet-home',true);
 }
 for(const palette of ['blue','jade','graphite']){await page.setViewportSize({width:1440,height:1000});for(const route of ['home','portal']){await page.goto(report.url+'?palette='+palette+'#'+route);await ready(page);if(route==='home')await geometry(page,palette+' desktop Home geometry');await shot(page,'qa-final-'+palette+'-desktop-'+route);if(palette==='blue'&&route==='portal')await shot(page,'qa-final-blue-desktop-portal-full',true)}}
 await page.setViewportSize({width:390,height:844});for(const route of ['home','portal']){await page.goto(report.url+'?palette=blue#'+route);await ready(page);if(route==='home')await geometry(page,'blue mobile Home geometry');await shot(page,'qa-final-blue-mobile-'+route)}
 const threshold=[];for(const width of [760,761]){await page.setViewportSize({width,height:1024});await page.goto(report.url+'#portal');await ready(page);threshold.push(await page.evaluate(()=>({width:innerWidth,visible:!!document.querySelector('.sidebar').getClientRects().length})))}check('sidebar drawer threshold <=760',!threshold[0].visible&&threshold[1].visible,threshold);
 check('no JS errors',report.errors.length===0,report.errors);check('no external requests',report.externalRequests.length===0,report.externalRequests);
 report.sourceSha256End=hash(fs.readFileSync(path.join(out,'index.html')));check('source stable during recheck',report.sourceSha256Start===report.sourceSha256End,{start:report.sourceSha256Start,end:report.sourceSha256End});report.finishedAt=new Date().toISOString();report.pass=report.checks.every(c=>c.pass);save();await browser.close();
})().catch(e=>{report.fatal=e.stack;save();console.error(e);process.exitCode=1});

