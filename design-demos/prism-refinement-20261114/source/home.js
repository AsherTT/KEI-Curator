(() => {
  'use strict';
  let home, initialized = false, frame = 0, step = -1, observer;
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  const narrow = window.matchMedia('(max-width: 760px)');
  const query = selector => home?.querySelector(selector);
  const all = selector => home ? [...home.querySelectorAll(selector)] : [];
  const icon = name => `<svg class="ph-icon" aria-hidden="true"><use href="#ph-${name}"/></svg>`;
  const material = {
    pdf: { name: '行业观察2026Q3.pdf', foot: '保留第 1–2 页的原始定位', content: '<div class="ph-extract-paper"><span class="ph-page-label">第 1 页 / 共 2 页</span><h3>观察范围与数据口径</h3><p>本资料汇总第三季度经营观察，正文说明与表格指标保留各自的位置。</p><div class="ph-extract-highlight">第三季度的经营变化，应结合原表中的单位、期间与列标题阅读。</div><div class="ph-ink-line"></div><div class="ph-ink-line ph-short"></div></div><aside class="ph-extract-outline"><span>内容结构</span><strong>正文</strong><small>第 1 页 · 章节与阅读顺序</small><strong>表格</strong><small>第 2 页 · 列标题与数据区域</small><div class="ph-outline-link">两页内容，定位仍在。</div></aside>' },
    xlsx: { name: '经营指标.xlsx', foot: '保留 工作表 1 / A1:D4 的单元格范围', content: '<div class="ph-extract-paper"><span class="ph-page-label">工作表 1 / A1:D4 · 固定示例</span><h3>经营口径 / 2026</h3><table class="ph-mini-grid"><thead><tr><th>指标</th><th>第一季</th><th>第二季</th><th>第三季</th></tr></thead><tbody><tr><td>营业收入</td><td>128.6</td><td>146.2</td><td>159.8</td></tr><tr><td>经营成本</td><td>86</td><td>95</td><td>102</td></tr><tr><td>研发投入</td><td>21</td><td>26</td><td>31</td></tr></tbody></table><div class="ph-extract-highlight">识别到单位“万元”、期间“2026年”，仍需人工确认适用范围。</div></div><aside class="ph-extract-outline"><span>内容结构</span><strong>单元格</strong><small>数据与原表位置对应</small><strong>口径</strong><small>单位、期间与范围</small><div class="ph-outline-link">保留位置，也保留解释。</div></aside>' },
    coco: { name: '场景检测集.zip', foot: '图片、标注与完整性检查共同保留', content: '<div class="ph-extract-paper"><span class="ph-page-label">COCO / train · 原创结构示意</span><div class="ph-detection-preview"><svg viewBox="0 0 420 240" aria-label="原创场景和标注范围"><use href="#ph-scene-art"/></svg></div><div class="ph-extract-highlight">新版 v3 引用了缺失的 scene-003.jpg；结构可读不等于质量通过。</div></div><aside class="ph-extract-outline"><span>内容结构</span><strong>对应关系</strong><small>image_id 与文件名</small><strong>标注范围</strong><small>类别与图片中的位置</small><div class="ph-outline-link">缺图硬失败，不可人工覆盖。</div></aside>' },
  };
  function isNatural() {
    const body = document.body;
    return reduced.matches || narrow.matches || body.classList.contains('no-motion') || body.classList.contains('paused') || body.classList.contains('reduced-motion') || body.classList.contains('motion-off') || body.dataset.motion === 'off' || body.dataset.motion === 'reduced';
  }
  function selectStep(value) {
    step = value;
    const natural = isNatural();
    home.classList.toggle('ph-natural', natural);
    home.classList.toggle('ph-reduced', reduced.matches || document.body.classList.contains('no-motion') || document.body.classList.contains('paused') || document.body.dataset.motion === 'off');
    query('#ph-sequence').dataset.homeStep = String(value);
    all('[data-home-scene]').forEach(scene => { const active = Number(scene.dataset.homeScene) === value; scene.hidden = !natural && !active; scene.classList.toggle('is-current', active); });
    all('[data-home-step-button]').forEach(button => button.setAttribute('aria-pressed', String(Number(button.dataset.homeStepButton) === value)));
    query('#ph-stage-progress').style.width = `${(value + 1) / 3 * 100}%`;
    query('#ph-stage-counter').textContent = ['内容结构','质量定位','固定版本'][value] + ' / 3 个章节';
  }
  function update() {
    frame = 0;
    if (!home || !home.getClientRects().length) return;
    if (isNatural()) { selectStep(Math.max(0, step)); return; }
    const sequence = query('#ph-sequence'), stage = query('#ph-sticky-stage');
    const top = sequence.getBoundingClientRect().top - 92;
    const travel = Math.max(1, sequence.offsetHeight - stage.offsetHeight);
    const progress = Math.max(0, Math.min(1, -top / travel));
    query('#ph-sticky-stage').style.setProperty('--story-progress', String(progress));
    const current = Math.min(2, Math.floor(progress * 3));
    if (current !== step || home.classList.contains('ph-natural')) selectStep(current);
  }
  function schedule() { if (!frame) frame = requestAnimationFrame(update); }
  function goToElement(element, behavior) {
    if (!element) return;
    window.scrollTo({ top: Math.max(0, window.scrollY + element.getBoundingClientRect().top - 92), behavior });
  }
  function setMaterial(kind) {
    const selected = material[kind];
    if (!selected) return;
    query('#ph-material-name').textContent = selected.name;
    query('#ph-material-content').innerHTML = selected.content;
    query('#ph-material-foot > span').textContent = selected.foot;
    all('.ph-material-tabs [data-home-kind]').forEach(button => button.setAttribute('aria-selected', String(button.dataset.homeKind === kind)));
  }
  function locate(page) {
    const second = page === '2';
    query('#ph-locator-page').textContent = `第 ${page} 页 / 共 2 页`;
    query('#ph-locator-heading').textContent = second ? '经营指标与列标题' : '观察范围与数据口径';
    query('#ph-locator-description').textContent = second ? '核对表格的列标题、数据区域和表下注释，确认它们属于相同的统计范围。' : '核对本页正文的阅读顺序，以及章节标题和段落的对应关系。';
    query('#ph-locator-selection').textContent = `本次范围：第 ${page} 页${second ? '表格' : '正文'}`;
    query('#ph-locator-evidence').textContent = second ? '第 2 页 · 表格与列标题' : '第 1 页 · 正文与阅读顺序';
    all('[data-home-locate]').forEach(button => button.setAttribute('aria-pressed', String(button.dataset.homeLocate === page)));
  }
  function version(value) {
    all('[data-home-version]').forEach(button => button.setAttribute('aria-pressed', String(button.dataset.homeVersion === value)));
    query('#ph-version-example').innerHTML = value === 'previous'
      ? `<div class="ph-old-release">${icon('lock')}<span><strong>固定发布 v1</strong><small>旧版清单与核对依据保留</small></span></div><h3>旧发布，不被坏结果遮盖。</h3><p>新尝试的硬失败不会覆盖这份固定版本。实际获取时，仍需重新检查当前来源许可。</p><button class="ph-text-button" data-route="assets">查看资产与版本${icon('arrow')}</button>`
      : `<div class="ph-failure-illustration"><span class="ph-missing-image">${icon('image')}<span>scene-003.jpg</span></span><span class="ph-broken-link" aria-hidden="true">— / —</span><span class="ph-annotation-file">COCO<br><small>image_id: 3</small></span></div><h3>缺失必需图片，硬失败。</h3><p>标注引用了包内不存在的图片。必须修正输入并重新加工，人工不能覆盖这个结果。</p><button class="ph-disabled-control" disabled>不可人工通过</button>`;
  }
  window.initHome = function initHome() {
    home = document.getElementById('view-home');
    if (!home || initialized) { window.refreshHome(); return; }
    initialized = true;
    home.addEventListener('click', event => {
      const button = event.target.closest('button');
      if (!button || !home.contains(button)) return;
      if (button.dataset.homeKind) { setMaterial(button.dataset.homeKind); if (button.closest('.ph-hero-space')) goToElement(query('#ph-materials'), isNatural() ? 'instant' : 'smooth'); }
      if (button.dataset.homeJump) goToElement(document.getElementById(button.dataset.homeJump), isNatural() ? 'instant' : 'smooth');
      if (button.dataset.homeLocate) locate(button.dataset.homeLocate);
      if (button.dataset.homeVersion) version(button.dataset.homeVersion);
      if (button.hasAttribute('data-home-step-button')) {
        const value = Number(button.dataset.homeStepButton);
        if (isNatural()) { selectStep(value); goToElement(query(`[data-home-scene="${value}"]`), 'instant'); }
        else { const sequence = query('#ph-sequence'), stage = query('#ph-sticky-stage'); const travel = Math.max(1, sequence.offsetHeight - stage.offsetHeight); window.scrollTo({ top: window.scrollY + sequence.getBoundingClientRect().top - 92 + travel * (value / 3 + .03), behavior: 'smooth' }); }
      }
    });
    home.addEventListener('keydown', event => {
      const button = event.target.closest('.ph-material-tabs [role="tab"]');
      if (!button || !['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','Home','End'].includes(event.key)) return;
      const tabs = all('.ph-material-tabs [role="tab"]'), current = tabs.indexOf(button);
      const index = event.key === 'Home' ? 0 : event.key === 'End' ? tabs.length - 1 : (current + (['ArrowRight','ArrowDown'].includes(event.key) ? 1 : -1) + tabs.length) % tabs.length;
      event.preventDefault(); tabs[index].focus(); setMaterial(tabs[index].dataset.homeKind);
    });
    window.addEventListener('scroll', schedule, { passive: true });
    window.addEventListener('resize', schedule, { passive: true });
    reduced.addEventListener('change', schedule); narrow.addEventListener('change', schedule);
    observer = new MutationObserver(schedule);
    observer.observe(document.body, { attributes: true, attributeFilter: ['class','data-motion','data-view'] });
    selectStep(0); schedule();
  };
  window.refreshHome = function refreshHome() { if (home) { selectStep(Math.max(0, step)); schedule(); } };
})();
