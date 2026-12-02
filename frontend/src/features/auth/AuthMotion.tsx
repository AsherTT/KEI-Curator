import { useLayoutEffect, useRef } from 'react'
import type { CSSProperties, ReactNode } from 'react'
import { evaluatePasswordStrength } from './auth-logic'

export function TextReveal({ words }: { words: string[] }) {
  return <h1 aria-label={words.join('')}>{words.map((word, index) =>
    <span key={word} className="auth-word" aria-hidden="true">
      <span style={{ '--ti': index } as CSSProperties}>{word}</span>
    </span>)}</h1>
}

export function StrengthMeter({ password }: { password: string }) {
  const { score, label, tone } = evaluatePasswordStrength(password)
  return <div className="auth-meter" style={{ '--tone': tone } as CSSProperties}>
    <div className="auth-bars" role="meter" aria-label="密码强度" aria-valuemin={0} aria-valuemax={4}
      aria-valuenow={score} aria-valuetext={label + '，' + score + ' / 4'}>
      {[1, 2, 3, 4].map(level => <i key={level}><b data-filled={level <= score} /></i>)}
    </div>
    <div className="auth-meter-note" aria-live="polite"><span>{label}</span><span>{score} / 4</span></div>
  </div>
}

// Keep the natural height up to date as validation, wrapping or a disclosure changes it.
// On tab changes, animate from the last visible height and release clipping at rest.
export function FormStage({ mode, reduceMotion, children }: {
  mode: string; reduceMotion: boolean; children: ReactNode
}) {
  const stage = useRef<HTMLDivElement>(null)
  const lastHeight = useRef(0)
  const lastMode = useRef(mode)

  useLayoutEffect(() => {
    const node = stage.current!
    const target = node.getBoundingClientRect().height
    const previous = lastHeight.current
    const switching = lastMode.current !== mode
    lastMode.current = mode
    let animation: Animation | undefined

    const observe = new ResizeObserver(() => { lastHeight.current = node.getBoundingClientRect().height })
    observe.observe(node)
    if (switching && !reduceMotion && previous && previous !== target) {
      node.classList.add('is-animating')
      animation = node.animate([{ height: previous + 'px' }, { height: target + 'px' }],
        { duration: 420, easing: 'cubic-bezier(.22,1,.36,1)' })
      animation.onfinish = () => { node.classList.remove('is-animating') }
    }
    return () => {
      observe.disconnect()
      if (animation?.playState === 'running') lastHeight.current = node.getBoundingClientRect().height
      animation?.cancel()
      node.classList.remove('is-animating')
    }
  }, [mode, reduceMotion])

  return <div className="form-stage" ref={stage}>{children}</div>
}
