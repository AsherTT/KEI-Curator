import { useEffect, useRef, useState } from 'react'
import type { KeyboardEvent, MouseEvent } from 'react'
import { useNavigate } from 'react-router'
import { Sparkles } from 'lucide-react'
import { useAppearance } from '@/features/appearance/Appearance'
import { HomeMarkup } from './HomeMarkup'
import type { MaterialKind } from './HomeExamples'
import { useMediaQuery } from './useMediaQuery'
import './home.css'

export default function HomePage() {
  const navigate = useNavigate()
  const root = useRef<HTMLDivElement>(null)
  const [kind, setKind] = useState<MaterialKind>('pdf')
  const [step, setStep] = useState(0)
  const [location, setLocation] = useState(1)
  const [version, setVersion] = useState<'current' | 'previous'>('current')
  const [preferences, setPreferences] = useState(false)
  const { reduceMotion, reduceTransparency, setReduceMotion, setReduceTransparency } = useAppearance()
  const narrow = useMediaQuery('(max-width: 760px)')
  const natural = reduceMotion || narrow

  useEffect(() => {
    const title = document.title
    document.title = 'KEI-Curator · 个人资料工作台'
    return () => { document.title = title }
  }, [])

  useEffect(() => {
    let frame = 0
    function update() {
      frame = 0
      const sequence = root.current?.querySelector<HTMLElement>('#ph-sequence')
      const stage = root.current?.querySelector<HTMLElement>('#ph-sticky-stage')
      if (!sequence || !stage || natural) return
      const top = sequence.getBoundingClientRect().top - 92
      const travel = Math.max(1, sequence.offsetHeight - stage.offsetHeight)
      const progress = Math.max(0, Math.min(1, -top / travel))
      stage.style.setProperty('--story-progress', String(progress))
      setStep(Math.min(2, Math.floor(progress * 3)))
    }
    function homeScroll() { if (!frame) frame = requestAnimationFrame(update) }
    window.addEventListener('scroll', homeScroll, { passive: true })
    window.addEventListener('resize', homeScroll, { passive: true })
    homeScroll()
    return () => {
      window.removeEventListener('scroll', homeScroll)
      window.removeEventListener('resize', homeScroll)
      if (frame) cancelAnimationFrame(frame)
    }
  }, [natural])

  useEffect(() => {
    const anchor = window.location.hash.slice(1)
    if (!anchor || anchor === 'home') return
    const frame = requestAnimationFrame(() => root.current?.querySelector(`#${CSS.escape(anchor)}`)?.scrollIntoView({ behavior: 'instant' }))
    return () => cancelAnimationFrame(frame)
  }, [])

  function jump(id: string) {
    const element = root.current?.querySelector<HTMLElement>(`#${id}`)
    if (element) window.scrollTo({ top: Math.max(0, window.scrollY + element.getBoundingClientRect().top - 92), behavior: natural ? 'instant' : 'smooth' })
  }

  function click(event: MouseEvent<HTMLDivElement>) {
    if (!(event.target instanceof Element)) return
    const button = event.target.closest<HTMLButtonElement>('button')
    if (!button || button.disabled) return
    const data = button.dataset
    if (data.route) { navigate(data.route === 'home' ? '/' : ['portal', 'login'].includes(data.route) ? '/' + data.route : `/portal/${data.route}`); return }
    if (data.homeKind) {
      setKind(data.homeKind as MaterialKind)
      if (button.closest('.ph-hero-space')) jump('ph-materials')
    }
    if (data.homeJump) jump(data.homeJump)
    if (data.homeLocate) setLocation(Number(data.homeLocate))
    if (data.homeVersion) setVersion(data.homeVersion as 'current' | 'previous')
    if (data.homeStepButton !== undefined) {
      const value = Number(data.homeStepButton)
      if (natural) {
        setStep(value)
        const scene = root.current?.querySelector<HTMLElement>(`[data-home-scene="${value}"]`)
        if (scene) window.scrollTo({ top: Math.max(0, window.scrollY + scene.getBoundingClientRect().top - 92), behavior: 'instant' })
      } else {
        const sequence = root.current?.querySelector<HTMLElement>('#ph-sequence')
        const stage = root.current?.querySelector<HTMLElement>('#ph-sticky-stage')
        if (sequence && stage) window.scrollTo({ top: window.scrollY + sequence.getBoundingClientRect().top - 92 + Math.max(1, sequence.offsetHeight - stage.offsetHeight) * (value / 3 + .03), behavior: 'smooth' })
      }
    }
  }

  function keys(event: KeyboardEvent<HTMLDivElement>) {
    if (event.key === 'Escape') { setPreferences(false); return }
    if (!(event.target instanceof Element) || !event.target.closest('.ph-material-tabs [role=tab]')) return
    if (!['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', 'Home', 'End'].includes(event.key)) return
    const tabs = [...(root.current?.querySelectorAll<HTMLButtonElement>('.ph-material-tabs [role=tab]') ?? [])]
    const current = tabs.indexOf(event.target as HTMLButtonElement)
    const index = event.key === 'Home' ? 0 : event.key === 'End' ? tabs.length - 1 : (current + (['ArrowRight', 'ArrowDown'].includes(event.key) ? 1 : -1) + tabs.length) % tabs.length
    event.preventDefault(); tabs[index]?.focus(); setKind(tabs[index]?.dataset.homeKind as MaterialKind)
  }

  return <div ref={root} className={`exact-home${reduceMotion ? ' no-motion' : ''}${reduceTransparency ? ' no-transparency' : ''}`} data-palette="graphite" data-view="home" data-motion={reduceMotion ? 'off' : 'on'} onClick={click} onKeyDown={keys}>
    <div className="glass-environment" aria-hidden="true" />
    <a className="skip-link" href="#view-home">跳到主要内容</a>
    <header className="topbar"><div className="top-left"><button className="brand" data-route="home" aria-label="KEI-Curator 首页"><span className="brand-mark"><svg width="30" height="34" viewBox="0 0 30 34" fill="none"><path d="M15 2 28 9.5v15L15 32 2 24.5v-15L15 2Z" stroke="currentColor" strokeWidth="1.7" /><path d="m2 9.5 13 7.7 13-7.7M15 17v15M8.5 6l13 7.5v15" stroke="currentColor" strokeWidth="1.4" /></svg></span>KEI-Curator</button><span className="proto-label">功能演示 · 示例数据</span></div><div className="top-actions"><div className="palette-picker" aria-label="固定配色"><button data-palette="graphite" aria-pressed="true" aria-label="银墨灰，固定配色" disabled><i className="swatch graphite" /><span className="palette-name">银墨灰</span></button></div><div className="preferences"><button id="motion-toggle" aria-pressed={reduceMotion} onClick={() => setReduceMotion(!reduceMotion)}>减少动效</button><button id="transparency-toggle" aria-pressed={reduceTransparency} onClick={() => setReduceTransparency(!reduceTransparency)}>减少透明度</button></div><button className="icon-button" id="appearance-toggle" aria-label="显示偏好" aria-expanded={preferences} onClick={() => setPreferences(value => !value)}><Sparkles size={18} /></button><button className="button" data-route="login" style={{ display: 'inline-flex' }}>登录 / 注册</button><button className="button" data-route="portal">进入工作台</button></div></header>
    {preferences && <div className="home-preference-panel" role="group" aria-label="显示偏好"><button aria-pressed={reduceMotion} onClick={() => setReduceMotion(!reduceMotion)}>减少动效</button><button aria-pressed={reduceTransparency} onClick={() => setReduceTransparency(!reduceTransparency)}>减少透明度</button><button aria-label="关闭显示偏好" onClick={() => setPreferences(false)}>关闭</button></div>}
    <HomeMarkup kind={kind} step={step} natural={natural} motionOff={reduceMotion} location={location} version={version} />
  </div>
}
