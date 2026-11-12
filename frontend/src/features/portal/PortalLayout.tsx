import type { CSSProperties } from 'react'
import { Link, NavLink, Outlet, useLocation } from 'react-router'
import { Activity, ArrowLeft, Database, Download, Folder, Layers, LayoutDashboard, Plus, ShieldCheck, Sparkles } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Separator } from '@/components/ui/separator'
import {
  Sidebar, SidebarContent, SidebarFooter, SidebarGroup, SidebarGroupContent, SidebarGroupLabel,
  SidebarHeader, SidebarInset, SidebarMenu, SidebarMenuButton, SidebarMenuItem, SidebarProvider, SidebarTrigger, useSidebar,
} from '@/components/ui/sidebar'

const primary = [
  { title: '工作台', path: '/portal', icon: LayoutDashboard },
  { title: '来源与订阅', path: '/portal/sources', icon: ShieldCheck },
  { title: '获取与更新', path: '/portal/acquisition', icon: Download, planned: true },
  { title: '加工与质量', path: '/portal/quality', icon: Folder },
  { title: '运行保障', path: '/portal/operations', icon: Activity, planned: true },
]
const services = [
  { title: '资产库', path: '/portal/assets', icon: Database },
  { title: '知识与数据服务', path: '/portal/knowledge', icon: Layers, planned: true },
  { title: 'Curator', path: '/portal/curator', icon: Sparkles, planned: true },
]

function PortalSidebar() {
  const location = useLocation()
  const { isMobile, setOpenMobile } = useSidebar()
  const closeMobile = () => { if (isMobile) setOpenMobile(false) }
  return <Sidebar collapsible="offcanvas" variant="inset">
    <SidebarHeader><SidebarMenu><SidebarMenuItem>
      <SidebarMenuButton asChild className="data-[slot=sidebar-menu-button]:p-1.5!">
        <Link to="/" onClick={closeMobile}><Database /><span className="text-base font-semibold">KEI-Curator</span></Link>
      </SidebarMenuButton>
    </SidebarMenuItem></SidebarMenu></SidebarHeader>
    <SidebarContent>
      <SidebarGroup><SidebarGroupContent className="flex flex-col gap-2">
        <SidebarMenu><SidebarMenuItem className="flex items-center gap-2">
          <Button asChild className="min-w-0 flex-1 justify-start"><Link to="/portal/assets?import=1" onClick={closeMobile}><Plus data-icon="inline-start" />导入资料</Link></Button>
          <Button asChild size="icon" variant="outline"><Link to="/portal/sources" onClick={closeMobile} aria-label="来源与许可"><ShieldCheck /></Link></Button>
        </SidebarMenuItem></SidebarMenu>
        <SidebarMenu>{primary.map(item => <SidebarMenuItem key={item.path}>
          <SidebarMenuButton asChild isActive={location.pathname === item.path} tooltip={item.title}>
            <NavLink to={item.path} end onClick={closeMobile}><item.icon /><span>{item.title}{item.planned ? '（规划）' : ''}</span></NavLink>
          </SidebarMenuButton>
        </SidebarMenuItem>)}</SidebarMenu>
      </SidebarGroupContent></SidebarGroup>
      <SidebarGroup><SidebarGroupLabel>数据与服务</SidebarGroupLabel><SidebarGroupContent><SidebarMenu>
        {services.map(item => <SidebarMenuItem key={item.path}><SidebarMenuButton asChild isActive={location.pathname === item.path} tooltip={item.title}>
          <NavLink to={item.path} onClick={closeMobile}><item.icon /><span>{item.title}{item.planned ? '（规划）' : ''}</span></NavLink>
        </SidebarMenuButton></SidebarMenuItem>)}
      </SidebarMenu></SidebarGroupContent></SidebarGroup>
      <SidebarGroup className="mt-auto"><SidebarGroupContent><SidebarMenu><SidebarMenuItem><SidebarMenuButton asChild>
        <Link to="/" onClick={closeMobile}><ArrowLeft /><span>返回首页</span></Link>
      </SidebarMenuButton></SidebarMenuItem></SidebarMenu></SidebarGroupContent></SidebarGroup>
    </SidebarContent>
    <SidebarFooter><div className="flex items-center gap-3 px-2 py-3"><Badge variant="outline">本机</Badge><span className="text-sm text-muted-foreground">个人工作空间</span></div></SidebarFooter>
  </Sidebar>
}

export function PortalLayout() {
  const location = useLocation()
  const title = [...primary, ...services].find(item => item.path === location.pathname)?.title ?? '工作台'
  return <SidebarProvider style={{ '--sidebar-width': 'calc(var(--spacing) * 72)', '--header-height': 'calc(var(--spacing) * 12)' } as CSSProperties}>
    <a href="#main-content" className="sr-only rounded-md bg-background px-4 py-2 focus:not-sr-only focus:fixed focus:top-2 focus:left-2 focus:z-50 focus:ring-2 focus:ring-ring">跳到主要内容</a>
    <PortalSidebar />
    <SidebarInset id="main-content">
      <header className="flex h-(--header-height) shrink-0 items-center gap-2 border-b transition-[width,height] ease-linear">
        <div className="flex w-full items-center gap-1 px-4 lg:gap-2 lg:px-6"><SidebarTrigger aria-label="切换导航" className="-ml-1" /><Separator orientation="vertical" className="mx-2 data-[orientation=vertical]:h-4" /><h1 className="text-base font-medium">{title}</h1><Badge variant="outline" className="ml-auto">本机运行</Badge></div>
      </header>
      <div className="flex flex-1 flex-col"><div className="@container/main flex flex-1 flex-col gap-2"><Outlet /></div></div>
    </SidebarInset>
  </SidebarProvider>
}
