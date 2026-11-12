import { useEffect, useState } from 'react'
import type { LucideIcon } from 'lucide-react'
import {
  Activity, ArrowDownToLine, ArrowRight, BookOpen, Boxes, Check, ChevronRight,
  CircleCheck, CircleDashed, Database, FileText, FolderOpen, Image, Info,
  LayoutDashboard, Link, ListChecks, Plus, Search, ShieldAlert, Sparkles, Table2,
} from 'lucide-react'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from '@/components/ui/card'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/components/ui/dialog'
import { Empty, EmptyContent, EmptyDescription, EmptyHeader, EmptyMedia, EmptyTitle } from '@/components/ui/empty'
import { Field, FieldDescription, FieldGroup, FieldLabel } from '@/components/ui/field'
import { Input } from '@/components/ui/input'
import { InputGroup, InputGroupAddon, InputGroupInput } from '@/components/ui/input-group'
import { Select, SelectContent, SelectGroup, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Separator } from '@/components/ui/separator'
import { Sheet, SheetContent, SheetDescription, SheetFooter, SheetHeader, SheetTitle } from '@/components/ui/sheet'
import {
  Sidebar, SidebarContent, SidebarFooter, SidebarGroup, SidebarGroupContent,
  SidebarGroupLabel, SidebarHeader, SidebarInset, SidebarMenu, SidebarMenuBadge,
  SidebarMenuButton, SidebarMenuItem, SidebarProvider, SidebarTrigger, useSidebar,
} from '@/components/ui/sidebar'
import { Table, TableBody, TableCaption, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { ToggleGroup, ToggleGroupItem } from '@/components/ui/toggle-group'
import { TooltipProvider } from '@/components/ui/tooltip'

type NavigationItem = { id: string; label: string; icon: LucideIcon; planned?: boolean }
const navigation: { label: string; items: NavigationItem[] }[] = [
  { label: '工作空间', items: [
    { id: 'overview', label: '工作台', icon: LayoutDashboard },
    { id: 'assets', label: '资产库', icon: FolderOpen },
    { id: 'sources', label: '来源与订阅', icon: Link },
  ] },
  { label: '数据生产', items: [
    { id: 'acquisition', label: '获取与持续更新', icon: ArrowDownToLine, planned: true },
    { id: 'quality', label: '加工与质量', icon: ListChecks, planned: true },
  ] },
  { label: '数据服务', items: [
    { id: 'knowledge', label: '知识与数据服务', icon: BookOpen, planned: true },
    { id: 'curator', label: 'Curator', icon: Sparkles, planned: true },
  ] },
  { label: '平台', items: [{ id: 'operations', label: '运行保障', icon: Activity, planned: true }] },
]
const allItems = navigation.flatMap(group => group.items)
const plannedCopy: Record<string, { purpose: string; content: string[] }> = {
  acquisition: { purpose: '持续获取新增与修订，让平台里的数据保持更新。', content: ['官方 API、Hugging Face 与 Roboflow 来源接入', '周期检查、版本发现、失败重试与补采', '每次获取保留来源、许可及固定上游版本'] },
  quality: { purpose: '从原件到处理结果，让每一份交付有可核查的质量依据。', content: ['PDF / OCR、XLSX 与图片标注集加工', '问题定位、处理血缘与人工抽检', '合格版本发布；失败批次隔离，保留旧可用版本'] },
  knowledge: { purpose: '把已发布的数据转成可检索、可查询和可交付的服务。', content: ['带来源引用的知识检索', '结构化表格查询与图片集筛选', '按固定版本交付数据包'] },
  curator: { purpose: '从数据需求出发，查询现有资产，识别缺口并跟踪补采。', content: ['理解用途、范围与质量要求', '复用平台来源、许可和质量门禁', '为本人及后续业务 Agent 提供取数入口'] },
  operations: { purpose: '看清任务、更新与恢复情况，保障平台持续运行。', content: ['获取与加工任务的失败记录、重试与恢复', '资源使用及新鲜度监测', '后续按 Docker → Kubernetes 部署'] },
}

type Asset = { id: string; name: string; file: string; kind: 'text' | 'table' | 'image'; source: string; version: string; status: 'published' | 'review' | 'quarantine'; note: string }
const assets: Asset[] = [
  { id: 'a1', name: '行业研究摘录', file: 'research-notes.txt', kind: 'text', source: '演示文档来源', version: 'v2', status: 'published', note: '文本内容已保存；此样例用来比较原件、版本与来源的呈现方式。' },
  { id: 'a2', name: '公开指标样表', file: 'indicators.csv', kind: 'table', source: '演示表格来源', version: 'v1', status: 'published', note: 'CSV 样例包含字段、单位与期间，数值仅用于展示表格结构。' },
  { id: 'a3', name: '图像样本集', file: 'sample.png', kind: 'image', source: '本地演示文件', version: 'v1', status: 'review', note: '静态图片样例；等待核对来源与许可，不代表已具备标注集加工。' },
  { id: 'a4', name: '产品资料节选', file: 'product-notes.txt', kind: 'text', source: '演示文档来源', version: 'v3', status: 'review', note: '新版本需要核对内容；旧可交付版本在正式平台中应保持可用。' },
  { id: 'a5', name: '字段一致性样表', file: 'fields.csv', kind: 'table', source: '演示表格来源', version: 'v2', status: 'quarantine', note: '隔离样例：字段数量不一致。示范质量问题的定位与解释。' },
  { id: 'a6', name: '图像参考样本', file: 'reference.jpg', kind: 'image', source: '本地演示文件', version: 'v1', status: 'published', note: 'JPEG 样例。基础完整性检查不代表语义或标注质量已通过。' },
]
const kinds = { text: { label: '文本', icon: FileText }, table: { label: '表格', icon: Table2 }, image: { label: '图片', icon: Image } }
const states = { published: { label: '已发布', icon: CircleCheck }, review: { label: '待核对', icon: CircleDashed }, quarantine: { label: '已隔离', icon: ShieldAlert } }
const sourceOptions = [
  { value: 'text', label: '演示文档来源' },
  { value: 'table', label: '演示表格来源' },
  { value: 'local', label: '本地演示文件' },
]

function readPage() {
  const id = location.hash.split('/')[2]
  return allItems.some(item => item.id === id) ? id : 'overview'
}

function WorkspaceSidebar({ page, onNavigate }: { page: string; onNavigate: (page: string) => void }) {
  const { setOpenMobile } = useSidebar()
  return <Sidebar collapsible="icon" variant="inset">
    <SidebarHeader>
      <SidebarMenu><SidebarMenuItem><SidebarMenuButton size="lg" onClick={() => onNavigate('overview')} tooltip="KEI-Curator 工作台">
        <div className="brand-mark"><Boxes aria-hidden="true" /></div>
        <div className="brand-copy"><strong>KEI-Curator</strong><span>我的数据工作空间</span></div>
      </SidebarMenuButton></SidebarMenuItem></SidebarMenu>
    </SidebarHeader>
    <SidebarContent>
      {navigation.map(group => <SidebarGroup key={group.label}>
        <SidebarGroupLabel>{group.label}</SidebarGroupLabel>
        <SidebarGroupContent><SidebarMenu>{group.items.map(item => <SidebarMenuItem key={item.id}>
          <SidebarMenuButton isActive={page === item.id} aria-current={page === item.id ? 'page' : undefined} tooltip={item.label} onClick={() => { onNavigate(item.id); setOpenMobile(false) }}>
            <item.icon aria-hidden="true" /><span>{item.label}</span>
          </SidebarMenuButton>
          {item.planned && <SidebarMenuBadge><span className="planning-dot" aria-label="规划中" /></SidebarMenuBadge>}
        </SidebarMenuItem>)}</SidebarMenu></SidebarGroupContent>
      </SidebarGroup>)}
    </SidebarContent>
    <SidebarFooter><SidebarMenu><SidebarMenuItem><SidebarMenuButton tooltip="本机个人空间" onClick={() => onNavigate('overview')}>
      <div className="avatar-letter">K</div><span>个人空间</span>
    </SidebarMenuButton></SidebarMenuItem></SidebarMenu><p className="sidebar-note">规划入口以圆点标记</p></SidebarFooter>
  </Sidebar>
}

function Status({ status }: { status: Asset['status'] }) {
  const { label, icon: Icon } = states[status]
  return <Badge variant={status === 'quarantine' ? 'destructive' : 'outline'}><Icon data-icon="inline-start" aria-hidden="true" />{label}</Badge>
}

function AssetDetails({ asset, onClose }: { asset: Asset | null; onClose: () => void }) {
  return <Sheet open={asset !== null} onOpenChange={open => { if (!open) onClose() }}>
    <SheetContent className="w-full sm:max-w-xl" showCloseButton={false}>
      {asset && <>
        <SheetHeader><SheetTitle>{asset.name}</SheetTitle><SheetDescription>演示资产 · 不连接真实数据</SheetDescription></SheetHeader>
        <div className="detail-body">
          <div className="detail-summary"><span>{kinds[asset.kind].label} / {asset.file}</span><Status status={asset.status} /></div>
          <Tabs defaultValue="overview"><TabsList aria-label="资产详情"><TabsTrigger value="overview">概览</TabsTrigger><TabsTrigger value="versions">版本</TabsTrigger><TabsTrigger value="quality">质量依据</TabsTrigger></TabsList>
            <TabsContent value="overview"><div className="detail-section"><p>{asset.note}</p><dl><div><dt>来源</dt><dd>{asset.source}</dd></div><div><dt>当前版本</dt><dd>{asset.version}</dd></div><div><dt>使用依据</dt><dd>演示记录；实际使用需核对来源许可。</dd></div></dl></div></TabsContent>
            <TabsContent value="versions"><div className="detail-section"><h3>{asset.version} · 当前演示版本</h3><p>原件与版本分别保留。正式平台的加工结果会指向对应输入版本和处理记录。</p><Badge variant="secondary">版本关系示意</Badge></div></TabsContent>
            <TabsContent value="quality"><div className="detail-section"><h3>{asset.status === 'quarantine' ? '字段数量不一致' : asset.status === 'review' ? '等待人工核对' : '基础完整性检查通过'}</h3><p>{asset.note}</p><p className="muted-copy">基础检查通过，不等于事实、语义或标注质量已经合格。</p></div></TabsContent>
          </Tabs>
        </div>
        <SheetFooter><Button variant="outline" onClick={onClose}>关闭详情</Button><p className="preview-note">原型只展示信息与交互，不执行发布、撤回或下载。</p></SheetFooter>
      </>}
    </SheetContent>
  </Sheet>
}

function ImportPreview({ open, onClose }: { open: boolean; onClose: () => void }) {
  return <Dialog open={open} onOpenChange={value => { if (!value) onClose() }}>
    <DialogContent>
      <DialogHeader><DialogTitle>导入资料</DialogTitle><DialogDescription>流程预览：来源与许可 → 文件 → 检查结果。本原型不读取或上传文件。</DialogDescription></DialogHeader>
      <FieldGroup>
        <Field><FieldLabel>来源</FieldLabel><Select items={sourceOptions} defaultValue="text"><SelectTrigger aria-label="选择演示来源" className="w-full"><SelectValue /></SelectTrigger><SelectContent><SelectGroup>{sourceOptions.map(source => <SelectItem key={source.value} value={source.value}>{source.label}</SelectItem>)}</SelectGroup></SelectContent></Select><FieldDescription>每份资产都保留来源及使用依据。</FieldDescription></Field>
        <Field><FieldLabel htmlFor="sample-name">资料名称</FieldLabel><Input id="sample-name" defaultValue="新的研究资料" /><FieldDescription>这是表单控件演示，关闭后不保存。</FieldDescription></Field>
        <Field data-disabled><FieldLabel>文件</FieldLabel><Input disabled placeholder="原型不读取本机文件" aria-label="原型文件选择已关闭" /></Field>
      </FieldGroup>
      <DialogFooter><Button variant="outline" onClick={onClose}>关闭预览</Button><Button disabled>导入（原型不执行）</Button></DialogFooter>
    </DialogContent>
  </Dialog>
}

function PlannedPage({ item, onNavigate }: { item: NavigationItem; onNavigate: (page: string) => void }) {
  const copy = plannedCopy[item.id]
  return <div className="planned-layout">
    <Empty><EmptyHeader><EmptyMedia variant="icon"><item.icon aria-hidden="true" /></EmptyMedia><EmptyTitle><h2>{item.label}</h2></EmptyTitle><EmptyDescription>{copy.purpose}</EmptyDescription></EmptyHeader><EmptyContent><Badge variant="secondary">规划中 · 当前不可用</Badge><Button variant="outline" onClick={() => onNavigate('assets')}>先浏览已有资产<ArrowRight data-icon="inline-end" /></Button></EmptyContent></Empty>
    <section className="planned-scope"><h2>这个模块将负责</h2><ul>{copy.content.map(text => <li key={text}><Check aria-hidden="true" /><span>{text}</span></li>)}</ul><p>这里只确认平台入口与职责，尚未接入对应业务服务。</p></section>
  </div>
}

function SourcesPage() {
  return <section className="source-section"><div className="section-heading"><div><h2>来源与许可</h2><p>登记取数依据；后续在这里管理订阅与更新周期。</p></div><Badge variant="secondary">来源登记已实现 · 订阅规划中</Badge></div>
    <div className="table-frame"><Table><TableCaption>以下为演示来源，不是已接入的真实渠道。</TableCaption><TableHeader><TableRow><TableHead>来源名称</TableHead><TableHead>获取方式</TableHead><TableHead>使用依据</TableHead><TableHead>订阅</TableHead></TableRow></TableHeader><TableBody>{sourceOptions.map(source => <TableRow key={source.value}><TableCell><span className="source-name"><Link aria-hidden="true" />{source.label}</span></TableCell><TableCell>本地导入</TableCell><TableCell>演示许可说明</TableCell><TableCell><Badge variant="outline">规划中</Badge></TableCell></TableRow>)}</TableBody></Table></div>
  </section>
}

export function App() {
  const [page, setPage] = useState(readPage)
  const [search, setSearch] = useState('')
  const [kind, setKind] = useState('all')
  const [tab, setTab] = useState('all')
  const [selected, setSelected] = useState<Asset | null>(null)
  const [importOpen, setImportOpen] = useState(false)
  useEffect(() => { const changed = () => { setPage(readPage()); setSearch(''); setKind('all'); setTab('all') }; addEventListener('hashchange', changed); return () => removeEventListener('hashchange', changed) }, [])
  const current = allItems.find(item => item.id === page) ?? allItems[0]
  function navigate(next: string) { location.hash = `/portal/${next}` }
  const filtered = assets.filter(asset => (kind === 'all' || asset.kind === kind) && (tab === 'all' || asset.status !== 'published') && `${asset.name} ${asset.file} ${asset.source}`.toLowerCase().includes(search.trim().toLowerCase()))
  return <TooltipProvider><SidebarProvider>
    <a className="skip-link" href="#workspace-main" onClick={event => { event.preventDefault(); const target = document.getElementById('workspace-main'); target?.focus(); target?.scrollIntoView({ block: 'start' }) }}>跳到工作区内容</a>
    <WorkspaceSidebar page={page} onNavigate={navigate} />
    <SidebarInset>
      <header className="workspace-header"><div className="header-location"><SidebarTrigger aria-label="切换侧栏" /><Separator orientation="vertical" className="h-4" /><span className="muted-copy">Portal</span><ChevronRight aria-hidden="true" /><span>{current.label}</span></div><Badge variant="outline">设计预览</Badge></header>
      <div id="workspace-main" className="workspace-content" tabIndex={-1}>
        <div className="page-heading"><div><p className="eyebrow">个人数据工作空间</p><h1>{current.label}</h1><p>{page === 'overview' ? '从已有资产开始，连接来源、版本与质量依据。' : page === 'assets' ? '浏览文本、表格与图片，找到可以使用的版本。' : page === 'sources' ? '让每一份资料的来源与使用依据都清楚。' : plannedCopy[page]?.purpose}</p></div>{!current.planned && <div className="page-actions"><Button variant="outline" onClick={() => navigate('sources')}><Link data-icon="inline-start" />管理来源</Button><Button onClick={() => setImportOpen(true)}><Plus data-icon="inline-start" />导入资料</Button></div>}</div>
        <div className="preview-strip"><Info aria-hidden="true" /><span>可交互设计预览 · 全部为合成示例，不连接业务数据。</span></div>
        {current.planned ? <PlannedPage item={current} onNavigate={navigate} /> : page === 'sources' ? <SourcesPage /> : <>
          {page === 'overview' && <section className="workspace-path" aria-label="数据工作路径"><span><FolderOpen />保存原件与版本</span><ArrowRight aria-hidden="true" /><span><ListChecks />核对质量与许可</span><ArrowRight aria-hidden="true" /><span><Database />获取可用数据</span></section>}
          <div className={page === 'overview' ? 'workspace-grid' : 'asset-only'}>
            <section className="asset-section" aria-labelledby="asset-heading"><div className="section-heading"><div><h2 id="asset-heading">{page === 'overview' ? '最近资产' : '全部资产'}</h2><p>每一份资料都带着来源与版本。</p></div>{page === 'overview' && <Button variant="ghost" size="sm" onClick={() => navigate('assets')}>查看全部<ArrowRight data-icon="inline-end" /></Button>}</div>
              <Tabs value={tab} onValueChange={setTab}>
                <div className="asset-toolbar"><TabsList aria-label="资产范围"><TabsTrigger value="all">全部资产</TabsTrigger><TabsTrigger value="review">需要核对</TabsTrigger></TabsList><InputGroup className="w-full sm:w-56"><InputGroupAddon><Search aria-hidden="true" /></InputGroupAddon><InputGroupInput aria-label="搜索演示资产" placeholder="搜索资产…" value={search} onChange={event => setSearch(event.target.value)} /></InputGroup></div>
                <TabsContent value={tab}>
                <div className="kind-toolbar"><ToggleGroup value={[kind]} onValueChange={values => setKind(values[0] ?? 'all')} variant="outline" size="sm" spacing={0} aria-label="资产类型"><ToggleGroupItem value="all">全部类型</ToggleGroupItem>{Object.entries(kinds).map(([value, type]) => <ToggleGroupItem key={value} value={value}><type.icon data-icon="inline-start" />{type.label}</ToggleGroupItem>)}</ToggleGroup><span>{filtered.length} 份示例</span></div>
                {filtered.length ? <div className="table-frame"><Table><TableCaption>合成样例，仅用于确认布局与交互。</TableCaption><TableHeader><TableRow><TableHead>资产名称</TableHead><TableHead>类型</TableHead><TableHead>状态</TableHead><TableHead>版本</TableHead><TableHead><span className="sr-only">查看详情</span></TableHead></TableRow></TableHeader><TableBody>{filtered.map(asset => { const Icon = kinds[asset.kind].icon; return <TableRow key={asset.id}><TableCell><div className="asset-name"><span className="file-icon"><Icon aria-hidden="true" /></span><div><button className="asset-name-button" onClick={() => setSelected(asset)}>{asset.name}</button><span>{asset.source}</span></div></div></TableCell><TableCell>{kinds[asset.kind].label}</TableCell><TableCell><Status status={asset.status} /></TableCell><TableCell><span className="version-label">{asset.version}</span></TableCell><TableCell><Button variant="ghost" size="icon-sm" aria-label={`查看${asset.name}`} onClick={() => setSelected(asset)}><ChevronRight /></Button></TableCell></TableRow> })}</TableBody></Table></div> : <Empty><EmptyHeader><EmptyMedia variant="icon"><Search /></EmptyMedia><EmptyTitle><h2>没有匹配的资产</h2></EmptyTitle><EmptyDescription>试试其他名称，或清除类型与核对筛选。</EmptyDescription></EmptyHeader><EmptyContent><Button variant="outline" onClick={() => { setSearch(''); setKind('all'); setTab('all') }}>清除筛选</Button></EmptyContent></Empty>}
                </TabsContent>
              </Tabs>
            </section>
            {page === 'overview' && <aside className="next-actions"><Card><CardHeader><CardTitle>接下来处理</CardTitle><CardDescription>样例中的三个核对入口</CardDescription></CardHeader><CardContent><div className="followup-list">{[{ asset: assets[2], text: '补充图片来源依据', icon: Link }, { asset: assets[3], text: '核对新的文本版本', icon: FileText }, { asset: assets[4], text: '查看被隔离的样表', icon: ShieldAlert }].map(item => <button key={item.asset.id} onClick={() => setSelected(item.asset)}><item.icon aria-hidden="true" /><span>{item.text}<small>{item.asset.name}</small></span><ChevronRight aria-hidden="true" /></button>)}</div></CardContent><CardFooter><p className="muted-copy">实际待办将来自质量与发布记录。</p></CardFooter></Card><section className="workspace-note"><BookOpen aria-hidden="true" /><h3>数据与知识，一处维护</h3><p>持续更新、加工、知识服务与 Curator，后续从左侧同一工作空间进入。</p><Button variant="link" onClick={() => navigate('knowledge')}>了解知识与数据服务<ArrowRight data-icon="inline-end" /></Button></section></aside>}
          </div>
        </>}
        <footer className="workspace-footer"><span>KEI-Curator</span><span>原型用于确认布局 · 实际能力按开发阶段交付</span></footer>
      </div>
    </SidebarInset>
    <AssetDetails asset={selected} onClose={() => setSelected(null)} />
    <ImportPreview open={importOpen} onClose={() => setImportOpen(false)} />
  </SidebarProvider></TooltipProvider>
}
