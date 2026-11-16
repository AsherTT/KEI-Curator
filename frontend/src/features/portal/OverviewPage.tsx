import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router'
import { api, errorMessage } from '@/api/client'
import type { CatalogItem } from '@/api/client'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import { Empty, EmptyContent, EmptyDescription, EmptyHeader, EmptyTitle } from '@/components/ui/empty'
import { Skeleton } from '@/components/ui/skeleton'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { AssetDetail } from '@/features/catalog/AssetDetail'
import { statusNames } from '@/features/catalog/format'
import { PortalImportTrend } from './PortalImportTrend'
import { PortalIcon } from './PortalIcon'

const recentFilters = { limit: 6, offset: 0 }
const isolatedFilters = { status: 'quarantined', limit: 3, offset: 0 } as const
const typeNames = { text: '文本', table: '表格', image: '图片' }
const extension = (item: CatalogItem) => item.latest_version?.original_filename.split('.').pop()?.toUpperCase().slice(0, 4) ?? typeNames[item.asset.kind]

function DateCell({ value }: { value: string }) {
  const date = new Date(value)
  return <time dateTime={value}>{new Intl.DateTimeFormat('zh-CN', { month: 'long', day: 'numeric' }).format(date)}<span className="portal-asset-meta">{new Intl.DateTimeFormat('zh-CN', { hour: '2-digit', minute: '2-digit', hour12: false }).format(date)}</span></time>
}

export function OverviewPage() {
  const catalog = useQuery({ queryKey: ['catalog', recentFilters], queryFn: ({ signal }) => api.catalog(recentFilters, signal) })
  const isolated = useQuery({ queryKey: ['catalog', isolatedFilters], queryFn: ({ signal }) => api.catalog(isolatedFilters, signal) })
  const sources = useQuery({ queryKey: ['sources'], queryFn: () => api.sources() })
  const [selected, setSelected] = useState<CatalogItem | null>(null)
  const [chartTab, setChartTab] = useState('imports')
  const current = selected ? ([...(catalog.data?.items ?? []), ...(isolated.data?.items ?? [])].find(item => item.asset.id === selected.asset.id) ?? selected) : null
  const approvedCount = sources.data?.filter(source => source.approved_for_use && Boolean(source.license_name?.trim())).length
  const facts = [
    { title: '资产总数', value: catalog.data?.total, pending: catalog.isPending, note: '文本、表格与图片 / 标注' },
    { title: '来源总数', value: sources.data?.length, pending: sources.isPending, note: sources.data ? `${sources.data.length} 个已登记来源` : '登记不等于许可获准' },
    { title: '已获准来源', value: approvedCount, pending: sources.isPending, note: '已批准且记录许可', denominator: sources.data?.length },
    { title: '最新版本已隔离', value: isolated.data?.total, pending: isolated.isPending, note: '旧的可用版本仍保留' },
  ]
  const errors = [catalog.error, isolated.error, sources.error].filter(Boolean)
  const chartDescription = chartTab === 'imports' ? `最近七日 · 当前读取 ${catalog.data?.items.length ?? 0} 份资料范围` : '持续获取接入后查看更新情况'
  return <>
    <div className="workspace-page portal-overview">
      <div className="portal-overview-heading"><h2>资料概览</h2><p>查看资产状态，接着处理待核对的资料。</p></div>
      {errors.length > 0 && <Alert variant="destructive"><AlertTitle>部分记录暂未读取</AlertTitle><AlertDescription><p>{errorMessage(errors[0])}</p><Button variant="outline" size="sm" onClick={() => { void catalog.refetch(); void sources.refetch(); void isolated.refetch() }} disabled={catalog.isFetching || sources.isFetching || isolated.isFetching}>重新读取</Button></AlertDescription></Alert>}
      <div className="portal-stat-grid">{facts.map(fact => <article className="portal-stat-card" key={fact.title}><div className="portal-stat-title">{fact.title}</div><div className="portal-stat-value">{fact.pending ? <Skeleton className="h-10 w-12" /> : fact.value ?? '—'}{fact.denominator !== undefined && <small> / {fact.denominator}</small>}</div><p className="portal-stat-note">{fact.note}</p></article>)}</div>
      <section className="portal-activity-section">
        <Tabs value={chartTab} onValueChange={setChartTab} className="portal-chart-tabs">
          <div className="portal-panel-heading"><div><h3>{chartTab === 'imports' ? '资料导入记录' : '数据更新记录'}</h3><p title={chartDescription}>{chartDescription}</p></div><TabsList className="portal-segmented" aria-label="记录类型"><TabsTrigger value="imports">导入趋势</TabsTrigger><TabsTrigger value="updates">更新记录</TabsTrigger></TabsList></div>
          <TabsContent value="imports" className="portal-chart-tab-content"><div className="portal-chart-layout"><div>{catalog.isPending ? <Skeleton className="h-40 w-full" /> : catalog.isError ? <p className="workspace-muted">资料尚未读取，暂不能绘制趋势。</p> : <PortalImportTrend items={catalog.data.items} />}</div><aside className="portal-chart-aside" aria-label="接下来处理"><h4>接下来处理</h4>{isolated.isPending ? <Skeleton className="h-32 w-full" /> : isolated.isError ? <p className="workspace-muted">隔离记录未读取成功。</p> : isolated.data.items.length ? isolated.data.items.map(item => <button key={item.asset.id} className="portal-queue-item" aria-label={`处理${item.asset.name}`} onClick={() => setSelected(item)}><span className="portal-queue-glyph">{extension(item)}</span><span><span className="portal-queue-name" title={item.asset.name}>{item.asset.name}</span><small>最新原件 · 基础检查未通过</small></span><span className="portal-queue-count">查看</span></button>) : <p className="workspace-muted">当前没有最新隔离原件。内容质量仍需核对。</p>}</aside></div><div className="portal-panel-footer"><span>仅按可见资料的导入日归组，非全量加工统计。</span><div className="portal-legend"><span><i className="portal-dot" />导入资料（份）</span><span><i className="portal-dot secondary" />当前可获取（份）</span></div></div></TabsContent>
          <TabsContent value="updates" className="portal-chart-tab-content"><div className="portal-empty-trend"><PortalIcon name="activity" /><h3>暂无更新趋势</h3><p>持续获取和任务历史尚未接入。现有资产、原件和固定版本，可在资产目录中查看。</p><Link className="portal-button" to="/portal/acquisition">查看建设范围</Link></div><div className="portal-panel-footer">持续获取仍在规划中。</div></TabsContent>
        </Tabs>
      </section>
      <section aria-labelledby="recent-assets-title"><div className="portal-table-title"><div><h3 id="recent-assets-title">资产目录</h3><p>登记记录 · {catalog.data ? `当前显示 ${catalog.data.items.length} / ${catalog.data.total} 份资料` : '正在读取资料'}</p></div><Link className="portal-button" to="/portal/assets">查看全部资产<PortalIcon name="chevron" /></Link></div>
        {catalog.isPending ? <Skeleton className="h-64 w-full" /> : catalog.isError ? <Alert variant="destructive"><AlertTitle>暂时读不到资产</AlertTitle><AlertDescription>{errorMessage(catalog.error)}</AlertDescription></Alert> : catalog.data.items.length ? <div className="portal-overview-table"><table aria-label="最近资料列表"><colgroup><col className="portal-col-name" /><col className="portal-col-type" /><col className="portal-col-state" /><col className="portal-col-version" /><col className="portal-col-source" /><col className="portal-col-date" /></colgroup><thead><tr><th>资产名称</th><th>类型</th><th>最新状态</th><th>可获取版本</th><th>来源与许可</th><th>登记 / 导入时间</th></tr></thead><tbody>{catalog.data.items.map(item => <tr key={item.asset.id}><td><button className="portal-overview-name" aria-label={`查看${item.asset.name}`} onClick={() => setSelected(item)}><span className="portal-file-tile">{extension(item)}</span><span className="portal-overview-file-copy"><span title={item.asset.name}>{item.asset.name}</span><span className="portal-asset-meta" title={item.latest_version?.original_filename}>{item.latest_version?.original_filename ?? '尚未导入文件'}</span></span></button></td><td>{typeNames[item.asset.kind]}</td><td><span className={`portal-state ${item.latest_version?.status === 'published' ? 'good' : item.latest_version?.status === 'quarantined' ? 'bad' : 'warn'}`}>{item.latest_version ? statusNames[item.latest_version.status] : '待导入'}</span></td><td>{item.deliverable_version ? `v${item.deliverable_version.number} · 可获取` : '无可用版本'}</td><td><span className="portal-source-name" title={item.source.name}>{item.source.name}</span><span className="portal-asset-meta" title={item.source.license_name ?? undefined}>{item.source.license_name || '许可待确认'}</span></td><td><DateCell value={item.latest_version?.acquired_at ?? item.asset.created_at} /></td></tr>)}</tbody></table></div> : <Empty><EmptyHeader><EmptyTitle role="heading" aria-level={2}>还没有登记资产</EmptyTitle><EmptyDescription>先登记来源与许可，再导入资料。</EmptyDescription></EmptyHeader><EmptyContent><Link className="portal-button portal-primary" to="/portal/assets?import=1">导入第一份资料</Link></EmptyContent></Empty>}
      </section>
      {current && <AssetDetail key={current.asset.id} item={current} onClose={() => setSelected(null)} />}
    </div>
    <footer className="portal-surface-caption">来源许可、基础检查与派生质量分别核对。</footer>
  </>
}
