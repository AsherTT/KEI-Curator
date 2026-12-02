import { Component, lazy, Suspense, useEffect } from 'react'
import type { ErrorInfo, ReactNode } from 'react'
import { BrowserRouter, Link, Route, Routes, useLocation } from 'react-router'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import { Skeleton } from '@/components/ui/skeleton'
import { AppearanceProvider } from '@/features/appearance/Appearance'

const HomePage = lazy(() => import('./features/home/HomePage'))
const AuthPage = lazy(() => import('./features/auth/AuthPage'))
const PortalLayout = lazy(() => import('./features/portal/PortalLayout').then(module => ({ default: module.PortalLayout })))
const OverviewPage = lazy(() => import('./features/portal/OverviewPage').then(module => ({ default: module.OverviewPage })))
const AssetLibraryPage = lazy(() => import('./features/portal/AssetLibraryPage').then(module => ({ default: module.AssetLibraryPage })))
const SourcesPage = lazy(() => import('./features/portal/SourcesPage').then(module => ({ default: module.SourcesPage })))
const AcquisitionPage = lazy(() => import('./features/subscriptions/SubscriptionWorkspace').then(module => ({ default: module.AcquisitionWorkspace })))
const QualityPage = lazy(() => import('./features/portal/QualityPage').then(module => ({ default: module.QualityPage })))
const KnowledgePage = lazy(() => import('./features/knowledge/KnowledgePage').then(module => ({ default: module.KnowledgePage })))
const CuratorPage = lazy(() => import('./features/curator/CuratorPage').then(module => ({ default: module.CuratorPage })))
const PlannedModulePage = lazy(() => import('./features/portal/PlannedModulePage').then(module => ({ default: module.PlannedModulePage })))

function RoutePosition() {
  const { pathname, hash } = useLocation()
  useEffect(() => {
    if (!hash) window.scrollTo(0, 0)
  }, [pathname, hash])
  return null
}

function LoadingPage() {
  return <div className="mx-auto flex min-h-screen max-w-5xl flex-col gap-6 p-8" role="status" aria-label="正在加载页面">
    <Skeleton className="h-8 w-36" />
    <Skeleton className="h-56 w-full" />
    <span className="sr-only">正在加载页面</span>
  </div>
}

function MissingPage() {
  return <main className="mx-auto flex min-h-screen max-w-xl flex-col justify-center gap-4 px-6">
    <p className="text-muted-foreground">404</p>
    <h1 className="text-2xl font-semibold">这个页面不存在</h1>
    <p className="text-muted-foreground">可以回到首页，或进入工作台继续管理资料。</p>
    <div className="flex gap-3"><Button asChild><Link to="/portal">进入工作台</Link></Button><Button variant="outline" asChild><Link to="/">回到首页</Link></Button></div>
  </main>
}

class RouteErrorBoundary extends Component<{ children: ReactNode; resetKey: string }, { hasError: boolean }> {
  state = { hasError: false }

  static getDerivedStateFromError() {
    return { hasError: true }
  }

  componentDidUpdate(prevProps: { resetKey: string }) {
    if (this.state.hasError && prevProps.resetKey !== this.props.resetKey) {
      this.setState({ hasError: false })
    }
  }

  componentDidCatch(error: Error, info: ErrorInfo) {
    console.error('页面渲染异常', error, info.componentStack)
  }

  render() {
    if (!this.state.hasError) return this.props.children
    return <main className="mx-auto flex min-h-screen max-w-xl flex-col justify-center gap-4 px-6">
      <Alert variant="destructive">
        <AlertTitle>页面暂时无法显示</AlertTitle>
        <AlertDescription>发生了未预期的界面异常。可以刷新当前页面，或回到工作台继续操作。</AlertDescription>
      </Alert>
      <div className="flex flex-wrap gap-3">
        <Button type="button" onClick={() => window.location.reload()}>刷新页面</Button>
        <Button variant="outline" asChild><Link to="/portal" onClick={() => {
          if (this.props.resetKey === '/portal') this.setState({ hasError: false })
        }}>返回工作台</Link></Button>
      </div>
    </main>
  }
}

function RoutedErrorBoundary({ children }: { children: ReactNode }) {
  const { pathname, search, hash } = useLocation()
  return <RouteErrorBoundary resetKey={`${pathname}${search}${hash}`}>{children}</RouteErrorBoundary>
}

export function App() {
  return <AppearanceProvider><BrowserRouter>
    <RoutePosition />
    <RoutedErrorBoundary>
      <Suspense fallback={<LoadingPage />}>
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/login" element={<AuthPage />} />
          <Route path="/register" element={<AuthPage />} />
          <Route path="/portal" element={<PortalLayout />}>
            <Route index element={<OverviewPage />} />
            <Route path="assets" element={<AssetLibraryPage />} />
            <Route path="sources" element={<SourcesPage />} />
            <Route path="acquisition" element={<AcquisitionPage />} />
            <Route path="quality" element={<QualityPage />} />
            <Route path="knowledge" element={<KnowledgePage />} />
            <Route path="curator" element={<CuratorPage />} />
            <Route path="operations" element={<PlannedModulePage />} />
          </Route>
          <Route path="*" element={<MissingPage />} />
        </Routes>
      </Suspense>
    </RoutedErrorBoundary>
  </BrowserRouter></AppearanceProvider>
}
