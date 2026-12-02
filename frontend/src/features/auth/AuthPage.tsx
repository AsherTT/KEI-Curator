import { useEffect, useLayoutEffect, useRef } from 'react'
import type { PointerEvent } from 'react'
import { Link, useLocation, useNavigate } from 'react-router'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { useAppearance } from '@/features/appearance/Appearance'
import { useMediaQuery } from '@/features/home/useMediaQuery'
import { AuthForm } from './AuthForm'
import { FormStage, TextReveal } from './AuthMotion'
import { SessionNotice } from './SessionNotice'
import { sanitizeReturnTo } from './auth-logic'
import './auth.css'

const modes = ['login', 'register'] as const

export default function AuthPage() {
  const { pathname, search, key } = useLocation()
  const navigate = useNavigate()
  const mode = pathname.toLowerCase().replace(/\/$/, '') === '/register' ? 'register' : 'login'
  const register = mode === 'register'
  const rawReturn = new URLSearchParams(search).get('returnTo')
  const returnTo = sanitizeReturnTo(rawReturn)
  const { reduceMotion, reduceTransparency } = useAppearance()
  const systemMotion = useMediaQuery('(prefers-reduced-motion: reduce)')
  const still = reduceMotion || systemMotion
  const activeRequest = useRef<AbortController | null>(null)

  function cancelRequest() { activeRequest.current?.abort() }
  function beginRequest() {
    cancelRequest()
    activeRequest.current = new AbortController()
    return activeRequest.current.signal
  }
  useLayoutEffect(() => cancelRequest, [key])

  useEffect(() => {
    const old = document.title
    document.title = (register ? '注册账号' : '登录') + ' · KEI-Curator'
    return () => { document.title = old }
  }, [register])

  function parallax(event: PointerEvent<HTMLDivElement>) {
    if (still || event.pointerType !== 'mouse') return
    const { currentTarget, clientX, clientY } = event
    currentTarget.style.setProperty('--ring-x', ((clientX / window.innerWidth - 0.5) * 7) + 'px')
    currentTarget.style.setProperty('--ring-y', ((clientY / window.innerHeight - 0.5) * 5) + 'px')
  }

  return <div className="auth-page" data-less-motion={still} data-less-transparency={reduceTransparency} onPointerMove={parallax}>
    <div className="auth-air" aria-hidden="true"><i className="auth-arc left" /><i className="auth-arc right" /><i className="auth-glow" /></div>
    <header className="auth-header">
      <Link className="auth-brand" to="/" onClick={cancelRequest}>
        <svg width="30" height="32" viewBox="0 0 30 34" fill="none" aria-hidden="true">
          <path d="M15 2 28 9.5v15L15 32 2 24.5v-15L15 2Z" stroke="currentColor" strokeWidth="1.7" />
          <path d="m2 9.5 13 7.7 13-7.7M15 17v15M8.5 6l13 7.5v15" stroke="currentColor" strokeWidth="1.4" />
        </svg>
        <span><strong>KEI-Curator</strong><small>个人资料空间</small></span>
      </Link>
      <Link className="auth-back" to="/" onClick={cancelRequest}>返回首页</Link>
    </header>
    <main className="auth-center"><section className="auth-island" aria-label="登录与注册">
      <Tabs className="auth-card" value={mode} onValueChange={value => {
        cancelRequest()
        navigate('/' + value + (rawReturn === null ? '' : '?' + new URLSearchParams({ returnTo })))
      }}>
        <div key={mode} className="auth-head">
          <TextReveal words={[register ? '创建' : '回到', '你的', '资料空间']} />
          <p>{register ? '设置凭证后即可开始整理来源与固定版本' : '登录以管理来源、加工质量与对话取数'}</p>
        </div>
        <TabsList className="auth-tabs" aria-label="账号操作">
          <span className="auth-pill" aria-hidden="true" data-register={register} />
          <TabsTrigger value="login">登录</TabsTrigger><TabsTrigger value="register">注册账号</TabsTrigger>
        </TabsList>
        <SessionNotice />
        <FormStage mode={mode} reduceMotion={still}>
          {modes.map(value => <TabsContent key={value} forceMount value={value} className="auth-panel" hidden={value !== mode}>
            <AuthForm mode={value} returnTo={returnTo} beginRequest={beginRequest} cancelRequest={cancelRequest} />
          </TabsContent>)}
        </FormStage>
      </Tabs>
    </section></main>
    <footer className="auth-footer"><span><i className="breath-orb" aria-hidden="true" />本机个人空间运行中</span><span>KEI-Curator · 银墨灰工作台</span></footer>
  </div>
}
