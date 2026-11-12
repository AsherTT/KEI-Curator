import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router'
import { CheckCircle2, RefreshCw } from 'lucide-react'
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
  return <div className="flex flex-col gap-4 py-4 md:gap-6 md:py-6">
    <div className="px-4 lg:px-6"><Alert>
      <AlertTitle>这里只展示基础完整性检查</AlertTitle>
      <AlertDescription>现有规则验证文件格式、编码与可读性，不证明内容事实、字段口径或标注语义正确。PDF 解析、表格口径和标注集检查将在后续加工阶段接入，尚未实现的部分在页面底部单列。</AlertDescription>
    </Alert></div>
    <div className="grid grid-cols-1 gap-4 px-4 *:data-[slot=card]:bg-gradient-to-t *:data-[slot=card]:from-primary/5 *:data-[slot=card]:to-card *:data-[slot=card]:shadow-xs lg:px-6 @xl/main:grid-cols-2 @5xl/main:grid-cols-3">
      {cards.map(card => <Card key={card.title} className="@container/card min-h-[204px]"><CardHeader>
        <CardDescription>{card.title}</CardDescription><CardTitle className="text-2xl font-semibold tabular-nums @[250px]/card:text-3xl">{card.loading ? <Skeleton className="h-9 w-16" /> : card.value === undefined ? '未读取' : <>{card.value}<span className="ml-2 text-sm font-normal text-muted-foreground">份资产</span></>}</CardTitle>
        <CardAction><Badge variant="outline">{card.value === undefined ? '待读取' : '当前记录'}</Badge></CardAction>
      </CardHeader><CardFooter className="flex-col items-start gap-1.5 text-sm"><p className="font-medium">{card.description}</p><p className="text-muted-foreground">{card.note}</p></CardFooter></Card>)}
    </div>
    {errors.length > 0 && <div className="px-4 lg:px-6"><Alert variant="destructive"><AlertTitle>部分检查结果暂未读取</AlertTitle><AlertDescription><p>{errorMessage(errors[0])}</p><Button variant="outline" size="sm" onClick={() => { void quarantined.refetch(); void ready.refetch(); void published.refetch() }} disabled={quarantined.isFetching || ready.isFetching || published.isFetching}><RefreshCw data-icon="inline-start" />重新读取</Button></AlertDescription></Alert></div>}
    <section className="flex flex-col gap-4 px-4 lg:px-6" aria-labelledby="quarantined-title">
      <div className="flex flex-wrap items-center justify-between gap-3"><div><h2 id="quarantined-title" className="text-base font-medium">被隔离的最新版本</h2><p className="mt-1 text-sm text-muted-foreground">打开资产查看具体未通过的检查项；旧的可交付版本不受影响。</p>{quarantined.data && <p className="mt-1 text-sm text-muted-foreground">这里显示前 {quarantined.data.items.length} 份，共 {quarantined.data.total} 份资产。全部记录可在资产库按隔离状态分页查看。</p>}</div><Button variant="outline" asChild><Link to="/portal/assets?status=quarantined">在资产库中筛选</Link></Button></div>
      {quarantined.isPending ? <Skeleton className="h-64 w-full" /> : quarantined.isError ? <Alert variant="destructive"><AlertTitle role="heading" aria-level={2}>暂时读不到检查结果</AlertTitle><AlertDescription><p>{errorMessage(quarantined.error)}</p><Button variant="outline" size="sm" onClick={() => void quarantined.refetch()}>重试读取</Button></AlertDescription></Alert> : quarantined.data?.items.length ? <AssetTable items={quarantined.data.items} onOpen={setSelected} /> : <Empty className="border"><EmptyHeader><EmptyMedia variant="icon"><CheckCircle2 /></EmptyMedia><EmptyTitle role="heading" aria-level={2}>当前没有最新版本被隔离</EmptyTitle><EmptyDescription>这里只统计资产的最新版本状态，不代表所有资料都已检查或没有历史隔离版本。</EmptyDescription></EmptyHeader><EmptyContent><Button variant="outline" asChild><Link to="/portal/assets?import=1">导入一份资料</Link></Button></EmptyContent></Empty>}
    </section>
    <div className="px-4 lg:px-6"><Card><CardHeader><CardTitle>尚未接入的加工检查</CardTitle><CardDescription>以下能力在后续阶段实现，当前页面不展示示例结果。</CardDescription></CardHeader><CardContent><ul className="flex list-disc flex-col gap-2 pl-5 text-sm text-muted-foreground"><li>PDF 与扫描件的解析、按需 OCR 及页/块位置定位</li><li>XLSX 字段、单位、期间与公式缓存核对</li><li>COCO / YOLO 标注集的类别、坐标与 split 检查</li><li>自动规则与人工抽检分开记录，并阻断不合格批次发布</li></ul></CardContent><CardFooter className="text-sm text-muted-foreground">这些检查接入后，本页会显示真实处理结果和问题定位，不用示例数据代替。</CardFooter></Card></div>
    {current && <AssetDetail key={current.asset.id} item={current} initialSection="quality" onClose={() => setSelected(null)} />}
  </div>
}
