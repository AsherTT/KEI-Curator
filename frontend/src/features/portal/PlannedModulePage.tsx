import { Link, useLocation } from 'react-router'
import { ArrowLeft, Construction } from 'lucide-react'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Empty, EmptyContent, EmptyDescription, EmptyHeader, EmptyMedia, EmptyTitle } from '@/components/ui/empty'

const modules: Record<string, { title: string; purpose: string; scope: string[]; existing?: string }> = {
  acquisition: { title: '获取与更新', purpose: '定期发现上游修订，获取新增文件并保留固定版本。', scope: ['官方 API、Hugging Face 和 Roboflow 来源适配', '增量发现、失败重试与补采', '许可准入、输入版本与获取记录'] },
  knowledge: { title: '知识与数据服务', purpose: '查找带来源引用的文档，查询表格并筛选数据集。', scope: ['带引用的文档检索', '结构化表格查询与图片集筛选', '固定版本的数据包交付'], existing: '现有资产库提供原件预览和受控下载；这些基础能力不等于知识检索。' },
  curator: { title: 'Curator', purpose: '理解取数需求，查找已有数据并调查缺口。', scope: ['复用平台的数据、许可与质量规则', '返回带来源、版本和使用依据的结果', '需要新增数据时建立可追踪任务'] },
  operations: { title: '运行保障', purpose: '查看失败、停更和资源使用，保留恢复依据。', scope: ['任务状态、失败记录与恢复', '运行监控及资源与成本记录', 'Docker 到 Kubernetes 的部署和恢复验收'] },
}

export function PlannedModulePage() {
  const key = useLocation().pathname.split('/').filter(Boolean).at(-1) ?? ''
  const module = modules[key]
  if (!module) return <Empty><EmptyHeader><EmptyTitle role="heading" aria-level={2}>没有这个模块</EmptyTitle></EmptyHeader><EmptyContent><Button asChild><Link to="/portal">返回工作台</Link></Button></EmptyContent></Empty>
  return <div className="flex flex-col gap-6 p-4 lg:p-6">
    <Empty className="min-h-60 border"><EmptyHeader><EmptyMedia variant="icon"><Construction /></EmptyMedia><EmptyTitle role="heading" aria-level={2}>{module.title}正在规划</EmptyTitle><EmptyDescription>{module.purpose}当前没有接入相应业务服务。</EmptyDescription></EmptyHeader><EmptyContent><Button variant="outline" asChild><Link to="/portal/assets">查看已有资产能力</Link></Button></EmptyContent></Empty>
    {module.existing && <Alert><AlertTitle>当前已有的部分</AlertTitle><AlertDescription>{module.existing}</AlertDescription></Alert>}
    <Card><CardHeader><CardTitle>建设范围</CardTitle><CardDescription>模块入口已确定，具体能力按阶段实现和验收。</CardDescription></CardHeader><CardContent><ul className="flex list-disc flex-col gap-3 pl-5 text-sm">{module.scope.map(item => <li key={item}>{item}</li>)}</ul></CardContent></Card>
    <Button variant="ghost" asChild className="self-start"><Link to="/portal"><ArrowLeft data-icon="inline-start" />返回工作台</Link></Button>
  </div>
}
