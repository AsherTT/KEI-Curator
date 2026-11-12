import type { CSSProperties } from 'react'
import { AppSidebar } from '@/components/kei/app-sidebar'
import { ChartAreaInteractive } from '@/components/kei/chart-area-interactive'
import { DataTable } from '@/components/kei/data-table'
import { SectionCards } from '@/components/kei/section-cards'
import { SiteHeader } from '@/components/kei/site-header'
import { SidebarInset, SidebarProvider } from '@/components/ui/sidebar'
import data from '@/components/kei/data.json'

// Same block composition and dimensions as the original; only content differs.
export function KeiDashboard() {
  return <SidebarProvider style={{
    '--sidebar-width': 'calc(var(--spacing) * 72)',
    '--header-height': 'calc(var(--spacing) * 12)',
  } as CSSProperties}>
    <AppSidebar variant="inset" />
    <SidebarInset>
      <SiteHeader />
      <div className="flex flex-1 flex-col">
        <div className="@container/main flex flex-1 flex-col gap-2">
          <div className="flex flex-col gap-4 py-4 md:gap-6 md:py-6">
            <SectionCards />
            <div className="px-4 lg:px-6"><ChartAreaInteractive /></div>
            <DataTable data={data} />
          </div>
        </div>
      </div>
    </SidebarInset>
  </SidebarProvider>
}
