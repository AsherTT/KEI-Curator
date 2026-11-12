import { useEffect } from 'react';
import type { RefObject } from 'react';

interface HomeMotionOptions {
  rootRef: RefObject<HTMLDivElement | null>;
  disabled: boolean;
  onPhase: (phase: number) => void;
  onFlow: (step: number) => void;
}

export function useHomeMotion({ rootRef, disabled, onPhase, onFlow }: HomeMotionOptions) {
  useEffect(() => {
    const root = rootRef.current;
    if (!root) return;
    let cancelled = false;
    let cleanup: (() => void) | undefined;
    const chars = [...root.querySelectorAll<HTMLElement>('.home-reveal-char')];
    const reading = root.querySelector<HTMLElement>('.home-reading');
    const paint = (value: number) => {
      chars.forEach((char, index) => {
        const fill = Math.max(0, Math.min(1, (value * (chars.length + 4) - index) / 4));
        char.style.setProperty('--fill', `${(fill * 100).toFixed(1)}%`);
      });
      reading?.style.setProperty('--read-progress', String(value));
      if (reading) reading.dataset.progress = value.toFixed(3);
    };
    paint(1);
    if (disabled) return;

    async function setup() {
      try {
        const [{ gsap }, { ScrollTrigger }] = await Promise.all([import('gsap'), import('gsap/ScrollTrigger')]);
        if (cancelled || !root) return;
        gsap.registerPlugin(ScrollTrigger);
        const context = gsap.context(() => {
          const media = gsap.matchMedia();
          media.add({ desktop: '(min-width: 761px)', all: '(min-width: 0px)' }, (mediaContext) => {
            const desktop = Boolean(mediaContext.conditions?.desktop);
            const story = root.querySelector<HTMLElement>('.home-story');
            const stage = root.querySelector<HTMLElement>('.home-stage');
            const flowTrack = root.querySelector<HTMLElement>('.home-flow-track');
            const flowPin = root.querySelector<HTMLElement>('.home-flow-pin');
            if (desktop && story && stage) {
              ScrollTrigger.create({
                trigger: story, start: 'top top',
                end: () => `+=${Math.max(1, story.offsetHeight - stage.offsetHeight)}`,
                onUpdate: (self) => onPhase(self.progress * 2),
                invalidateOnRefresh: true,
              });
            }
            if (reading) {
              const progress = { value: 0 };
              gsap.to(progress, {
                value: 1, ease: 'none', onUpdate: () => paint(progress.value),
                scrollTrigger: { trigger: reading, start: 'top 65%', end: 'bottom 78%', scrub: 0.35, invalidateOnRefresh: true },
              });
            }
            if (desktop && flowTrack && flowPin) {
              ScrollTrigger.create({
                trigger: flowTrack, start: 'top 8%',
                end: () => `+=${Math.max(1, flowTrack.offsetHeight - flowPin.offsetHeight)}`,
                onUpdate: (self) => onFlow(Math.min(3, Math.floor(self.progress * 4))),
                invalidateOnRefresh: true,
              });
            }
            const portal = root.querySelector('.home-portal-stage');
            if (portal) gsap.fromTo(portal, { rotationX: desktop ? 8 : 0, y: desktop ? 44 : 18, scale: 0.96 }, {
              rotationX: 0, y: 0, scale: 1, ease: 'none',
              scrollTrigger: { trigger: root.querySelector('.home-workspace'), start: 'top 90%', end: 'top 32%', scrub: 0.4, invalidateOnRefresh: true },
            });
            const closing = root.querySelector('.home-closing');
            if (closing) gsap.fromTo(closing, { '--closing-progress': 0 }, {
              '--closing-progress': 0.85, ease: 'none',
              scrollTrigger: { trigger: closing, start: 'top 90%', end: 'bottom bottom', scrub: 0.3 },
            });
            return () => paint(1);
          });
          return () => media.revert();
        }, root);
        let refreshFrame = 0;
        const resize = new ResizeObserver(() => {
          cancelAnimationFrame(refreshFrame);
          refreshFrame = requestAnimationFrame(() => {
            if (!cancelled) ScrollTrigger.refresh();
          });
        });
        const explorer = root.querySelector('.home-module-explorer');
        if (explorer) resize.observe(explorer);
        void document.fonts.ready.then(() => { if (!cancelled) ScrollTrigger.refresh(); });
        cleanup = () => {
          cancelAnimationFrame(refreshFrame);
          resize.disconnect();
          context.revert();
          paint(1);
        };
      } catch {
        // Reading and navigation remain complete when the optional motion chunk fails.
        if (!cancelled) paint(1);
      }
    }
    void setup();
    return () => { cancelled = true; cleanup?.(); };
  }, [rootRef, disabled, onPhase, onFlow]);
}
