import { ArrowRight, ArrowUpRight } from 'lucide-react'
import { IconInnerShadowTop } from '@tabler/icons-react'

import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from '@/components/ui/card'
import { Separator } from '@/components/ui/separator'

const modules = [
  { name: '来源与订阅', description: '管理数据来源、使用许可与订阅计划。', status: '已有来源管理' },
  { name: '获取与更新', description: '按计划发现修订、获取增量，保留每次更新。', status: '后续建设' },
  { name: '加工与质量', description: '解析原料、定位问题，核对后决定发布或隔离。', status: '已有基础检查' },
  { name: '资产、版本与权限', description: '保存原件与固定版本，按许可获取可用数据。', status: '已有基础能力' },
  { name: '知识与数据服务', description: '检索带引用的文档，查询表格，筛选数据集。', status: '后续建设' },
  { name: 'Curator', description: '理解取数需求，为你和其他 Agent 查找数据、安排补采。', status: '后续建设' },
  { name: '运行保障', description: '跟踪任务失败、数据停更和资源使用，支持恢复。', status: '后续建设' },
]

const flow = [
  { title: '获取与留存', description: '确认来源和许可，保存原件及版本。' },
  { title: '加工与核对', description: '检查内容与质量，保留问题和处理依据。' },
  { title: '发布与使用', description: '交付固定版本，让人工和 Agent 共用数据。' },
]

export function HomePage() {
  return (
    <div className="min-h-svh bg-background text-foreground">
      <a href="#main" className="sr-only rounded-md bg-background px-4 py-2 focus:not-sr-only focus:fixed focus:left-4 focus:top-4 focus:ring-2 focus:ring-ring">跳到主要内容</a>
      <header className="border-b">
        <div className="mx-auto flex min-h-16 max-w-6xl items-center justify-between gap-4 px-5 md:px-8">
          <a href="?view=home" aria-label="KEI-Curator 首页" className="flex items-center gap-2 rounded-sm font-semibold tracking-tight outline-none focus-visible:ring-2 focus-visible:ring-ring">
            <IconInnerShadowTop aria-hidden="true" className="size-5" />
            KEI-Curator
          </a>
          <nav aria-label="首页导航" className="hidden items-center gap-1 md:flex">
            <Button variant="ghost" asChild><a href="#capabilities">平台能力</a></Button>
            <Button variant="ghost" asChild><a href="#flow">数据链路</a></Button>
            <Button variant="ghost" asChild><a href="#progress">建设进度</a></Button>
          </nav>
          <Button size="sm" asChild><a href="?view=kei">进入 Portal<ArrowUpRight data-icon="inline-end" /></a></Button>
        </div>
      </header>

      <main id="main" className="mx-auto max-w-6xl px-5 md:px-8">
        <section aria-labelledby="home-title" className="grid gap-7 pb-10 pt-12 md:grid-cols-[1.25fr_1fr] md:items-end md:gap-12 md:pb-12 md:pt-20">
          <div className="flex flex-col items-start gap-5">
            <Badge variant="outline">个人数据中台</Badge>
            <h1 id="home-title" className="text-4xl leading-[1.25] font-semibold tracking-tight sm:text-5xl">把分散的数据，<br />变成可追溯的资产。</h1>
          </div>
          <div className="flex flex-col items-start gap-6">
            <p className="max-w-md text-base leading-7 text-muted-foreground">在一个地方积累文本、表格和图片，管理来源、版本与质量依据，逐步建立持续更新的数据服务，为自己和业务 Agent 提供数据。</p>
            <div className="flex flex-wrap items-center gap-3">
              <Button asChild><a href="?view=kei">进入 Portal<ArrowRight data-icon="inline-end" /></a></Button>
              <Button variant="outline" asChild><a href="#capabilities">了解平台能力</a></Button>
            </div>
          </div>
        </section>

        <section aria-labelledby="preview-title" className="pb-16 md:pb-24">
          <Card className="gap-4 overflow-hidden">
            <CardHeader>
              <div className="flex flex-wrap items-center justify-between gap-3">
                <CardTitle id="preview-title">统一数据工作台</CardTitle>
                <Badge variant="outline">界面预览</Badge>
              </div>
              <CardDescription>从 Portal 进入各业务模块，查看数据、版本与待处理事项。</CardDescription>
            </CardHeader>
            <CardContent>
              <a href="?view=kei" aria-label="打开已定版 Portal 的可交互预览" className="block overflow-hidden rounded-lg border bg-background outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2">
                <img src="./portal-preview.png" width="1440" height="1000" alt="KEI Portal 的静态界面预览：侧栏、资产摘要、图表及资产表格，所有数值为合成样例" className="block h-auto w-full" fetchPriority="high" />
              </a>
            </CardContent>
            <CardFooter className="flex-wrap justify-between gap-3">
              <p className="text-sm text-muted-foreground">资产与图表为合成样例，未连接业务服务。</p>
              <Button variant="outline" size="sm" asChild><a href="?view=kei">打开交互预览<ArrowUpRight data-icon="inline-end" /></a></Button>
            </CardFooter>
          </Card>
        </section>

        <section id="capabilities" aria-labelledby="capabilities-title" className="scroll-mt-6 pb-16 md:pb-24">
          <div className="grid gap-5 pb-8 md:grid-cols-[1fr_1.3fr] md:gap-16">
            <h2 id="capabilities-title" className="text-2xl font-semibold tracking-tight">七个模块，<br className="hidden md:block" />承接数据的完整生命周期。</h2>
            <p className="max-w-xl text-sm leading-7 text-muted-foreground">模块范围已经确定，功能按建设计划逐步接入。已有基础能力可在现有业务系统使用，后续能力以实际交付为准。</p>
          </div>
          <Separator />
          <ul className="divide-y">
            {modules.map(module => (
              <li key={module.name} className="grid items-center gap-2 py-5 md:grid-cols-[1fr_1.65fr_auto] md:gap-8">
                <h3 className="font-medium">{module.name}</h3>
                <p className="text-sm leading-6 text-muted-foreground">{module.description}</p>
                <Badge variant="outline">{module.status}</Badge>
              </li>
            ))}
          </ul>
          <Separator />
        </section>

        <section id="flow" aria-labelledby="flow-title" className="scroll-mt-6 pb-16 md:pb-24">
          <div className="flex flex-col gap-3 pb-8">
            <h2 id="flow-title" className="text-2xl font-semibold tracking-tight">每次交付，都能回到依据。</h2>
            <p className="text-sm leading-7 text-muted-foreground">从原件到可用版本保留关联；新批次不合格时，上一可用版本继续保留。</p>
          </div>
          <ol className="grid gap-8 md:grid-cols-3 md:gap-12">
            {flow.map((step, index) => (
              <li key={step.title} className="flex flex-col gap-3 border-t pt-5">
                <span className="text-sm text-muted-foreground">步骤 {index + 1}</span>
                <h3 className="font-medium">{step.title}</h3>
                <p className="text-sm leading-7 text-muted-foreground">{step.description}</p>
              </li>
            ))}
          </ol>
        </section>

        <section id="progress" aria-labelledby="progress-title" className="scroll-mt-6 pb-16 md:pb-20">
          <Separator />
          <div className="grid gap-7 py-8 md:grid-cols-[1fr_1.3fr] md:gap-16">
            <h2 id="progress-title" className="text-2xl font-semibold tracking-tight">从已有基础，<br />持续建设。</h2>
            <div className="flex flex-col gap-7">
              <div className="flex flex-col gap-2">
                <h3 className="font-medium">现在已有</h3>
                <p className="text-sm leading-7 text-muted-foreground">来源与许可管理，文本、CSV 和静态图片导入，原件与固定版本，基础检查、隔离、发布、撤回及受控下载。</p>
              </div>
              <div className="flex flex-col gap-2">
                <h3 className="font-medium">按计划继续建设</h3>
                <p className="text-sm leading-7 text-muted-foreground">文档解析与 OCR、表格和图片标注加工；官方来源、Hugging Face 与 Roboflow 的持续获取；知识与数据服务、Curator，以及部署与运行保障。</p>
              </div>
              <p className="text-sm leading-7 text-muted-foreground">当前先在本机使用。基础检查通过仍需结合来源、内容、许可与质量依据判断适用性。</p>
            </div>
          </div>
          <Separator />
        </section>
      </main>

      <footer className="mx-auto flex max-w-6xl flex-col justify-between gap-4 px-5 pb-8 text-sm text-muted-foreground md:flex-row md:px-8">
        <p>KEI-Curator</p>
        <p>首页设计预览 · 未连接业务服务</p>
        <a href="?view=kei" className="rounded-sm underline-offset-4 outline-none hover:underline focus-visible:ring-2 focus-visible:ring-ring">进入 Portal</a>
      </footer>
    </div>
  )
}
