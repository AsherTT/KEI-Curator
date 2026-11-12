import { Badge } from '@/components/ui/badge';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Separator } from '@/components/ui/separator';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { useMediaQuery } from './useMediaQuery';
import type { ReactNode } from 'react';

export const FLOW_STEPS = [
  { title: '登记来源', description: '先确认出处与使用许可' },
  { title: '保存版本', description: '原件和每次导入分别保留' },
  { title: '查看检查结果', description: '有问题的新版先隔离' },
  { title: '交付可用版本', description: '使用固定版本与来源说明' },
];

function Row({ name, value }: { name: string; value: string }) {
  return <div className="home-data-row"><span>{name}</span><strong>{value}</strong></div>;
}

function Preview({ title, badge, subtitle, children }: { title: string; badge: string; subtitle: string; children: ReactNode }) {
  return <>
    <div className="home-preview-heading"><h3>{title}</h3><Badge variant="outline">{badge}</Badge></div>
    <Separator />
    <p className="home-preview-subtitle">{subtitle}</p>
    {children}
  </>;
}

const CONTENTS = [
  <Preview key="source" title="行业研究摘录" badge="来源示例" subtitle="先记录出处和许可，再导入资料。">
    <Row name="来源" value="演示来源 A" /><Row name="资料类型" value="文本" /><Row name="许可状态" value="已核对 · 示例" />
    <details className="home-demo-details"><summary>展开来源说明</summary><p>该条为合成样例。正式资料需要保存原始链接、许可类型和核对记录；公开可下载不代表允许任意使用。</p></details>
  </Preview>,
  <Preview key="version" title="保存每一次导入" badge="版本示例" subtitle="保留原件，新的导入不会覆盖历史版本。">
    <div className="home-version-tile"><div><strong>v1 · 原始导入</strong><small>原件与来源记录保留</small></div><Badge variant="outline">历史版本</Badge></div>
    <div className="home-version-tile" data-current="true"><div><strong>v2 · 本次导入</strong><small>独立保存，等待检查</small></div><Badge variant="secondary">当前查看</Badge></div>
    <Alert role="note" className="mt-5"><AlertDescription>这里演示版本关系，不会写入真实资料库。</AlertDescription></Alert>
  </Preview>,
  <Preview key="quality" title="新版本需要先核对" badge="检查示例" subtitle="发现问题时先隔离，旧的可用版本继续保留。">
    <Row name="v3 · 新导入" value="已隔离" /><Row name="示例问题" value="缺少一列必要字段" /><Row name="v2 · 旧版本" value="仍可使用" />
    <details className="home-demo-details"><summary>查看问题与处理方式</summary><p>补齐缺失字段后重新导入，再查看新的检查结果。自动规则只能检查其覆盖的内容，不能代替来源与内容核对。</p></details>
  </Preview>,
  <Preview key="delivery" title="交付选定的版本" badge="交付示例" subtitle="知道拿到的是哪份资料、来自哪里，以及哪一版。">
    <Row name="资料" value="行业研究摘录" /><Row name="交付版本" value="v2 · 可用示例" /><Row name="随附说明" value="来源、许可与检查结果" />
    <Alert role="note" className="mt-5"><AlertDescription>后续 Agent 与人工操作复用相同的版本和许可规则，不能绕过发布门禁。</AlertDescription></Alert>
  </Preview>,
];

export function FlowSteps({ step, onSelect }: { step: number; onSelect: (step: number) => void }) {
  const mobile = useMediaQuery('(max-width: 760px)');
  return <section id="data-path" className="home-flow-track" aria-labelledby="flow-title">
    <Tabs value={String(step)} onValueChange={(value) => onSelect(Number(value))}
      orientation={mobile ? 'horizontal' : 'vertical'} className="home-flow-pin">
      <div className="home-flow-copy">
        <p className="home-section-label">看看一份资料怎么处理</p>
        <h2 id="flow-title">从导入到交付，<br />每一步都可以查看。</h2>
        <p className="home-section-description">滚动浏览，或点选一个步骤查看右侧示例。</p>
        <TabsList variant="line" aria-label="数据处理过程" className="home-flow-steps h-auto w-full items-stretch justify-start gap-1 p-0">
          {FLOW_STEPS.map((item, index) => <TabsTrigger key={item.title} value={String(index)}
            className="home-flow-step h-auto justify-start whitespace-normal py-3" data-step={index}>
            <span className="home-flow-number">0{index + 1}</span><span className="home-flow-label"><strong>{item.title}</strong><small>{item.description}</small></span>
          </TabsTrigger>)}
        </TabsList>
      </div>
      <div className="home-flow-panel" data-step={step}>{CONTENTS.map((content, index) => <TabsContent
        key={index} value={String(index)} forceMount hidden={step !== index} className="m-0">{content}</TabsContent>)}</div>
    </Tabs>
  </section>;
}
