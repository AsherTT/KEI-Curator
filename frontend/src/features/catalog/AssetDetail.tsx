import { useEffect, useId, useState } from 'react';
import type { FormEvent } from 'react';
import { useIsMutating, useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import Papa from 'papaparse';
import { DeliverySummary } from './DeliverySummary';
import { api, errorMessage } from '../../api/client';
import type { CatalogItem, SourceRead, VersionRead } from '../../api/client';
import { DialogShell } from './DialogShell';
import { AssetInspector } from './AssetInspector';
import { ImportDialog } from './ImportDialog';
import { PublicationHistory } from './PublicationHistory';
import { formatBytes, formatDate, statusNames } from './format';
import { readTextPreview, TEXT_PREVIEW_BYTES } from './text-preview';
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Empty, EmptyContent, EmptyDescription, EmptyHeader, EmptyTitle } from '@/components/ui/empty';
import { Field, FieldDescription, FieldGroup, FieldLabel } from '@/components/ui/field';
import { NativeSelect, NativeSelectOption } from '@/components/ui/native-select';
import { Separator } from '@/components/ui/separator';
import { Table, TableBody, TableCaption, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Textarea } from '@/components/ui/textarea';

type Props = { item: CatalogItem; onClose: () => void; initialSection?: Section; initialVersionId?: string; presentation?: 'dialog' | 'inspector' };
type Section = 'preview' | 'versions' | 'quality';

function VersionState({ version }: { version: VersionRead }) {
  return <Badge variant={version.status === 'quarantined' ? 'destructive' : 'outline'}>{statusNames[version.status]}</Badge>;
}

function VersionPreview({ version }: { version: VersionRead }) {
  const [requested, setRequested] = useState(false);
  const [text, setText] = useState<string | null>(null);
  const [csv, setCsv] = useState<string[][] | null>(null);
  const [imageUrl, setImageUrl] = useState<string | null>(null);
  const [readError, setReadError] = useState('');
  const isImage = ['image/png', 'image/jpeg'].includes(version.media_type);
  const isText = version.media_type.startsWith('text/');
  const isCsv = version.media_type === 'text/csv';
  const preview = useQuery({
    queryKey: ['preview', version.id],
    queryFn: ({ signal }) => api.preview(version, signal),
    enabled: requested && version.download_allowed && (isImage || isText),
    retry: false,
    gcTime: 0,
    staleTime: Infinity,
  });

  useEffect(() => {
    if (!preview.data || !version.download_allowed) return;
    let active = true;
    let objectUrl: string | null = null;
    if (isImage) {
      objectUrl = URL.createObjectURL(preview.data);
      setImageUrl(objectUrl);
    } else if (isText) {
      void (isCsv ? preview.data.text() : readTextPreview(preview.data)).then((value) => {
        if (!active) return;
        if (isCsv) setCsv(Papa.parse<string[]>(value, { preview: 52, delimiter: ',', skipEmptyLines: true }).data);
        else setText(value);
      }).catch(() => {
        if (active) setReadError('无法读取文本预览，请尝试下载原文件。');
      });
    }
    return () => {
      active = false;
      if (objectUrl) URL.revokeObjectURL(objectUrl);
    };
  }, [preview.data, isImage, isText, isCsv, version.download_allowed]);

  if (!version.download_allowed) {
    return <Empty className="border"><EmptyHeader><EmptyTitle role="heading" aria-level={3}>这个版本暂不能预览</EmptyTitle><EmptyDescription>仅允许获取的已发布版本可以预览。请先核对质量、发布状态和来源许可。</EmptyDescription></EmptyHeader></Empty>;
  }
  if (!isImage && !isText) return <p className="text-sm text-muted-foreground">这个文件格式暂不支持预览，可以获取原文件。</p>;
  return (
    <div className="flex min-w-0 flex-col gap-4">
      {!requested ? <Empty className="border"><EmptyHeader><EmptyTitle role="heading" aria-level={3}>{version.original_filename}</EmptyTitle><EmptyDescription>{formatBytes(version.byte_size)}，点击后读取并核验文件。</EmptyDescription></EmptyHeader><EmptyContent><Button variant="outline" type="button" onClick={() => setRequested(true)}>预览这个版本</Button></EmptyContent></Empty> : null}
      {preview.isFetching ? <p role="status" className="text-sm text-muted-foreground">正在读取并核验预览…</p> : null}
      {preview.isError ? <Alert variant="destructive"><AlertDescription><p>{errorMessage(preview.error)}</p><Button type="button" variant="outline" onClick={() => void preview.refetch()} disabled={preview.isFetching}>重试预览</Button></AlertDescription></Alert> : null}
      {readError ? <Alert variant="destructive"><AlertDescription>{readError}</AlertDescription></Alert> : null}
      {imageUrl && !preview.isError ? <img className="detail-image max-h-96 max-w-full self-center rounded-md border object-contain" src={imageUrl} alt={`${version.original_filename} 的内容预览`} /> : null}
      {text !== null && !preview.isError ? <pre className="text-preview max-h-96 overflow-auto rounded-md border bg-muted/30 p-4 font-mono text-sm break-words whitespace-pre-wrap">{text}</pre> : null}
      {csv && !preview.isError ? <div className="csv-preview max-h-96 overflow-auto rounded-md border"><Table><TableCaption>{version.original_filename} 内容预览</TableCaption><TableHeader><TableRow>{csv[0]?.slice(0, 24).map((cell, index) => <TableHead className="whitespace-pre-wrap" scope="col" key={index}>{cell.slice(0, 2000)}</TableHead>)}</TableRow></TableHeader><TableBody>{csv.slice(1, 51).map((row, index) => <TableRow key={index}>{row.slice(0, 24).map((cell, column) => <TableCell className="max-w-80 break-words whitespace-pre-wrap" key={column}>{cell.slice(0, 2000)}{cell.length > 2000 ? '…' : ''}</TableCell>)}</TableRow>)}</TableBody></Table></div> : null}
      {csv ? <p className="text-sm text-muted-foreground">最多展示前 50 行、24 列，每格 2000 字符；完整内容请获取原文件。</p> : null}
      {text !== null && version.byte_size > TEXT_PREVIEW_BYTES ? <p className="text-sm text-muted-foreground">仅预览前 64 KiB；获取原文件可查看完整内容。</p> : null}
      {preview.data ? <p className="text-sm text-muted-foreground">预览 v{version.number}。文件已通过内容哈希核验。</p> : null}
    </div>
  );
}

function VersionActions({ version, source }: { version: VersionRead; source: SourceRead }) {
  const reasonId = useId();
  const queryClient = useQueryClient();
  const [reason, setReason] = useState('');
  const [message, setMessage] = useState('');
  const sourceAllowed = source.approved_for_use && Boolean(source.license_name?.trim());
  const invalidate = async () => {
    await Promise.all([
      queryClient.invalidateQueries({ queryKey: ['catalog'] }),
      queryClient.invalidateQueries({ queryKey: ['versions', version.asset_id] }),
      queryClient.invalidateQueries({ queryKey: ['publication-history', version.id] }),
    ]);
  };
  const publish = useMutation({
    mutationKey: ['version-action', version.asset_id, 'publish'],
    mutationFn: () => api.publish(version.id),
    onSuccess: async () => { setMessage(`v${version.number} 已发布。`); await invalidate(); },
  });
  const withdraw = useMutation({
    mutationKey: ['version-action', version.asset_id, 'withdraw'],
    mutationFn: () => api.withdraw(version.id, reason.trim()),
    onSuccess: async () => { setMessage(`v${version.number} 已撤回，不能再次发布。`); setReason(''); await invalidate(); },
  });
  const download = useMutation({
    mutationKey: ['version-action', version.asset_id, 'download'],
    mutationFn: () => api.download(version),
    onSuccess: () => setMessage(`v${version.number} 已核验并交给浏览器保存。`),
  });
  const busy = publish.isPending || withdraw.isPending || download.isPending;
  const operationError = publish.error ?? withdraw.error ?? download.error;

  function clearFeedback() {
    setMessage('');
    publish.reset(); withdraw.reset(); download.reset();
  }

  function withdrawVersion(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (busy || !reason.trim()) return;
    clearFeedback();
    withdraw.mutate();
  }

  return (
    <section className="flex flex-col gap-4" aria-label={`v${version.number} 的操作`}>
      {version.status === 'quarantined' ? <Alert><AlertDescription>基础检查失败，当前版本已隔离。修正文件后请导入新版本。</AlertDescription></Alert> : null}
      {version.status === 'withdrawn' ? <Alert><AlertDescription>该版本已撤回。需要再次发布时，请登记新的导入版本。</AlertDescription></Alert> : null}
      {!sourceAllowed ? <Alert><AlertDescription>来源尚未批准或许可不明确，发布、预览和获取受到限制。可以在「来源与许可」中核对。</AlertDescription></Alert> : null}
      {operationError ? <Alert variant="destructive"><AlertDescription>上次操作未完成：{errorMessage(operationError)}</AlertDescription></Alert> : null}
      {message ? <Alert role="status"><AlertDescription>{message}</AlertDescription></Alert> : null}
      <p className="text-sm text-muted-foreground">每次操作都以服务器核对的最新许可与版本状态为准。</p>
      <div className="flex flex-wrap justify-end gap-2">
        {version.status === 'ready' ? <Button type="button" disabled={busy || !sourceAllowed} onClick={() => { clearFeedback(); publish.mutate(); }}>{publish.isPending ? '正在发布…' : `发布 v${version.number}`}</Button> : null}
        <Button variant="outline" type="button" disabled={busy || !version.download_allowed || !sourceAllowed} onClick={() => { clearFeedback(); download.mutate(); }}>{download.isPending ? '正在核验文件…' : `获取 v${version.number}`}</Button>
      </div>
      {version.status === 'published' ? <details><summary className="cursor-pointer text-sm">撤回这个版本</summary><form className="pt-4" onSubmit={withdrawVersion}><FieldGroup><Field><FieldLabel htmlFor={reasonId}>撤回原因</FieldLabel><Textarea id={reasonId} required maxLength={2000} rows={3} value={reason} onChange={event => setReason(event.target.value)} disabled={busy} /><FieldDescription>撤回后，这个版本将停止预览与获取，不能重新发布。</FieldDescription></Field><Button variant="destructive" type="submit" className="self-end" disabled={busy || !reason.trim()}>{withdraw.isPending ? '正在撤回…' : `确认撤回 v${version.number}`}</Button></FieldGroup></form></details> : null}
    </section>
  );
}

export function AssetDetail({ item, onClose, initialSection = 'preview', initialVersionId, presentation = 'dialog' }: Props) {
  const versionSelectId = useId();
  const queryClient = useQueryClient();
  const versions = useQuery({ queryKey: ['versions', item.asset.id], queryFn: () => api.versions(item.asset.id) });
  const sources = useQuery({ queryKey: ['sources'], queryFn: () => api.sources() });
  const busy = useIsMutating({ mutationKey: ['version-action', item.asset.id] }) > 0;
  const [section, setSection] = useState<Section>(initialSection);
  const [selectedId, setSelectedId] = useState<string | null>(initialVersionId ?? null);
  const [importOpen, setImportOpen] = useState(false);
  const list = [...(versions.data ?? [])].sort((a, b) => b.number - a.number);
  const selected = selectedId ? list.find((version) => version.id === selectedId) : list[0];
  const source = sources.data?.find((candidate) => candidate.id === item.asset.source_id) ?? item.source;
  const sourceAllowed = source.approved_for_use && Boolean(source.license_name?.trim());
  const deliverable = sourceAllowed ? list.find((version) => version.download_allowed) : undefined;
  const refreshing = versions.isFetching || sources.isFetching;
  const refresh = () => Promise.all([
    versions.refetch(),
    sources.refetch(),
    queryClient.invalidateQueries({ queryKey: ['catalog'] }),
    queryClient.invalidateQueries({ queryKey: ['publication-history'] }),
  ]);

  const Container = presentation === 'inspector' ? AssetInspector : DialogShell;
  return (
    <Container title={item.asset.name} subtitle={<><span>{source.name}</span><span>{item.asset.kind === 'table' ? '表格' : item.asset.kind === 'image' ? '图片' : '文本'}</span></>} onClose={onClose} busy={busy}>
      <div className="flex flex-wrap items-center gap-3 text-sm">
        <p>最新原件：{list[0] ? `v${list[0].number}（${statusNames[list[0].status]}）` : versions.isPending ? '正在读取…' : '尚未导入'}</p>
        <p>可获取原件：{versions.isError || sources.isError ? '暂时无法核实' : deliverable ? `v${deliverable.number}` : versions.isPending ? '正在读取…' : '暂无'}</p>
        {item.derived_delivery && sourceAllowed && <DeliverySummary item={{ ...item, source, deliverable_version: null }} />}
        <Button variant="outline" size="sm" type="button" onClick={() => setImportOpen(true)} disabled={busy}>导入新版本</Button>
        <Button variant="ghost" size="sm" type="button" onClick={() => void refresh()} disabled={busy || refreshing}>{refreshing ? '正在刷新…' : '刷新资料状态'}</Button>
      </div>
      <p className="text-sm text-muted-foreground">在其它页面或接口更新了许可与版本？刷新后查看最新状态。</p>
      {versions.isPending ? <p role="status">正在读取版本…</p> : null}
      {versions.isError ? <Alert variant="destructive"><AlertDescription><p>{errorMessage(versions.error)}</p><Button variant="outline" type="button" onClick={() => void versions.refetch()} disabled={versions.isFetching}>重试读取版本</Button></AlertDescription></Alert> : null}
      {versions.isSuccess && list.length > 0 && selectedId && !selected ? <Alert><AlertDescription><p>此资产没有指定的版本。</p><Button type="button" size="sm" variant="outline" onClick={() => setSelectedId(null)}>查看最新版本</Button></AlertDescription></Alert> : null}
      {!versions.isPending && !versions.isError && list.length === 0 ? <Empty className="border"><EmptyHeader><EmptyTitle role="heading" aria-level={3}>还没有导入版本</EmptyTitle><EmptyDescription>导入文件后，这里会显示原件、质量检查和版本记录。</EmptyDescription></EmptyHeader><EmptyContent><Button type="button" onClick={() => setImportOpen(true)}>导入第一个版本</Button></EmptyContent></Empty> : null}
      {selected ? <>
        <div className="flex flex-wrap items-end justify-between gap-3"><Field className="w-auto min-w-52"><FieldLabel htmlFor={versionSelectId}>当前查看版本</FieldLabel><NativeSelect id={versionSelectId} value={selected.id} disabled={busy} onChange={event => setSelectedId(event.target.value)}>{list.map(version => <NativeSelectOption key={version.id} value={version.id}>v{version.number}，{statusNames[version.status]}{version.download_allowed ? '，可获取' : ''}</NativeSelectOption>)}</NativeSelect></Field><VersionState version={selected} /></div>
        <Tabs value={section} onValueChange={value => setSection(value as Section)}>
          <TabsList aria-label="资料详情内容"><TabsTrigger value="preview">内容</TabsTrigger><TabsTrigger value="versions">版本</TabsTrigger><TabsTrigger value="quality">质量</TabsTrigger></TabsList>
          <TabsContent value="preview" className="pt-3"><section aria-label="文件预览">{sourceAllowed ? <VersionPreview key={`${selected.id}:${selected.download_allowed}`} version={selected} /> : <Empty className="border"><EmptyHeader><EmptyTitle role="heading" aria-level={3}>来源暂未获准使用</EmptyTitle><EmptyDescription>请先在「来源与许可」中核对许可并批准使用，再预览资料。</EmptyDescription></EmptyHeader></Empty>}</section></TabsContent>
          <TabsContent value="versions" className="pt-3"><section className="flex flex-col gap-3" aria-label="版本记录">{list.map(version => <Button variant="outline" className="h-auto justify-between gap-4 py-4 text-left whitespace-normal" key={version.id} type="button" aria-pressed={version.id === selected.id} onClick={() => { setSelectedId(version.id); setSection('preview'); }} disabled={busy}><span className="flex min-w-0 flex-col gap-1"><span className="break-all">v{version.number} {version.original_filename}</span><span className="text-xs text-muted-foreground">{formatDate(version.acquired_at)} 导入，{formatBytes(version.byte_size)}</span><span className="text-xs text-muted-foreground">{version.download_allowed ? '当前允许获取' : '当前不允许获取'}{version.upstream_version ? `，来源版本 ${version.upstream_version}` : ''}</span></span><VersionState version={version} /></Button>)}</section><PublicationHistory key={selected.id} versionId={selected.id} number={selected.number} /></TabsContent>
          <TabsContent value="quality" className="pt-3"><section className="flex flex-col gap-4" aria-label="基础质量报告"><h3 className="text-base font-semibold">{selected.quality.passed ? '通过基础完整性检查' : '基础完整性检查未通过'}</h3><p className="text-sm text-muted-foreground">{selected.quality.scope}</p><p className="text-sm text-muted-foreground">检查规则：{selected.quality.rule_version}</p>{selected.quality.checks.map((check, index) => <Alert key={`${check.code}-${index}`} variant={check.passed ? 'default' : 'destructive'}><AlertTitle><Badge variant="outline" aria-label={check.passed ? '通过' : '未通过'}>{check.passed ? '通过' : '未通过'}</Badge> {check.code}</AlertTitle><AlertDescription>{check.detail}</AlertDescription></Alert>)}</section></TabsContent>
        </Tabs>
        <Separator />
        <dl className="grid gap-4 text-sm sm:grid-cols-2 [&_dt]:mb-1 [&_dt]:text-muted-foreground [&_dd]:break-all"><div><dt>文件名</dt><dd>{selected.original_filename}</dd></div><div><dt>文件大小</dt><dd>{formatBytes(selected.byte_size)}</dd></div><div><dt>来源发布时间</dt><dd>{formatDate(selected.source_published_at)}</dd></div><div><dt>内容 SHA-256</dt><dd className="hash-value font-mono">{selected.content_sha256}</dd></div></dl>
        <VersionActions key={selected.id} version={selected} source={source} />
      </> : null}
      <Separator />
      <details><summary className="cursor-pointer text-sm">来源与许可</summary><dl className="mt-4 grid gap-4 text-sm sm:grid-cols-2 [&_dt]:mb-1 [&_dt]:text-muted-foreground [&_dd]:break-all"><div><dt>来源</dt><dd>{source.name}</dd></div><div><dt>许可</dt><dd>{source.license_name || '尚未记录'}</dd></div><div><dt>使用状态</dt><dd>{source.approved_for_use ? '已批准使用' : '尚未批准使用'}</dd></div><div><dt>用途与限制</dt><dd>{source.usage_notes || '尚未记录'}</dd></div>{source.origin_url ? <div><dt>来源网址</dt><dd><a className="underline underline-offset-4" href={source.origin_url} target="_blank" rel="noreferrer">{source.origin_url}</a></dd></div> : null}</dl></details>
      {sources.isError ? <Alert variant="destructive"><AlertDescription><p>来源状态暂未刷新，显示最近记录；具体操作仍由服务器核对。</p><Button variant="outline" type="button" onClick={() => void refresh()} disabled={busy || refreshing}>重试刷新来源</Button></AlertDescription></Alert> : null}
      {importOpen ? <ImportDialog asset={item.asset} onClose={() => setImportOpen(false)} onImported={() => { setImportOpen(false); setSelectedId(null); setSection('quality'); }} /> : null}
    </Container>
  );
}
