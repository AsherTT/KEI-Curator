import { useEffect, useRef, useState, useSyncExternalStore } from 'react'
import type { CSSProperties } from 'react'
import { Link, NavLink, Outlet, useLocation } from 'react-router'
import { Button } from '@/components/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from '@/components/ui/dialog'
import { Sidebar, SidebarContent, SidebarFooter, SidebarHeader, SidebarInset, SidebarProvider, useSidebar } from '@/components/ui/sidebar'
import { PortalIcon } from './PortalIcon'
import { useAppearance } from '@/features/appearance/Appearance'
import { rememberVisit } from './workbench-state'
import { authAdapter } from '@/api/auth'
import { SessionNotice } from '@/features/auth/SessionNotice'
import '@/components/motion/breath-orb.css'
import './portal.css'

const primary = [
  { title: '工作台', path: '/portal', icon: 'grid' },
  { title: '来源与订阅', path: '/portal/sources', icon: 'shield' },
  { title: '获取与更新', path: '/portal/acquisition', icon: 'download' },
  { title: '加工与质量', path: '/portal/quality', icon: 'folder' },
  { title: '运行保障', path: '/portal/operations', icon: 'activity', planned: true },
]
const services = [
  { title: '资产库', path: '/portal/assets', icon: 'database' },
  { title: '知识与数据服务', path: '/portal/knowledge', icon: 'layers' },
  { title: 'Curator', path: '/portal/curator', icon: 'spark' },
]

function PortalSidebar() {
  const { isMobile, setOpenMobile } = useSidebar()
  const { pathname, search, hash } = useLocation()
  const session = useSyncExternalStore(authAdapter.subscribe, authAdapter.getSession)
  const [logoutError, setLogoutError] = useState(false)
  const closeMobile = () => { if (isMobile) setOpenMobile(false) }
  return <Sidebar collapsible="offcanvas" variant="inset" className="portal-navigation" aria-label="Portal 导航">
    <SidebarHeader><Link to="/" className="portal-brand" onClick={closeMobile}><span className="portal-brand-mark"><svg width="30" height="32" viewBox="0 0 30 34" fill="none" aria-hidden="true"><path d="M15 2 28 9.5v15L15 32 2 24.5v-15L15 2Z" stroke="currentColor" strokeWidth="1.7" /><path d="m2 9.5 13 7.7 13-7.7M15 17v15M8.5 6l13 7.5v15" stroke="currentColor" strokeWidth="1.4" /></svg></span><span><strong>KEI-Curator</strong><small>个人资料空间</small></span></Link></SidebarHeader>
    <SidebarContent><nav className="portal-sidebar-nav" aria-label="工作区页面">{primary.map(item => <NavLink key={item.path} to={item.path} end onClick={closeMobile}><PortalIcon name={item.icon} />{item.title}{item.planned && <small>规划</small>}</NavLink>)}<p className="portal-nav-group-title">数据与服务</p>{services.map(item => <NavLink key={item.path} to={item.path} onClick={closeMobile}><PortalIcon name={item.icon} />{item.title}</NavLink>)}</nav></SidebarContent>
    <SidebarFooter><nav className="portal-sidebar-nav"><Link to="/" onClick={closeMobile}><PortalIcon name="back" />返回首页</Link></nav>
      <div className="portal-local"><i className="breath-orb" aria-hidden="true" />
        <span className="portal-account" title={session ? session.user.name + ' · ' + session.user.email : undefined}>
          {session ? session.user.name : '本机个人空间'}
        </span>
        {session ? <button type="button" onClick={async () => {
          try { await authAdapter.signOut(); setLogoutError(false) } catch { setLogoutError(true) }
        }}>退出</button> : <Link to={'/login?' + new URLSearchParams({ returnTo: pathname + search + hash })} onClick={closeMobile}>登录 / 注册</Link>}
      </div>
      {session && logoutError && <p role="alert">退出失败，请检查浏览器存储权限。</p>}
    </SidebarFooter>
  </Sidebar>
}

function NavigationToggle() {
  const { toggleSidebar, open, openMobile, isMobile } = useSidebar()
  return <button className="portal-icon-button" onClick={toggleSidebar} aria-label="切换导航" aria-expanded={isMobile ? openMobile : open}><PortalIcon name="sidebar" /></button>
}

export function PortalLayout() {
  const location = useLocation()
  useEffect(() => {
    rememberVisit(location.pathname, new URLSearchParams(location.search))
  }, [location.pathname, location.search])
  const title = [...primary, ...services].find(item => item.path === location.pathname)?.title ?? '工作台'
  const [preferencesOpen, setPreferencesOpen] = useState(false)
  const preferencesTrigger = useRef<HTMLButtonElement>(null)
  const { reduceMotion: lessMotion, reduceTransparency: lessTransparency, setReduceMotion: setLessMotion, setReduceTransparency: setLessTransparency } = useAppearance()
  return <div className="portal-backdrop" data-less-motion={lessMotion} data-less-transparency={lessTransparency}><SidebarProvider className="portal-shell" style={{ '--sidebar-width': '242px', '--header-height': '72px' } as CSSProperties}>
    <a href="#main-content" className="portal-skip-link">跳到主要内容</a>
    <PortalSidebar />
    <SidebarInset id="main-content" tabIndex={-1}>
      <header className="portal-header"><NavigationToggle /><h1>{title}</h1><div className="portal-header-right"><span className="portal-runtime">本机个人空间</span><div className="portal-header-tools"><Link className="portal-search-action" to="/portal/assets?focus=search" aria-label="按资料名搜索"><PortalIcon name="search" /><span>按资料名搜索</span></Link><button ref={preferencesTrigger} className="portal-icon-button" aria-label="显示偏好" onClick={() => setPreferencesOpen(true)}><PortalIcon name="sliders" /></button><i className="portal-tool-divider" aria-hidden="true" /><Link className="portal-button portal-primary" to="/portal/assets?import=1"><PortalIcon name="plus" />导入资料</Link></div></div></header>
      <div className="portal-content"><SessionNotice /><Outlet /></div>
    </SidebarInset>
    <Dialog open={preferencesOpen} onOpenChange={setPreferencesOpen}><DialogContent className="portal-preferences" onCloseAutoFocus={event => { event.preventDefault(); preferencesTrigger.current?.focus() }}><DialogHeader><DialogTitle>显示偏好</DialogTitle><DialogDescription>工作台使用银墨灰配色。</DialogDescription></DialogHeader><div className="portal-preference-color"><i />银墨灰</div><div className="flex flex-wrap gap-3"><Button variant="outline" aria-pressed={lessMotion} onClick={() => setLessMotion(!lessMotion)}>减少动效</Button><Button variant="outline" aria-pressed={lessTransparency} onClick={() => setLessTransparency(!lessTransparency)}>减少透明度</Button></div></DialogContent></Dialog>
  </SidebarProvider></div>
}
