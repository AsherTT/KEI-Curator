import { useCallback, useEffect, useRef, useState } from 'react';
import { Link } from 'react-router';
import { ArrowDown, ArrowUpRight, Pause, Play } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Dialog, DialogClose, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle, DialogTrigger } from '@/components/ui/dialog';
import { ToggleGroup, ToggleGroupItem } from '@/components/ui/toggle-group';
import { DataScene } from './DataScene';
import { FlowSteps } from './FlowSteps';
import { ModuleExplorer } from './ModuleExplorer';
import type { SceneHandle } from './scene';
import { useHomeMotion } from './useHomeMotion';
import { useMediaQuery } from './useMediaQuery';
import portalPreview from './assets/portal-preview.png';
import './home.css';

const PHASES = [
  { title: '收集资料', description: '文档、表格和图片在同一个地方管理。' },
  { title: '核对内容', description: '查看来源、版本和检查结果，再决定怎么使用。' },
  { title: '发布版本', description: '保留固定版本，按许可交给人或 Agent 使用。' },
];
const READING = '先把资料放进来。\n看清它来自哪里，\n哪一版可以使用。\n需要时，把选定的版本交出去。';

export default function HomePage() {
  const rootRef = useRef<HTMLDivElement>(null);
  const sceneRef = useRef<SceneHandle | null>(null);
  const phaseRef = useRef(0);
  const [phase, setPhase] = useState(0);
  const [step, setStep] = useState(0);
  const [paused, setPaused] = useState(false);
  const [previewOpen, setPreviewOpen] = useState(false);
  const reduce = useMediaQuery('(prefers-reduced-motion: reduce)');
  const desktop = useMediaQuery('(min-width: 761px)');
  const motionDisabled = paused || reduce;

  const updatePhase = useCallback((value: number) => {
    phaseRef.current = value;
    sceneRef.current?.setPhase(value);
    setPhase(Math.round(value));
  }, []);
  const updateFlow = useCallback((value: number) => setStep(value), []);
  useHomeMotion({ rootRef, disabled: motionDisabled, onPhase: updatePhase, onFlow: updateFlow });

  useEffect(() => {
    const previousTitle = document.title;
    document.title = 'KEI-Curator · 数据管理工作台';
    return () => { document.title = previousTitle; };
  }, []);

  useEffect(() => {
    // The initial document has no anchors until this lazy page has mounted.
    const target = ['#top', '#home-main', '#reading', '#data-path', '#modules', '#workspace'].includes(window.location.hash)
      ? document.getElementById(window.location.hash.slice(1)) : null;
    if (!target) return;
    const frame = requestAnimationFrame(() => target.scrollIntoView({ behavior: 'instant' }));
    return () => cancelAnimationFrame(frame);
  }, []);

  function selectPhase(value: string) {
    if (!value) return;
    const index = Number(value);
    updatePhase(index);
    if (!desktop || motionDisabled) return;
    const story = rootRef.current?.querySelector<HTMLElement>('.home-story');
    const stage = rootRef.current?.querySelector<HTMLElement>('.home-stage');
    if (story && stage) window.scrollTo({
      top: story.getBoundingClientRect().top + window.scrollY + (story.offsetHeight - stage.offsetHeight) * index / 2,
      behavior: 'smooth',
    });
  }

  function selectStep(value: number) {
    setStep(value);
    if (!desktop || motionDisabled) return;
    const track = rootRef.current?.querySelector<HTMLElement>('.home-flow-track');
    const pin = rootRef.current?.querySelector<HTMLElement>('.home-flow-pin');
    if (track && pin) window.scrollTo({
      top: track.getBoundingClientRect().top + window.scrollY - window.innerHeight * 0.08 + Math.max(1, track.offsetHeight - pin.offsetHeight) * value / 3,
      behavior: 'smooth',
    });
  }

  return <div ref={rootRef} className="kei-home" data-motion={motionDisabled ? 'paused' : 'active'}>
    <a className="home-skip" href="#home-main">跳到首页内容</a>
    <header className="home-header">
      <a className="home-brand" href="#top" aria-label="KEI-Curator 首页"><span className="home-brand-mark" aria-hidden="true" />KEI-Curator</a>
      <nav aria-label="首页导航"><a href="#reading">了解平台</a><a href="#modules">体验模块</a><a href="#workspace">查看工作台</a></nav>
      <Button asChild size="sm"><Link to="/portal">进入 Portal <ArrowUpRight data-icon="inline-end" /></Link></Button>
    </header>
    <main id="home-main">
      <div id="top" />
      <section className="home-story" aria-labelledby="hero-title">
        <div className="home-stage">
          <div className="home-hero">
            <div className="home-hero-copy">
              <p className="home-product-label">数据管理工作台</p>
              <h1 id="hero-title">管理你<br />收集的数据。</h1>
              <p className="home-intro">文档、表格和图片，放在一起管理。<br />查来源、核对版本、查看检查结果，<br />需要时再取用。</p>
              <div className="home-actions"><Button asChild size="lg"><Link to="/portal">进入 Portal <ArrowUpRight data-icon="inline-end" /></Link></Button><Button asChild variant="outline" size="lg"><a href="#modules">查看平台模块</a></Button></div>
              <p className="home-small-note">示例用于说明界面，不代表自动加工已上线。</p>
            </div>
            <div className="home-visual-wrap">
              <div className="home-visual-glow" aria-hidden="true" />
              <DataScene apiRef={sceneRef} phaseRef={phaseRef} paused={motionDisabled} />
              <div className="home-phase-caption" aria-live="polite"><span className="home-caption-rule" aria-hidden="true" /><div><strong>{PHASES[phase].title}</strong><p>{PHASES[phase].description}</p></div></div>
            </div>
          </div>
          <div className="home-stage-footer">
            <p className="home-scroll-hint"><ArrowDown aria-hidden="true" />向下滚动，看资料逐层展开</p>
            <ToggleGroup type="single" value={String(phase)} onValueChange={selectPhase} spacing={2}
              aria-label="查看动效阶段" className="home-phase-switch">
              {PHASES.map((item, index) => <ToggleGroupItem key={item.title} value={String(index)} data-phase={index}><span className="home-phase-number">0{index + 1}</span>{item.title}</ToggleGroupItem>)}
            </ToggleGroup>
            <Button variant="outline" size="sm" className="home-pause" aria-pressed={motionDisabled} disabled={reduce} data-testid="home-pause"
              onClick={() => setPaused(!paused)}>
              {motionDisabled ? <Play data-icon="inline-start" /> : <Pause data-icon="inline-start" />}
              {reduce ? '已减少动态' : paused ? '继续动态' : '暂停动态'}
            </Button>
          </div>
        </div>
      </section>

      <section id="reading" className="home-reading" aria-labelledby="reading-title">
        <div className="home-reading-pin">
          <p className="home-section-label" id="reading-title">从资料到可用版本</p>
          <p className="home-reading-copy"><span className="sr-only">{READING.replaceAll('\n', '')}</span><span aria-hidden="true">
            {[...READING].map((char, index) => char === '\n' ? <br key={index} /> : <span key={index} className="home-reveal-char">{char}</span>)}
          </span></p>
          <div className="home-reading-bottom"><p>向下滚动，文字随阅读进度逐句加深；向上滚动可以回看。</p><span className="home-reading-progress" aria-hidden="true"><i /></span></div>
        </div>
      </section>

      <FlowSteps step={step} onSelect={selectStep} />

      <section id="modules" className="home-feature-section" aria-labelledby="modules-title">
        <div className="home-section-heading"><div><p className="home-section-label">在首页试一试</p><h2 id="modules-title">七个模块，各自做什么。</h2></div><p>选择模块，再操作里面的示例。<br />已有基础与后续能力分别标明。</p></div>
        <ModuleExplorer />
      </section>

      <Dialog open={previewOpen} onOpenChange={setPreviewOpen}>
        <section id="workspace" className="home-workspace" aria-labelledby="workspace-title">
          <div className="home-section-heading"><div><p className="home-section-label">进入日常使用的界面</p><h2 id="workspace-title">回到工作台，接着处理资料。</h2></div><DialogTrigger asChild><Button variant="outline">放大查看工作台 <ArrowUpRight data-icon="inline-end" /></Button></DialogTrigger></div>
          <div className="home-portal-perspective"><DialogTrigger asChild><button type="button" className="home-portal-stage" aria-label="放大已定版工作台预览" data-testid="home-portal-preview">
            <img src={portalPreview} width={1440} height={1000} alt="已定版 Portal 工作台，图表和资料均为合成样例" loading="lazy" />
            <span>点击放大，查看工作台示例 <ArrowUpRight aria-hidden="true" /></span>
          </button></DialogTrigger></div>
          <p className="home-section-footnote">上图沿用已定版 Portal。本页的全部操作仅作用于示例，不会修改你的数据。</p>
        </section>
        <DialogContent className="home-workspace-dialog max-h-[94svh] gap-4 overflow-y-auto sm:max-w-[min(1280px,94vw)]" showCloseButton={false}>
          <DialogHeader><DialogTitle>工作台预览</DialogTitle><DialogDescription>合成样例截图，未连接业务服务。进入 Portal 后，可使用真实的资产与来源管理。</DialogDescription></DialogHeader>
          <img src={portalPreview} width={1440} height={1000} alt="已定版 Portal 的合成样例全图" className="h-auto w-full" />
          <DialogFooter><DialogClose asChild><Button variant="outline">关闭预览</Button></DialogClose><Button asChild><Link to="/portal">进入 Portal <ArrowUpRight data-icon="inline-end" /></Link></Button></DialogFooter>
        </DialogContent>
      </Dialog>

      <section className="home-closing" aria-labelledby="closing-title">
        <p className="home-section-label">从这里进入</p><h2 id="closing-title">打开工作台，<br />看看已有的资料。</h2><p>管理来源，核对版本，再取用需要的数据。</p>
        <div className="home-closing-actions"><Button asChild size="lg"><Link to="/portal">进入 Portal <ArrowUpRight data-icon="inline-end" /></Link></Button><Button asChild variant="link"><a href="#modules">查看平台模块</a></Button></div>
      </section>
    </main>
    <footer className="home-footer">KEI-Curator · 数据管理工作台</footer>
  </div>;
}
