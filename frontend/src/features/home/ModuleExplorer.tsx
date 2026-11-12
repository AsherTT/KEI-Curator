import { useId, useState } from 'react';
import type { FormEvent, ReactNode } from 'react';
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Field, FieldError, FieldGroup, FieldLabel } from '@/components/ui/field';
import { Input } from '@/components/ui/input';
import { NativeSelect, NativeSelectOption } from '@/components/ui/native-select';
import { Separator } from '@/components/ui/separator';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { ToggleGroup, ToggleGroupItem } from '@/components/ui/toggle-group';
import { useMediaQuery } from './useMediaQuery';

const ASSETS = [
  { name: '行业研究摘录', kind: '文本', source: '演示来源A', status: '已发布', version: 'v2' },
  { name: '公开指标样表', kind: '表格', source: '演示来源B', status: '已发布', version: 'v1' },
  { name: '图像样本集', kind: '图片', source: '演示来源C', status: '待核对', version: '—' },
  { name: '产品资料节选', kind: '文本', source: '演示来源A', status: '待核对', version: 'v2' },
  { name: '字段一致性样表', kind: '表格', source: '演示来源B', status: '已隔离', version: 'v1' },
  { name: '图像参考样本', kind: '图片', source: '演示来源C', status: '已发布', version: 'v1' },
];

function Note({ children }: { children: ReactNode }) {
  return <p className="home-demo-note">{children}</p>;
}

function Record({ rows }: { rows: [string, string][] }) {
  return <dl className="home-demo-record">{rows.map(([label, value]) => <div key={label}><dt>{label}</dt><dd>{value}</dd></div>)}</dl>;
}

function Choices({ labels, label, value, onChange, testId }: {
  labels: string[]; label: string; value: string; onChange: (value: string) => void; testId?: string;
}) {
  return <ToggleGroup type="single" value={value} variant="outline" spacing={1}
    className="flex-wrap justify-start" aria-label={label} data-testid={testId}
    onValueChange={(next) => { if (next) onChange(next); }}>
    {labels.map((name) => <ToggleGroupItem key={name} value={name}>{name}</ToggleGroupItem>)}
  </ToggleGroup>;
}

function SourcePreview() {
  const id = useId();
  const [name, setName] = useState('演示来源A');
  const [license, setLicense] = useState('unchecked');
  const [error, setError] = useState(false);
  const [result, setResult] = useState('填写后可查看页面内的登记示例，不会保存记录。');
  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const trimmed = name.trim();
    if (!trimmed) { setError(true); return; }
    setError(false);
    setResult(`登记结果示例：${trimmed}；${license === 'internal' ? '内部使用依据待复核' : '许可尚未核对，不可据此发布'}。仅在本页展示，未保存。`);
  }
  return <>
    <form aria-label="来源登记示例" onSubmit={submit}>
      <FieldGroup className="home-source-fields">
        <Field data-invalid={error}>
          <FieldLabel htmlFor={`${id}-name`}>来源名称</FieldLabel>
          <Input id={`${id}-name`} value={name} maxLength={80} required data-testid="source-name"
            aria-invalid={error} aria-describedby={error ? `${id}-error` : undefined}
            onChange={(event) => { setName(event.target.value); setError(false); }} />
          {error ? <FieldError id={`${id}-error`}>请填写来源名称</FieldError> : null}
        </Field>
        <Field>
          <FieldLabel htmlFor={`${id}-license`}>使用许可</FieldLabel>
          <NativeSelect id={`${id}-license`} value={license} data-testid="source-license" className="w-full"
            onChange={(event) => setLicense(event.target.value)}>
            <NativeSelectOption value="unchecked">尚未核对</NativeSelectOption>
            <NativeSelectOption value="internal">已有内部使用依据（示例）</NativeSelectOption>
          </NativeSelect>
        </Field>
        <Field className="home-source-submit"><Button type="submit" data-testid="source-submit" className="w-fit">预览登记结果</Button></Field>
      </FieldGroup>
    </form>
    <Alert role="status" data-testid="source-result"><AlertDescription>{result}</AlertDescription></Alert>
    <details className="home-demo-details"><summary>查看许可说明</summary><Note>来源公开、能下载，不等于允许发布或再次分发。真实登记需要保留许可文本、适用范围与核对记录；这里的选项不构成许可批准。</Note></details>
    <Note>已有来源登记和许可管理基础；订阅周期与自动检查仍在规划。</Note>
  </>;
}

function AssetPreview() {
  const [kind, setKind] = useState('全部');
  const rows = ASSETS.filter((asset) => kind === '全部' || asset.kind === kind);
  return <>
    <Choices labels={['全部', '文本', '表格', '图片']} label="筛选资产类型" value={kind} onChange={setKind} testId="asset-filters" />
    <p className="home-demo-note" role="status" data-testid="asset-filter-result">{rows.length} 条合成记录；筛选只作用于本页示例。</p>
    <div className="home-demo-table" role="region" aria-label="资产表格，可横向滚动" tabIndex={0}>
      <Table aria-label="资产库示例">
        <TableHeader><TableRow>{['资料名称 / 来源', '类型', '最新状态', '可获取版本'].map((title) => <TableHead key={title}>{title}</TableHead>)}</TableRow></TableHeader>
        <TableBody data-testid="asset-rows">{rows.map((asset) => <TableRow key={asset.name}>
          <TableCell><strong>{asset.name}</strong><small>{asset.source}</small></TableCell>
          <TableCell>{asset.kind}</TableCell><TableCell>{asset.status}</TableCell><TableCell>{asset.version}</TableCell>
        </TableRow>)}</TableBody>
      </Table>
    </div>
    <Note>“字段一致性样表”的新版本被隔离，旧的 v1 仍是示例中的可获取版本。</Note>
  </>;
}

function QualityPreview() {
  const id = useId();
  const [version, setVersion] = useState('新版 v2');
  const [failure, setFailure] = useState(false);
  const newest = version === '新版 v2';
  return <>
    <Record rows={[[ '资料', '字段一致性样表' ], [ '来源', '演示来源B' ]]} />
    <Choices labels={['新版 v2', '旧可用版 v1']} label="选择质量示例版本" value={version}
      onChange={(value) => { setVersion(value); setFailure(false); }} />
    <Alert role="status" data-testid="quality-version-result">
      <AlertTitle>{newest ? '新版 v2 · 隔离示例' : '旧版 v1 · 可用示例'}</AlertTitle>
      <AlertDescription>{newest ? '示例中的基础检查未通过，不能发布这次导入。上一可用版本 v1 保留。' : '查看的是旧的固定版本；新版 v2 出现问题，不会覆盖 v1。真实获取还需检查当前许可与发布状态。'}</AlertDescription>
    </Alert>
    {newest ? <Button variant="outline" className="w-fit" aria-expanded={failure} aria-controls={`${id}-failure`}
      data-testid="quality-failure-toggle" onClick={() => setFailure(!failure)}>{failure ? '收起失败项' : '查看失败项'}</Button> : null}
    {failure && newest ? <p id={`${id}-failure`} className="home-demo-note">失败项示例：第 8 行的字段数与 CSV 表头不一致。修正文件后需作为新版本导入，不覆盖原件。</p> : null}
    <Note>这里只演示基础检查与版本保留规则。文档解析、OCR 和标注集加工尚未接入。</Note>
  </>;
}

const ACQUISITION = [
  ['发现版本', '以“公开指标样表”为例：先比较上游固定版本与已保存版本。这里不访问任何数据源。'],
  ['取得新增', '正式接入后才会按许可获取新增或修订文件，失败时记录原因并重试。本页不执行下载。'],
  ['保留快照', '每次获取保存输入版本与摘要，再交给加工和质量检查；不会直接把下载结果标为可信。'],
];

function AcquisitionPreview() {
  const [step, setStep] = useState('发现版本');
  const current = ACQUISITION.find(([title]) => title === step) ?? ACQUISITION[0];
  return <>
    <Choices labels={ACQUISITION.map(([label]) => label)} label="查看持续获取步骤" value={step} onChange={setStep} />
    <Alert role="status" data-testid="acquisition-step-result"><AlertTitle>{current[0]}</AlertTitle><AlertDescription>{current[1]}</AlertDescription></Alert>
    <Record rows={[[ '示例资料', '公开指标样表' ], [ '计划来源', '官方 API、Hugging Face、Roboflow' ], [ '当前能力', '持续获取与调度尚未实现' ]]} />
  </>;
}

const KNOWLEDGE = [
  ['文档', '行业研究摘录', '查看来源与固定版本后，返回带引用的片段。当前仅展示预置说明，没有运行检索。'],
  ['表格', '公开指标样表', '按字段、单位和期间查询；口径不明确时需要核对。当前没有连接查询服务。'],
  ['图片', '图像参考样本', '按类别与使用条件筛选固定版本图片集。当前没有执行数据集筛选。'],
];

function KnowledgePreview() {
  const [kind, setKind] = useState('文档');
  const current = KNOWLEDGE.find(([label]) => label === kind) ?? KNOWLEDGE[0];
  return <>
    <Choices labels={KNOWLEDGE.map(([label]) => label)} label="查看数据服务示例" value={kind} onChange={setKind} />
    <Alert role="status" data-testid="knowledge-result"><AlertTitle>{current[1]}</AlertTitle><AlertDescription>{current[2]}</AlertDescription></Alert>
    <Note>知识检索、结构化查询和数据集交付按后续阶段建设；资产原件预览和下载属于已有基础能力。</Note>
  </>;
}

function CuratorPreview() {
  const id = useId();
  const [shown, setShown] = useState(false);
  return <>
    <p className="home-demo-request">示例请求：找出可以使用的表格，并说明版本和来源。</p>
    <div className="home-demo-actions">
      <Button variant="outline" aria-expanded={shown} aria-controls={`${id}-answer`} data-testid="curator-request" onClick={() => setShown(true)}>查看预置回答</Button>
      <Button variant="ghost" onClick={() => setShown(false)} disabled={!shown}>收起回答</Button>
    </div>
    {shown ? <Alert id={`${id}-answer`} role="status" data-testid="curator-result"><AlertTitle>预置回答，未接入 Agent</AlertTitle><AlertDescription>
      <ul className="home-demo-results"><li>公开指标样表 · v1 · 演示来源B</li><li>字段一致性样表 · v1 · 演示来源B；新版 v2 为隔离示例</li></ul>
      <p>这些结果来自页面内固定样例，没有检索、模型推理或补采。真实 Agent 也必须复用许可与质量规则。</p>
    </AlertDescription></Alert> : null}
    <Note>Curator 的需求理解、数据调查及任务编排尚未接入。</Note>
  </>;
}

function OperationsPreview() {
  const [retried, setRetried] = useState(false);
  return <>
    <Record rows={[[ '示例任务', '公开指标样表 · 更新检查' ], [ '状态', '超时示例，非真实任务' ]]} />
    <Alert role="status" data-testid="operations-result"><AlertTitle>{retried ? '重试说明' : '失败记录示例'}</AlertTitle><AlertDescription>
      {retried ? '正式重试会保留本次失败，创建新的运行尝试，再检查结果。本页只切换说明，没有创建任务或恢复服务。' : '“公开指标样表”的上游请求超时。保留失败原因和上一可用版本，待检查后再决定是否重试。'}
    </AlertDescription></Alert>
    <Button variant="outline" className="w-fit" data-testid="operations-retry" onClick={() => setRetried(true)}>演示重试</Button>
    <Note>运行保障与部署能力逐步建设；本页没有实时监控、成本数据或生产恢复能力。</Note>
  </>;
}

const MODULES = [
  { id: 'sources', name: '来源与订阅', status: '已有来源与许可基础', description: '先确认资料来自哪里、允许怎样使用。订阅和更新周期后续接入。', Content: SourcePreview },
  { id: 'acquisition', name: '获取与更新', status: '规划', description: '从发现上游版本，到保存新增和修订，了解每一步做什么。', Content: AcquisitionPreview },
  { id: 'quality', name: '加工与质量', status: '已有基础检查；加工规划', description: '查看一份样表的新旧版本，看看失败批次怎样与可用版本分开。', Content: QualityPreview },
  { id: 'assets', name: '资产、版本与权限', status: '已有资产管理基础', description: '按资料类型找数据，查看来源、当前状态与可获取版本。', Content: AssetPreview },
  { id: 'knowledge', name: '知识与数据服务', status: '规划', description: '文档、表格和图片有不同的查询方式，结果都需要定位到来源。', Content: KnowledgePreview },
  { id: 'curator', name: 'Curator', status: '规划，未接入 Agent', description: '用一条取数需求，预览回答需要附带哪些信息。', Content: CuratorPreview },
  { id: 'operations', name: '运行保障', status: '规划', description: '让失败原因和重试过程可查，而不是只显示一个“失败”。', Content: OperationsPreview },
];

export function ModuleExplorer() {
  const [active, setActive] = useState('sources');
  const mobile = useMediaQuery('(max-width: 700px)');
  return <div className="home-module-explorer" data-testid="module-explorer" data-active-module={active}>
    <p className="home-module-notice">功能示例，未连接业务服务。所有资料、版本和操作结果均为合成演示，不会保存或运行任务。</p>
    <Tabs value={active} onValueChange={setActive} orientation={mobile ? 'horizontal' : 'vertical'} className="home-module-layout">
      <TabsList aria-label="选择平台模块" className="home-module-tabs h-auto w-full items-stretch justify-start gap-1 p-3">
        {MODULES.map((module) => <TabsTrigger key={module.id} value={module.id} className="home-module-tab h-auto shrink-0 justify-start whitespace-normal px-3 py-3" data-testid={`module-tab-${module.id}`}>{module.name}</TabsTrigger>)}
      </TabsList>
      <div className="home-module-content">{MODULES.map(({ id, name, status, description, Content }) => <TabsContent
        key={id} value={id} forceMount hidden={active !== id} className="home-module-panel" data-testid={`module-panel-${id}`}>
        <div className="home-module-heading"><h3>{name}</h3><Badge variant="outline">{status}</Badge><Note>{description}</Note></div>
        <Separator />
        <div className="home-module-body"><Content /></div>
      </TabsContent>)}</div>
    </Tabs>
  </div>;
}
