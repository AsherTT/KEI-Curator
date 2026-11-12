import { lazy, StrictMode, Suspense } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'

const OriginalDashboard = lazy(() => import('./OriginalDashboard').then(module => ({ default: module.OriginalDashboard })))
const KeiDashboard = lazy(() => import('./KeiDashboard').then(module => ({ default: module.KeiDashboard })))
const HomePage = lazy(() => import('./HomePage').then(module => ({ default: module.HomePage })))
const Toaster = lazy(() => import('./components/ui/sonner').then(module => ({ default: module.Toaster })))

const view = new URLSearchParams(location.search).get('view')
document.title = view === 'home' ? 'KEI-Curator · 数据中台' : view === 'kei' ? 'KEI-Curator · Portal 预览' : 'shadcn dashboard-01 · 官方原样'
createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <Suspense fallback={<p role="status" className="p-6 text-sm text-muted-foreground">正在打开页面…</p>}>
      {view === 'home' ? <HomePage /> : <>{view === 'kei' ? <KeiDashboard /> : <OriginalDashboard />}<Toaster /></>}
    </Suspense>
  </StrictMode>,
)
