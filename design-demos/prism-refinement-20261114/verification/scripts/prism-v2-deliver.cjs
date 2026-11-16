const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const{chromium}=require('../frontend/node_modules/@playwright/test');
const root=path.resolve(__dirname,'..'),dir=path.join(root,'design-demos/prism-refinement-20261114');
const sha=x=>crypto.createHash('sha256').update(x).digest('hex');
(async()=>{
 const source=fs.readFileSync(path.join(dir,'index.html'));const qa=JSON.parse(fs.readFileSync(path.join(dir,'verification/render-round-1.json'),'utf8'));
 if(!qa.pass||qa.sourceSha256End!==sha(source))throw Error('QA source identity mismatch');
 const contrast=JSON.parse(fs.readFileSync(path.join(dir,'verification/contrast-round-2.json'),'utf8'));if(contrast.records.some(r=>r.failures.length))throw Error('Text sample contrast failures');
 const browser=await chromium.launch({headless:true});
 try{const page=await browser.newPage({viewport:{width:1600,height:1100}});for(const color of ['blue','jade','graphite']){await page.goto('http://127.0.0.1:8897/comparison.html?palette='+color);await page.evaluate(()=>Promise.all([...document.images].map(i=>i.decode())));await page.locator('[data-color="'+color+'"]').screenshot({path:path.join(dir,'previews/board-'+color+'.png')})}await page.goto('http://127.0.0.1:8897/comparison.html');await page.evaluate(()=>Promise.all([...document.images].map(i=>i.decode())));await page.screenshot({path:path.join(dir,'previews/comparison.png'),fullPage:true})}finally{await browser.close()}
 const manifest=JSON.parse(fs.readFileSync(path.resolve(root,'../KEICurator-audits/M3.5/candidate-01/manifest.json'),'utf8'));
 const product=manifest.files.filter(f=>/^(frontend|backend)\//.test(f.path));for(const f of product)if(sha(fs.readFileSync(path.join(root,f.path)))!==f.sha256)throw Error('Production drift: '+f.path);
 const summary={status:'passed',role:'GPT prototype self-check; not GLM/DS acceptance',source_sha256:sha(source),render_combinations:36,interaction_checks:15,console_errors:qa.errors,external_requests:qa.externalRequests,contrast:{checked:contrast.records.reduce((n,r)=>n+r.checked,0),failed:0,unknown:contrast.records.reduce((n,r)=>n+r.unknown,0),method:'Opaque text samples, normalised computed color(srgb); unknown gradients/translucent contexts not claimed verified.'},production:{checked:product.length,changed:0,baseline:'M3.5 candidate-01'},limits:['Fixed synthetic examples only; no API/DB/upload/release/download.','Desktop scroll scenes and mobile natural flow both tested.','No complete WCAG or real Liquid Glass claim.','Same C direction refined; final palette not selected.']};
 fs.writeFileSync(path.join(dir,'verification/summary.json'),JSON.stringify(summary,null,2)+'\n');
 const scripts=path.join(dir,'verification/scripts');fs.mkdirSync(scripts,{recursive:true});for(const name of ['prism-v2-qa.cjs','prism-v2-contrast.cjs','prism-v2-deliver.cjs'])fs.copyFileSync(path.join(root,'.tmp',name),path.join(scripts,name));
 fs.copyFileSync(path.join(root,'.tmp/prism-v2-qa.log'),path.join(dir,'verification/qa.log'));
 console.log(JSON.stringify(summary));
})().catch(e=>{console.error(e);process.exit(1)});
