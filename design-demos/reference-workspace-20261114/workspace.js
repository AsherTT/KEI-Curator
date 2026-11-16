/* Authored prototype behavior; no remote requests or business mutations. */
(()=>{
  const root=document.querySelector('#rw-root'),items=assets.map((a,i)=>({...a,index:i,filter:i<2?'review':i===3||i===4?'published':'blocked'}));
  let type='all',selected=null,detailTab='overview';
  const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const state=a=>'<span class="rw-state '+a.tone+'">'+(a.id==='coco'?'加工硬失败':a.status)+'</span>';
  const file=a=>'<span class="rw-file-icon">'+a.ext+'</span><span class="rw-file-text"><strong>'+a.name+'</strong><small>'+a.meta+'</small></span>';
  const detailValues=a=>a.id==='coco'?['最新尝试失败，不能人工放行；旧 v1 发布仍保留。','v1 · 旧发布保留']:a.id==='jpg'?['原件完整性检查未通过，已隔离，无可获取版本。','无可用版本']:a.filter==='published'?['固定版本已发布，核对记录随该版本保存。',a.version]:['本次产物等待人工核对；请对照原件记录实际范围和依据。','暂无已发布版本'];
  function openQuality(id){location.hash='quality';requestAnimationFrame(()=>{const select=root.querySelector('#rw-q-file');if(select){select.value=id;select.dispatchEvent(new Event('change',{bubbles:true}))}else window.RWQuality?.select?.(id)})}
  function drawRows(){
    const q=root.querySelector('#rw-search').value.trim().toLowerCase(),status=root.querySelector('#rw-status').value;
    let list=items.filter(a=>(type==='all'||a.group===type)&&(status==='all'||a.filter===status)&&a.name.toLowerCase().includes(q));
    if(root.querySelector('#rw-sort').value==='name')list.sort((a,b)=>a.name.localeCompare(b.name,'zh-CN'));else list.sort((a,b)=>b.index-a.index);
    root.querySelector('#rw-rows').innerHTML=list.map(a=>'<tr class="'+(selected===a.id?'rw-selected':'')+'"><td><button class="rw-file-button" data-rw-detail="'+a.id+'" aria-expanded="'+(selected===a.id)+'">'+file(a)+'</button></td><td>'+a.type+'</td><td>'+state(a)+'</td><td>'+detailValues(a)[1].replace('暂无已发布版本','未发布')+'</td><td><time datetime="2026-11-14">11 月 14 日</time><div class="rw-muted">02:0'+a.index+' · 示例</div></td></tr>').join('');
    root.querySelector('#rw-empty').hidden=list.length>0;root.querySelector('.rw-table-scroll').hidden=!list.length;
    root.querySelector('#rw-result-count').textContent=list.length+' 份资料';root.querySelector('#rw-shown').textContent='显示 '+list.length+' / 6 份代表样例';
    if(selected&&!list.some(a=>a.id===selected)){selected=null;drawInspector()}
  }
  function drawInspector(){
    const panel=root.querySelector('#rw-inspector'),a=items.find(a=>a.id===selected);panel.hidden=!a;panel.parentElement.classList.toggle('rw-has-inspector',!!a);if(!a)return;
    const fields=detailTab==='overview'?[['资料类型',a.type],['输入内容',a.meta],['当前状态',a.id==='coco'?'最新加工硬失败':a.status],['文件摘要（缩写示例）',a.hash]]:detailTab==='versions'?[['最新加工',a.filter==='review'?'尝试 02 · 待核对':a.id==='coco'?'尝试 02 · 硬失败':a.id==='jpg'?'尚未加工':'已完成'],['可获取版本',detailValues(a)[1]],['版本关系',a.id==='coco'?'失败尝试未覆盖旧 v1 发布':a.id==='jpg'?'原件已隔离':'原件 → 加工尝试 → 固定版本']]:[['资料来源','原创演示资料'],['许可','CC0-1.0'],['许可状态','演示来源已获准'],['登记时间','2026 年 11 月 14 日']];
    panel.innerHTML='<div class="rw-inspector-head"><span class="rw-muted">资料详情</span><button class="rw-close" data-rw-close aria-label="关闭资料详情"><span data-icon="close"></span></button></div><span class="rw-file-icon">'+a.ext+'</span><h3>'+a.name+'</h3>'+state(a)+'<div class="rw-detail-tabs" role="group" aria-label="资料详情内容">'+[['overview','概览'],['versions','版本'],['source','来源']].map(([id,label])=>'<button data-rw-detail-tab="'+id+'" aria-pressed="'+(detailTab===id)+'">'+label+'</button>').join('')+'</div><div class="rw-detail-content"><dl class="rw-details">'+fields.map(([key,value])=>'<div><dt>'+esc(key)+'</dt><dd>'+esc(value)+'</dd></div>').join('')+'</dl><p class="rw-detail-note">'+detailValues(a)[0]+'</p>'+(['pdf','xlsx','coco'].includes(a.id)?'<button class="rw-button rw-primary" data-rw-quality="'+a.id+'">查看加工结果</button>':'')+'</div>';
    hydrateIcons(panel);
  }
  function closeInspector(){const id=selected;selected=null;drawInspector();drawRows();root.querySelector('[data-rw-detail="'+id+'"]')?.focus()}
  root.querySelector('#rw-queue').innerHTML=items.slice(0,3).map(a=>'<article class="rw-queue-row"><span class="rw-file-icon">'+a.ext+'</span><div><h4>'+a.name+'</h4>'+state(a)+'<p>'+({pdf:'第 2 页表 1 · 表头与对应关系待确认',xlsx:'工作表 1 / D4 · 金额单位待确认',coco:'缺失 scene-003.jpg · 需修复输入'}[a.id])+'</p></div><button class="rw-link" data-rw-quality="'+a.id+'">打开核对 →</button></article>').join('');
  root.querySelector('#rw-recent').innerHTML=items.slice(3).reverse().map(a=>'<div class="rw-recent-row"><button class="rw-file-button" data-rw-recent="'+a.id+'">'+file(a)+'</button>'+state(a)+'<time datetime="2026-11-14">11 月 14 日</time></div>').join('');
  root.querySelector('#rw-trend').innerHTML=[6,9,8,14,11,16,12].map(v=>'<i style="height:'+v*4+'px"></i>').join('');
  root.addEventListener('click',e=>{
    const b=e.target.closest('button');if(!b)return;
    if(b.dataset.rwType){type=b.dataset.rwType;root.querySelectorAll('[data-rw-type]').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));drawRows()}
    if(b.dataset.rwDetail){selected=b.dataset.rwDetail;detailTab='overview';drawRows();drawInspector();if(innerWidth<=1100)root.querySelector('[data-rw-close]').focus()}
    if(b.hasAttribute('data-rw-close'))closeInspector();
    if(b.dataset.rwDetailTab){detailTab=b.dataset.rwDetailTab;drawInspector();root.querySelector('[data-rw-detail-tab="'+detailTab+'"]').focus()}
    if(b.dataset.rwQuality)openQuality(b.dataset.rwQuality);
    if(b.dataset.rwRecent){type='all';root.querySelector('#rw-search').value='';root.querySelector('#rw-status').value='all';root.querySelectorAll('[data-rw-type]').forEach(x=>x.setAttribute('aria-pressed',String(x.dataset.rwType==='all')));selected=b.dataset.rwRecent;detailTab='overview';location.hash='assets';drawRows();drawInspector()}
    if(b.id==='rw-clear'){type='all';root.querySelector('#rw-search').value='';root.querySelector('#rw-status').value='all';root.querySelectorAll('[data-rw-type]').forEach(x=>x.setAttribute('aria-pressed',String(x.dataset.rwType==='all')));drawRows()}
  });
  root.querySelector('#rw-search').addEventListener('input',drawRows);root.querySelector('#rw-status').addEventListener('change',drawRows);root.querySelector('#rw-sort').addEventListener('change',drawRows);
  document.addEventListener('keydown',e=>{if(e.key==='Escape'&&selected&&document.body.dataset.view==='assets'&&!document.querySelector('dialog[open]')){e.preventDefault();closeInspector()}});
  function sync(){const view=document.body.dataset.view;root.querySelectorAll('[data-rw-page]').forEach(p=>p.hidden=p.dataset.rwPage!==view);if(view==='quality')window.RWQuality?.refresh()}
  const search=document.querySelector('#workspace-search-action'),fresh=search.cloneNode(true);search.replaceWith(fresh);fresh.addEventListener('click',()=>{location.hash='assets';route();sync();root.querySelector('#rw-search').focus({preventScroll:true})});
  document.addEventListener('click',e=>{if(innerWidth<=760&&e.target.closest('button[data-route]'))closeDrawer(false)});
  window.addEventListener('hashchange',sync);window.RWQuality?.init(root.querySelector('[data-rw-page="quality"]'));drawRows();hydrateIcons(root);sync();
})();
