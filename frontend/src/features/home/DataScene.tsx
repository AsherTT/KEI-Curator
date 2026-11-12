import { useEffect, useRef, useState } from 'react';
import type { RefObject } from 'react';
import type { SceneHandle } from './scene';

interface DataSceneProps {
  apiRef: RefObject<SceneHandle | null>;
  phaseRef: RefObject<number>;
  paused: boolean;
}

export function DataScene({ apiRef, phaseRef, paused }: DataSceneProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const pausedRef = useRef(paused);
  const [loading, setLoading] = useState(true);
  const [unavailable, setUnavailable] = useState(false);

  useEffect(() => {
    pausedRef.current = paused;
    apiRef.current?.setPaused(paused);
  }, [apiRef, paused]);

  useEffect(() => {
    const container = containerRef.current;
    if (!container) return;
    let cancelled = false;
    let requested = false;
    let ownScene: SceneHandle | undefined;
    const load = async () => {
      if (requested) return;
      requested = true;
      try {
        const { mountScene } = await import('./scene');
        if (cancelled) return;
        ownScene = mountScene(container);
        apiRef.current = ownScene;
        ownScene.setPaused(pausedRef.current);
        ownScene.setPhase(phaseRef.current);
        setLoading(false);
      } catch {
        if (cancelled) return;
        setLoading(false);
        setUnavailable(true);
      }
    };
    const observer = new IntersectionObserver((entries) => {
      if (entries.some((entry) => entry.isIntersecting)) {
        observer.disconnect();
        void load();
      }
    }, { rootMargin: '200px' });
    observer.observe(container);
    return () => {
      cancelled = true;
      observer.disconnect();
      if (apiRef.current === ownScene) apiRef.current = null;
      ownScene?.dispose();
    };
  }, [apiRef, phaseRef]);

  return <div className="home-scene-wrap">
    <div ref={containerRef} className="home-scene" data-testid="home-scene" aria-label="文档、表格和图片的三维分层模型，结构示意" />
    {loading ? <p className="home-scene-message" role="status">正在准备效果示意…</p> : null}
    {unavailable ? <div className="home-scene-fallback" role="img" aria-label="数据分层模型的文字说明">
      <strong>文档 · 表格 · 图片</strong>
      <p>收集资料 → 核对内容 → 发布版本</p>
      <small>当前环境暂不显示三维模型，其余内容与入口可正常使用。</small>
    </div> : null}
  </div>;
}
