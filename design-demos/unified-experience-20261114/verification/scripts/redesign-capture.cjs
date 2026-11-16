const fs=require('node:fs');
const path=require('node:path');
const {chromium}=require('../frontend/node_modules/@playwright/test');
const root=path.resolve(__dirname,'..');
const out=path.join(root,'design-demos/unified-experience-20261114');
const round=process.argv[2]||'1';
const keys=process.argv[3]?process.argv[3].split(','):['a','b','c'];
(async()=>{
 fs.mkdirSync(path.join(out,'previews'),{recursive:true});
 fs.mkdirSync(path.join(out,'verification'),{recursive:true});
 const browser=await chromium.launch({headless:true});
 const report={role:'GPT/Codex prototype self-check, not independent business acceptance',round,browser:browser.version(),records:[],errors:[],external_requests:[],charts:[]};
 try{
  const page=await browser.newPage({viewport:{width:1440,height:1000},reducedMotion:'reduce'});
  page.on('pageerror',e=>report.errors.push(e.message));
  page.on('request',request=>{if(!request.url().startsWith('http://127.0.0.1:8896/')&&!request.url().startsWith('data:')&&!request.url().startsWith('blob:'))report.external_requests.push(request.url())});
  await page.goto('http://127.0.0.1:8896/thumbs.html');
  await page.screenshot({path:path.join(out,'previews/thumbs.png'),fullPage:true});
  if(round==='thumbs'){process.stdout.write('Six composed thumbnails captured.\n');return}
  for(const key of keys){
   if(!fs.existsSync(path.join(out,`dir-${key}.html`)))continue;
   for(const [width,height] of [[1440,1000],[768,1024],[390,844]]){
    await page.setViewportSize({width,height});
    for(const view of ['home','portal','assets','quality']){
     await page.goto(`http://127.0.0.1:8896/dir-${key}.html#${view}`);
     await page.evaluate(()=>document.fonts.ready);
     await page.waitForTimeout(300);
     const data=await page.evaluate(()=>({view:document.body.dataset.view,width:innerWidth,scrollWidth:document.documentElement.scrollWidth,title:document.title,visibleText:document.body.innerText.slice(0,180),dialogs:document.querySelectorAll('dialog').length,images:[...document.images].filter(i=>!i.complete||!i.naturalWidth).map(i=>i.src)}));
     report.records.push({direction:key,view,viewport:{width,height},...data,passed:data.scrollWidth<=width&&data.view===view&&!data.images.length});
     if(width===1440||view==='home'||view==='portal'){
      const suffix=width===1440?'':`-${width}`;
      await page.screenshot({path:path.join(out,`previews/${key}-${view}${suffix}-round-${round}.png`),fullPage:false});
      if(width===1440)await page.screenshot({path:path.join(out,`previews/${key}-${view}-full-round-${round}.png`),fullPage:true});
     }
     if(width===1440&&view==='portal'){
      const chart=await page.evaluate(()=>({version:window.echarts?.version,instances:[...document.querySelectorAll('[_echarts_instance_]')].map(e=>{const instance=window.echarts?.getInstanceByDom(e);return{width:e.clientWidth,height:e.clientHeight,series:instance?.getOption()?.series?.map(s=>({name:s.name,type:s.type,data:s.data}))}})}));
      report.charts.push({direction:key,...chart});
     }
    }
   }
  }
 }finally{await browser.close()}
 report.status=report.records.length===12*keys.length&&report.records.every(r=>r.passed)&&!report.errors.length&&!report.external_requests.length&&report.charts.length===keys.length&&report.charts.every(c=>c.version==='6.1.0'&&c.instances.length)?'passed':'needs-fix';
 fs.writeFileSync(path.join(out,`verification/round-${round}.json`),JSON.stringify(report,null,2)+'\n');
 process.stdout.write(JSON.stringify({status:report.status,records:report.records.length,failed:report.records.filter(r=>!r.passed),errors:report.errors,external_requests:report.external_requests,charts:report.charts},null,2)+'\n');
})().catch(error=>{process.stderr.write(String(error)+'\n');process.exitCode=1});
