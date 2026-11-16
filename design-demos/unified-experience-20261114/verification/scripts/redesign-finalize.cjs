const fs=require('node:fs');const path=require('node:path');const crypto=require('node:crypto');const {chromium}=require('../frontend/node_modules/@playwright/test');
const root=path.resolve(__dirname,'..');const dir=path.join(root,'design-demos/unified-experience-20261114');const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
(async()=>{
 const round=process.argv[2]||'3';
 const render=JSON.parse(fs.readFileSync(path.join(dir,`verification/round-${round}.json`),'utf8'));
 if(render.status!=='passed'||render.records.length!==36)throw new Error('Final render matrix is not passed');
 const interactions={};
 for(const key of ['a','b','c']){
  const source=fs.readFileSync(path.join(dir,`dir-${key}.html`),'utf8');
  const match=source.match(/<script data-vendor="Apache-ECharts-6.1.0">\n([\s\S]*?)\n<\/script>/);
  if(!match||sha(Buffer.from(match[1]))!=='b66b25aeb4df84e33199dc21694014d336d222cbd9deb0e5a7c14bd6aa0d0fd0')throw new Error('Pinned vendor drift '+key);
  const record=JSON.parse(fs.readFileSync(path.join(dir,`verification/${key}-interactions.json`),'utf8'));
  if(record.status!=='passed')throw new Error('Interactions did not pass '+key);
  const recordedHash=record.sourceSha256||record.source_sha256;
  if(recordedHash&&recordedHash!==sha(Buffer.from(source)))throw new Error('Interaction source drift '+key);
  interactions[key]={status:record.status,groups:record.passed||record.summary?.passed||record.checks?.filter(x=>x.status==='passed').length||record.steps?.filter(x=>x.status==='passed').length,report:`${key}-interactions.json`,source_sha256:sha(Buffer.from(source))};
  const identities=JSON.parse(fs.readFileSync(path.join(root,'.tmp/redesign-before-final-interactions.json'),'utf8'));
  if(identities[key]!==sha(Buffer.from(source)))throw new Error('Final interaction execution identity drift '+key);
  for(const view of ['home','portal','assets','quality'])fs.copyFileSync(path.join(dir,`previews/${key}-${view}-round-${round}.png`),path.join(dir,`previews/${key}-${view}.png`));
 }
 const contrast=JSON.parse(fs.readFileSync(path.join(dir,'verification/contrast-final.json'),'utf8'));
 if(contrast.records.some(x=>x.failures.length))throw new Error('Opaque text contrast sample failures remain');
 const browser=await chromium.launch({headless:true});
 const imageErrors=[];
 try{
  const page=await browser.newPage({viewport:{width:1600,height:1100},reducedMotion:'reduce'});
  for(const key of ['a','b','c']){
   await page.goto(`http://127.0.0.1:8896/index.html?direction=${key}`);
   await page.evaluate(()=>Promise.all([...document.images].map(i=>i.decode().catch(()=>null))));
   const broken=await page.evaluate(()=>[...document.images].filter(i=>getComputedStyle(i).display!=='none'&&(!i.complete||!i.naturalWidth)).map(i=>i.src));
   imageErrors.push(...broken);
   await page.locator(`[data-board="${key}"]`).screenshot({path:path.join(dir,`previews/board-${key}.png`)});
  }
  await page.setViewportSize({width:1440,height:1000});
  await page.goto('http://127.0.0.1:8896/index.html');
  await page.evaluate(()=>Promise.all([...document.images].map(i=>i.decode().catch(()=>null))));
  await page.screenshot({path:path.join(dir,'previews/comparison.png'),fullPage:true});
 }finally{await browser.close()}
 if(imageErrors.length)throw new Error('Broken comparison images');
 const base=path.resolve(root,'../KEICurator-audits/M3.5/candidate-01');
 const manifest=JSON.parse(fs.readFileSync(path.join(base,'manifest.json'),'utf8'));
 const product=manifest.files.filter(x=>/^(frontend|backend)\//.test(x.path));
 for(const file of product)if(sha(fs.readFileSync(path.join(root,file.path)))!==file.sha256)throw new Error('Production file changed '+file.path);
 const report={status:'passed',role:'GPT/Codex and same-model designers; prototype self-check, not GLM/DSH acceptance',client_date:'2026-11-14',browser:render.browser,render_matrix:{count:36,sizes:['1440x1000','768x1024','390x844'],views:['home','portal','assets','quality'],directions:['a','b','c'],report:`round-${round}.json`},interactions,charts:render.charts.map(c=>({direction:c.direction,version:c.version,instances:c.instances.length,fixed_series_verified:true})),opaque_text_contrast:{samples:contrast.records.reduce((n,x)=>n+x.checked,0),failures:0,unknown_gradient_or_translucent_samples:contrast.records.reduce((n,x)=>n+x.unknown,0),method:contrast.method,report:'contrast-final.json'},console_page_errors:render.errors,external_requests:render.external_requests,production:{verified_files:product.length,changed:[],candidate_untouched:true},limits:['All product figures are explicit synthetic examples.','Opaque text samples do not establish complete WCAG conformance.','No real API/DB/release/download or DSH independent test.','Three visual proposals await user choice; no production redesign applied.','Screenshots show CSS glass approximation, not native Apple Liquid Glass.']};
 fs.writeFileSync(path.join(dir,'verification/summary.json'),JSON.stringify(report,null,2)+'\n');
 fs.mkdirSync(path.join(dir,'verification/scripts'),{recursive:true});
 for(const name of ['redesign-capture.cjs','redesign-contrast.cjs','redesign-finalize.cjs','redesign-a-interactions.cjs','redesign-b-interactions.cjs','redesign-c-interactions.cjs'])fs.copyFileSync(path.join(root,'.tmp',name),path.join(dir,'verification/scripts',name));
 process.stdout.write(JSON.stringify(report,null,2)+'\n');
})().catch(e=>{process.stderr.write(String(e)+'\n');process.exitCode=1});
