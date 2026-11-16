import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router'
import { CheckCircle2, RefreshCw } from 'lucide-react'
import { api, errorMessage } from '@/api/client'
import type { CatalogItem } from '@/api/client'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Empty, EmptyContent, EmptyDescription, EmptyHeader, EmptyMedia, EmptyTitle } from '@/components/ui/empty'
import { Skeleton } from '@/components/ui/skeleton'
import { AssetDetail } from '@/features/catalog/AssetDetail'
import { ProcessingWorkspace } from '@/features/processing/ProcessingWorkspace'
import { AssetTable } from './AssetTable'

const quarantinedFilters = { status: 'quarantined', limit: 8, offset: 0 } as const
const readyFilters = { status: 'ready', limit: 1, offset: 0 } as const
const publishedFilters = { status: 'published', limit: 1, offset: 0 } as const

export function QualityPage() {
  const quarantined = useQuery({ queryKey: ['catalog', quarantinedFilters], queryFn: ({ signal }) => api.catalog(quarantinedFilters, signal) })
  const ready = useQuery({ queryKey: ['catalog', readyFilters], queryFn: ({ signal }) => api.catalog(readyFilters, signal) })
  const published = useQuery({ queryKey: ['catalog', publishedFilters], queryFn: ({ signal }) => api.catalog(publishedFilters, signal) })
  const [selected, setSelected] = useState<CatalogItem | null>(null)
  const current = selected ? (quarantined.data?.items.find(item => item.asset.id === selected.asset.id) ?? selected) : null
  const cards = [
    { title: '最新版本已隔离的资产', value: quarantined.data?.total, loading: quarantined.isPending, description: '按资产的最新版本状态计数', note: '这些版本不能发布，旧的可用版本仍然保留' },
    { title: '最新版本待发布的资产', value: ready.data?.total, loading: ready.isPending, description: '按资产的最新版本状态计数', note: '基础检查通过不等于内容正确' },
    { title: '最新版本已发布的资产', value: published.data?.total, loading: published.isPending, description: '按资产的最新版本状态计数', note: '能否获取仍取决于实时来源许可与发布状态' },
  ]
  const errors = [quarantined.error, ready.error, published.error].filter(Boolean)
  return <div className="workspace-page processing-quality-page">
    <ProcessingWorkspace />
    <details className="workspace-section processing-originals"><summary>原件状态与隔离记录 <span className="processing-inline-stats">{cards.map(card => <Badge variant="outline" key={card.title}>{card.title.replace('最新版本', '')} {card.loading ? '…' : card.value ?? '未读取'}</Badge>)}</span></summary>
    <p className="my-4 text-sm text-muted-foreground">按资产的最新版本统计。原件完整性与派生质量分别检查；原件隔离不能通过人工核对解除，合法派生可独立核对发布。</p>
    {errors.length > 0 && <div className="px-4 lg:px-6"><Alert variant="destructive"><AlertTitle>部分检查结果暂未读取</AlertTitle><AlertDescription><p>{errorMessage(errors[0])}</p><Button variant="outline" size="sm" onClick={() => { void quarantined.refetch(); void ready.refetch(); void published.refetch() }} disabled={quarantined.isFetching || ready.isFetching || published.isFetching}><RefreshCw data-icon="inline-start" />重新读取</Button></AlertDescription></Alert></div>}
    <section className="flex flex-col gap-4 px-4 lg:px-6" aria-labelledby="quarantined-title">
      <div className="flex flex-wrap items-center justify-between gap-3"><div><h2 id="quarantined-title" className="text-base font-medium">被隔离的最新版本</h2><p className="mt-1 text-sm text-muted-foreground">打开资产查看具体未通过的检查项；旧的可交付版本不受影响。</p>{quarantined.data && <p className="mt-1 text-sm text-muted-foreground">这里显示前 {quarantined.data.items.length} 份，共 {quarantined.data.total} 份资产。全部记录可在资产库按隔离状态分页查看。</p>}</div><Button variant="outline" asChild><Link to="/portal/assets?status=quarantined">在资产库中筛选</Link></Button></div>
      {quarantined.isPending ? <Skeleton className="h-64 w-full" /> : quarantined.isError ? <Alert variant="destructive"><AlertTitle role="heading" aria-level={2}>暂时读不到检查结果</AlertTitle><AlertDescription><p>{errorMessage(quarantined.error)}</p><Button variant="outline" size="sm" onClick={() => void quarantined.refetch()}>重试读取</Button></AlertDescription></Alert> : quarantined.data?.items.length ? <AssetTable items={quarantined.data.items} onOpen={setSelected} /> : <Empty className="border"><EmptyHeader><EmptyMedia variant="icon"><CheckCircle2 /></EmptyMedia><EmptyTitle role="heading" aria-level={2}>当前没有最新版本被隔离</EmptyTitle><EmptyDescription>这里只统计资产的最新版本状态，不代表所有资料都已检查或没有历史隔离版本。</EmptyDescription></EmptyHeader><EmptyContent><Button variant="outline" asChild><Link to="/portal/assets?import=1">导入一份资料</Link></Button></EmptyContent></Empty>}
    </section>
    </details>
    {current && <AssetDetail key={current.asset.id} item={current} initialSection="quality" onClose={() => setSelected(null)} />}
  </div>
}
