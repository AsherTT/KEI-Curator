import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router'
import { ChartNoAxesCombined, Database, RefreshCw } from 'lucide-react'
import { api, errorMessage } from '@/api/client'
import type { CatalogItem } from '@/api/client'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardAction, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from '@/components/ui/card'
import { Empty, EmptyContent, EmptyDescription, EmptyHeader, EmptyMedia, EmptyTitle } from '@/components/ui/empty'
import { Skeleton } from '@/components/ui/skeleton'
import { AssetDetail } from '@/features/catalog/AssetDetail'
import { AssetTable } from './AssetTable'

const recentFilters = { limit: 6, offset: 0 }
const isolatedFilters = { status: 'quarantined', limit: 1, offset: 0 } as const

export function OverviewPage() {
  const catalog = useQuery({ queryKey: ['catalog', recentFilters], queryFn: ({ signal }) => api.catalog(recentFilters, signal) })
  const isolated = useQuery({ queryKey: ['catalog', isolatedFilters], queryFn: ({ signal }) => api.catalog(isolatedFilters, signal) })
  const sources = useQuery({ queryKey: ['sources'], queryFn: () => api.sources() })
  const [selected, setSelected] = useState<CatalogItem | null>(null)
  const current = selected ? (catalog.data?.items.find(item => item.asset.id === selected.asset.id) ?? selected) : null
  const cards = [
    { title: '资产总数', value: catalog.data?.total, loading: catalog.isPending, description: '已登记的文本、表格与图片', note: '包含尚未导入文件的资产' },
    { title: '来源总数', value: sources.data?.length, loading: sources.isPending, description: '已登记的数据来源', note: '来源登记不等于许可获准' },
    { title: '已获准来源', value: sources.data?.filter(source => source.approved_for_use && Boolean(source.license_name?.trim())).length, loading: sources.isPending, description: '已批准并记录许可的来源', note: '每次获取仍由服务器核对' },
    { title: '最新版本已隔离', value: isolated.data?.total, loading: isolated.isPending, description: '最新导入未通过基础检查的资产', note: '旧的可用版本仍会保留' },
  ]
  const errors = [catalog.error, sources.error, isolated.error].filter(Boolean)
  return <div className="flex flex-col gap-4 py-4 md:gap-6 md:py-6">
    <div className="grid grid-cols-1 gap-4 px-4 *:data-[slot=card]:bg-gradient-to-t *:data-[slot=card]:from-primary/5 *:data-[slot=card]:to-card *:data-[slot=card]:shadow-xs lg:px-6 @xl/main:grid-cols-2 @5xl/main:grid-cols-4">
      {cards.map(card => <Card key={card.title} className="@container/card min-h-[204px]"><CardHeader>
        <CardDescription>{card.title}</CardDescription><CardTitle className="text-2xl font-semibold tabular-nums @[250px]/card:text-3xl">{card.loading ? <Skeleton className="h-9 w-16" /> : card.value ?? '未读取'}</CardTitle>
        <CardAction><Badge variant="outline">{card.value === undefined ? '待读取' : '当前记录'}</Badge></CardAction>
      </CardHeader><CardFooter className="flex-col items-start gap-1.5 text-sm"><p className="font-medium">{card.description}</p><p className="text-muted-foreground">{card.note}</p></CardFooter></Card>)}
    </div>
    {errors.length > 0 && <div className="px-4 lg:px-6"><Alert variant="destructive"><AlertTitle>部分记录暂未读取</AlertTitle><AlertDescription><p>{errorMessage(errors[0])}</p><Button variant="outline" size="sm" onClick={() => { void catalog.refetch(); void sources.refetch(); void isolated.refetch() }} disabled={catalog.isFetching || sources.isFetching || isolated.isFetching}><RefreshCw data-icon="inline-start" />重新读取</Button></AlertDescription></Alert></div>}
    <div className="px-4 lg:px-6"><Card className="@container/card @5xl/main:h-[392px]"><CardHeader><CardTitle>数据更新记录</CardTitle><CardDescription>持续获取接入后，查看每次更新与失败情况。</CardDescription></CardHeader><CardContent className="min-h-0 flex-1">
      <Empty className="h-full min-h-56 border-0 p-4 @5xl/main:min-h-0"><EmptyHeader><EmptyMedia variant="icon"><ChartNoAxesCombined /></EmptyMedia><EmptyTitle role="heading" aria-level={2}>暂无趋势统计</EmptyTitle><EmptyDescription>当前提供资产与版本管理；自动获取和任务历史尚未接入，不展示示例趋势或推测数字。</EmptyDescription></EmptyHeader><EmptyContent><Button variant="outline" asChild><Link to="/portal/acquisition">查看获取与更新的建设范围</Link></Button></EmptyContent></Empty>
    </CardContent><CardFooter className="text-sm text-muted-foreground">已有文件的原件、版本和基础检查，可在资产详情中查看。</CardFooter></Card></div>
    <section className="flex flex-col gap-4 px-4 lg:px-6" aria-labelledby="recent-assets-title">
      <div className="flex flex-wrap items-center justify-between gap-3"><h2 id="recent-assets-title" className="text-base font-medium">资产目录</h2><Button variant="outline" asChild><Link to="/portal/assets">查看全部资产</Link></Button></div>
      {catalog.isPending ? <Skeleton className="h-64 w-full" /> : catalog.isError ? <Alert variant="destructive"><AlertTitle role="heading" aria-level={2}>暂时读不到资产</AlertTitle><AlertDescription>{errorMessage(catalog.error)}</AlertDescription></Alert> : catalog.data?.items.length ? <AssetTable items={catalog.data.items} onOpen={setSelected} /> : <Empty className="border"><EmptyHeader><EmptyMedia variant="icon"><Database /></EmptyMedia><EmptyTitle role="heading" aria-level={2}>还没有登记资产</EmptyTitle><EmptyDescription>先登记来源与许可，再导入文本、CSV 或静态图片。</EmptyDescription></EmptyHeader><EmptyContent><Button asChild><Link to="/portal/assets?import=1">导入第一份资料</Link></Button></EmptyContent></Empty>}
    </section>
    {current && <AssetDetail key={current.asset.id} item={current} onClose={() => setSelected(null)} />}
  </div>
}
