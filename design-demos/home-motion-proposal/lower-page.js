import { mountModuleExplorer } from './module-explorer.js';

const explorer = document.getElementById('module-explorer');
mountModuleExplorer(explorer);

const flowButtons = [...document.querySelectorAll('[data-step]')];
const flowPanel = document.getElementById('flow-panel');
const flowTrack = document.querySelector('.flow-track');
const flowPin = document.querySelector('.flow-pin');
const flowContents = [
  `<div class="preview-heading"><h3>行业研究摘录</h3><span class="demo-badge">来源示例</span></div><p class="preview-subtitle">先记录出处和许可，再导入资料。</p><div class="data-row"><span>来源</span><strong>演示来源 A</strong></div><div class="data-row"><span>资料类型</span><strong>文本</strong></div><div class="data-row"><span>许可状态</span><strong>已核对 · 示例</strong></div><details class="flow-details"><summary>展开来源说明</summary><p>该条为合成样例。正式资料需要保存原始链接、许可类型和核对记录；公开可下载不代表允许任意使用。</p></details>`,
  `<div class="preview-heading"><h3>保存每一次导入</h3><span class="demo-badge">版本示例</span></div><p class="preview-subtitle">保留原件，新的导入不会覆盖历史版本。</p><div class="version-tile"><div><strong>v1 · 原始导入</strong><small>原件与来源记录保留</small></div><span class="demo-badge">历史版本</span></div><div class="version-tile highlight"><div><strong>v2 · 本次导入</strong><small>独立保存，等待检查</small></div><span class="demo-badge">当前查看</span></div><p class="preview-notice">这里演示版本关系，不会写入真实资料库。</p>`,
  `<div class="preview-heading"><h3>新版本需要先核对</h3><span class="demo-badge">检查示例</span></div><p class="preview-subtitle">发现问题时先隔离，旧的可用版本继续保留。</p><div class="data-row"><span>v3 · 新导入</span><strong>已隔离</strong></div><div class="data-row"><span>示例问题</span><strong>缺少一列必要字段</strong></div><div class="data-row"><span>v2 · 旧版本</span><strong>仍可使用</strong></div><details class="flow-details"><summary>查看问题与处理方式</summary><p>补齐缺失字段后重新导入，再查看新的检查结果。自动规则只能检查其覆盖的内容，不能代替来源与内容核对。</p></details>`,
  `<div class="preview-heading"><h3>交付选定的版本</h3><span class="demo-badge">交付示例</span></div><p class="preview-subtitle">知道拿到的是哪份资料、来自哪里，以及哪一版。</p><div class="data-row"><span>资料</span><strong>行业研究摘录</strong></div><div class="data-row"><span>交付版本</span><strong>v2 · 可用示例</strong></div><div class="data-row"><span>随附说明</span><strong>来源、许可与检查结果</strong></div><p class="preview-notice">后续 Agent 与人工操作复用相同的版本和许可规则，不能绕过发布门禁。</p>`,
];

let flowIndex = -1;
function selectFlow(index, navigate = false) {
  if (index !== flowIndex) {
    flowIndex = index;
    flowPanel.innerHTML = flowContents[index];
    flowPanel.setAttribute('aria-labelledby', `flow-tab-${index}`);
    flowPanel.dataset.step = index;
    flowButtons.forEach((button, i) => {
      button.setAttribute('aria-selected', String(index === i));
      button.tabIndex = index === i ? 0 : -1;
    });
  }
  if (navigate && innerWidth > 760 && !reduced.matches && document.body.dataset.motion !== 'paused') {
    const offset = flowTrack.getBoundingClientRect().top + scrollY;
    const span = Math.max(1, flowTrack.offsetHeight - flowPin.offsetHeight);
    scrollTo({ top: offset - innerHeight * .08 + span * index / 3, behavior: 'smooth' });
  }
}

const reduced = matchMedia('(prefers-reduced-motion: reduce)');
selectFlow(0);
flowButtons.forEach((button, i) => {
  button.addEventListener('click', () => selectFlow(i, true));
  button.addEventListener('keydown', event => {
    let next;
    if (event.key === 'ArrowDown' || event.key === 'ArrowRight') next = (i + 1) % flowButtons.length;
    if (event.key === 'ArrowUp' || event.key === 'ArrowLeft') next = (i - 1 + flowButtons.length) % flowButtons.length;
    if (event.key === 'Home') next = 0;
    if (event.key === 'End') next = flowButtons.length - 1;
    if (next === undefined) return;
    event.preventDefault();
    selectFlow(next);
    flowButtons[next].focus({ preventScroll: true });
  });
});

const visualCopy = document.querySelector('[data-scroll-copy]');
const copy = visualCopy.textContent.replaceAll('\\n', '\n');
const characters = [];
visualCopy.textContent = '';
for (const char of copy) {
  if (char === '\n') {
    visualCopy.append(document.createElement('br'));
    continue;
  }
  const span = document.createElement('span');
  span.className = 'reveal-char';
  span.textContent = char;
  visualCopy.append(span);
  characters.push(span);
}
const reading = document.querySelector('.reading-section');
const clamp = value => Math.max(0, Math.min(1, value));
function paintReading(progress) {
  characters.forEach((span, index) => {
    const fill = clamp((progress * (characters.length + 4) - index) / 4);
    span.style.setProperty('--fill', `${(fill * 100).toFixed(1)}%`);
  });
  reading.style.setProperty('--read-progress', progress);
  reading.dataset.progress = progress.toFixed(3);
}

let media;
function setupScrollEffects() {
  media?.revert();
  const { gsap, ScrollTrigger } = window;
  if (!gsap || !ScrollTrigger || document.body.dataset.motion === 'paused') {
    paintReading(1);
    return;
  }
  gsap.registerPlugin(ScrollTrigger);
  media = gsap.matchMedia();
  media.add({ all: '(min-width: 0px)', desktop: '(min-width: 761px)', reduce: '(prefers-reduced-motion: reduce)' }, context => {
    const { desktop, reduce } = context.conditions;
    if (reduce) {
      paintReading(1);
      return;
    }
    const progress = { value: 0 };
    paintReading(0);
    gsap.to(progress, {
      value: 1, ease: 'none', onUpdate: () => paintReading(progress.value),
      scrollTrigger: { trigger: reading, start: 'top 65%', end: 'bottom 78%', scrub: .35, invalidateOnRefresh: true },
    });
    if (desktop) {
      ScrollTrigger.create({
        trigger: flowTrack, start: 'top 8%',
        end: () => `+=${Math.max(1, flowTrack.offsetHeight - flowPin.offsetHeight)}`,
        onUpdate: self => selectFlow(Math.min(3, Math.floor(self.progress * 4))),
        invalidateOnRefresh: true,
      });
    }
    gsap.fromTo('.portal-stage', { rotationX: desktop ? 8 : 0, y: desktop ? 44 : 18, scale: .96 }, {
      rotationX: 0, y: 0, scale: 1, ease: 'none',
      scrollTrigger: { trigger: '.workspace-section', start: 'top 90%', end: 'top 32%', scrub: .4, invalidateOnRefresh: true },
    });
    gsap.fromTo('.closing-section', { '--closing-progress': 0 }, {
      '--closing-progress': .85, ease: 'none',
      scrollTrigger: { trigger: '.closing-section', start: 'top 90%', end: 'bottom bottom', scrub: .3 },
    });
    return () => paintReading(1);
  });
  document.fonts.ready.then(() => ScrollTrigger.refresh());
}
setupScrollEffects();
document.addEventListener('kei-motion', setupScrollEffects);

const dialog = document.getElementById('workspace-dialog');
const iframe = document.getElementById('workspace-frame');
const openDialog = () => {
  iframe.src = '../shadcn-official/dist/?view=kei';
  dialog.showModal();
};
document.getElementById('open-workspace').addEventListener('click', openDialog);
document.getElementById('workspace-image').addEventListener('click', openDialog);
document.getElementById('close-workspace').addEventListener('click', () => dialog.close());
dialog.addEventListener('close', () => { iframe.src = 'about:blank'; });
dialog.addEventListener('click', event => {
  if (event.target !== dialog) return;
  const box = dialog.getBoundingClientRect();
  if (event.clientX < box.left || event.clientX > box.right || event.clientY < box.top || event.clientY > box.bottom) dialog.close();
});

document.body.dataset.lowerReady = 'true';

let refreshFrame;
const explorerResize = new ResizeObserver(() => {
  cancelAnimationFrame(refreshFrame);
  refreshFrame = requestAnimationFrame(() => window.ScrollTrigger?.refresh());
});
explorerResize.observe(explorer);
