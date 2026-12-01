import { useId, useRef, useState } from 'react';
import type { FormEvent } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { api, ApiError, errorMessage } from '../../api/client';
import type { AssetRead, VersionRead } from '../../api/client';
import { DialogShell } from './DialogShell';
import { formatBytes, statusNames } from './format';
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Field, FieldDescription, FieldGroup, FieldLabel, FieldSet } from '@/components/ui/field';
import { Input } from '@/components/ui/input';
import { NativeSelect, NativeSelectOption } from '@/components/ui/native-select';

type Props = { onClose: () => void; onImported: (asset: AssetRead) => void; asset?: AssetRead };
type UploadInput = { file: File; sourceId: string; name: string; kind: AssetRead['kind']; upstream: string; publishedAt: string };
type Attempt = { assetId: string; file: File; upstream: string; publishedAt: string; key: string };
const maxBytes = 10 * 1024 * 1024;
const accepts: Record<AssetRead['kind'], string> = {
  text: '.txt,.md,text/plain,text/markdown', table: '.csv,text/csv', image: '.png,.jpg,.jpeg,image/png,image/jpeg',
};

export function ImportDialog({ onClose, onImported, asset }: Props) {
  const fieldId = useId();
  const queryClient = useQueryClient();
  const sources = useQuery({ queryKey: ['sources'], queryFn: () => api.sources() });
  const createdRef = useRef<AssetRead | null>(null);
  const attemptRef = useRef<Attempt | null>(null);
  const [created, setCreated] = useState<AssetRead | null>(null);
  const [sourceId, setSourceId] = useState('');
  const [name, setName] = useState('');
  const [kind, setKind] = useState<AssetRead['kind']>(asset?.kind ?? 'text');
  const [file, setFile] = useState<File | null>(null);
  const [upstream, setUpstream] = useState('');
  const [publishedAt, setPublishedAt] = useState('');
  const [validation, setValidation] = useState('');
  const [creationUncertain, setCreationUncertain] = useState(false);
  const existingAsset = asset ?? created;

  const upload = useMutation({
    mutationKey: ['import'],
    mutationFn: async (input: UploadInput): Promise<{ asset: AssetRead; version: VersionRead }> => {
      let target = asset ?? createdRef.current;
      if (!target) {
        try {
          target = await api.createAsset({ source_id: input.sourceId, name: input.name, kind: input.kind });
        } catch (error) {
          const rejected = error instanceof ApiError && [400, 401, 403, 404, 409, 413, 415, 422].includes(error.status);
          if (!rejected) {
            setCreationUncertain(true);
            void queryClient.invalidateQueries({ queryKey: ['catalog'] });
          }
          throw error;
        }
        createdRef.current = target;
        setCreated(target);
        void queryClient.invalidateQueries({ queryKey: ['catalog'] });
      }
      const previous = attemptRef.current;
      if (!previous || previous.assetId !== target.id || previous.file !== input.file || previous.upstream !== input.upstream || previous.publishedAt !== input.publishedAt) {
        attemptRef.current = { assetId: target.id, file: input.file, upstream: input.upstream, publishedAt: input.publishedAt, key: crypto.randomUUID() };
      }
      const attempt = attemptRef.current;
      if (!attempt) throw new Error('无法建立本次导入，请重新选择文件。');
      const version = await api.importVersion(target.id, input.file, {
        ...(input.upstream ? { upstream_version: input.upstream } : {}),
        ...(input.publishedAt ? { source_published_at: input.publishedAt } : {}),
      }, attempt.key);
      return { asset: target, version };
    },
    onSuccess: async (result) => {
      await Promise.all([
        queryClient.invalidateQueries({ queryKey: ['catalog'] }),
        queryClient.invalidateQueries({ queryKey: ['versions', result.asset.id] }),
      ]);
    },
  });

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (upload.isPending || upload.isSuccess || creationUncertain) return;
    setValidation('');
    if (!file) { setValidation('请先选择要导入的文件。'); return; }
    if (file.size > maxBytes) { setValidation('文件超过 10 MiB，请选择较小的文件。'); return; }
    if (file.size === 0) { setValidation('文件为空，请检查后重新选择。'); return; }
    // 文件名须拒绝路径与控制字符，与服务端规则一致。
    // oxlint-disable-next-line no-control-regex
    if (file.name.length > 255 || /[\\/:\x00-\x1f\x7f]/.test(file.name) || ['.', '..'].includes(file.name)) { setValidation('文件名不能是路径或包含控制字符，且不能超过 255 个字符。'); return; }
    if (!existingAsset && (!sourceId || !name.trim())) { setValidation('请选择来源并填写资料名称。'); return; }
    let timestamp = '';
    if (publishedAt) {
      const parsed = new Date(publishedAt);
      if (Number.isNaN(parsed.getTime())) { setValidation('请检查来源发布时间。'); return; }
      timestamp = parsed.toISOString();
    }
    upload.mutate({ file, sourceId, name: name.trim(), kind, upstream: upstream.trim(), publishedAt: timestamp });
  }

  const result = upload.data;
  return (
    <DialogShell title={asset ? '导入新版本' : '导入资料'} subtitle={asset ? asset.name : '保留原件，检查后再决定是否发布。'} onClose={onClose} busy={upload.isPending}>
      {result ? (
        <section className="flex flex-col gap-4">
          <h3 className="text-lg font-semibold">已导入 v{result.version.number}</h3>
          <Badge variant={result.version.status === 'quarantined' ? 'destructive' : 'outline'} className="self-start">{statusNames[result.version.status]}</Badge>
          <p role="status">{result.version.status === 'quarantined' ? '文件未通过基础检查，已保留原件并隔离。请在质量报告中查看原因。' : '文件已通过基础检查，尚未发布。确认来源和内容后，可以在详情中发布。'}</p>
          <p className="text-sm text-muted-foreground">基础完整性检查不证明事实、来源或标签的语义正确。</p>
          <div className="flex flex-wrap justify-end gap-2"><Button variant="outline" type="button" onClick={onClose}>关闭</Button><Button type="button" onClick={() => onImported(result.asset)}>查看资料</Button></div>
        </section>
      ) : (
        <form className="flex flex-col gap-6" onSubmit={submit}>
          {!existingAsset ? (
            <FieldSet disabled={upload.isPending || creationUncertain}><FieldGroup>
              <Field><FieldLabel htmlFor={`${fieldId}-source`}>来源</FieldLabel><NativeSelect id={`${fieldId}-source`} required value={sourceId} onChange={event => setSourceId(event.target.value)} disabled={sources.isPending || sources.isError}>
                <NativeSelectOption value="">{sources.isPending ? '正在读取来源…' : '请选择来源'}</NativeSelectOption>{sources.data?.map(source => <NativeSelectOption key={source.id} value={source.id}>{source.name}{source.approved_for_use ? '' : '（尚未批准）'}</NativeSelectOption>)}
              </NativeSelect></Field>
              {sources.isError ? <Alert variant="destructive"><AlertDescription><p>{errorMessage(sources.error)}</p><Button type="button" variant="outline" onClick={() => void sources.refetch()} disabled={sources.isFetching}>重试读取来源</Button></AlertDescription></Alert> : null}
              {sources.data?.length === 0 ? <FieldDescription>还没有来源，请先关闭此窗口，在「来源与许可」中登记。</FieldDescription> : null}
              <Field><FieldLabel htmlFor={`${fieldId}-name`}>资料名称</FieldLabel><Input id={`${fieldId}-name`} required maxLength={200} value={name} onChange={event => setName(event.target.value)} /></Field>
              <Field><FieldLabel htmlFor={`${fieldId}-kind`}>资料类型</FieldLabel><NativeSelect id={`${fieldId}-kind`} value={kind} onChange={event => setKind(event.target.value as AssetRead['kind'])}><NativeSelectOption value="text">文本</NativeSelectOption><NativeSelectOption value="table">表格 CSV</NativeSelectOption><NativeSelectOption value="image">图片</NativeSelectOption></NativeSelect></Field>
            </FieldGroup></FieldSet>
          ) : <p className="text-sm text-muted-foreground">本次写入「{existingAsset.name}」。{created ? '资料已登记；重试会沿用这份资料。' : '原有版本会保留。'}</p>}
          <FieldSet disabled={upload.isPending || creationUncertain}><FieldGroup>
            <Field data-invalid={Boolean(validation)}><FieldLabel htmlFor={`${fieldId}-file`}>选择文件</FieldLabel><Input id={`${fieldId}-file`} type="file" required aria-invalid={Boolean(validation)} accept={accepts[existingAsset?.kind ?? kind]} onChange={event => { setFile(event.target.files?.[0] ?? null); setValidation(''); }} />{file ? <FieldDescription>{file.name}，{formatBytes(file.size)}</FieldDescription> : null}<FieldDescription>单文件不超过 10 MiB。此入口接收 UTF-8 文本、CSV、静态 PNG 和 JPEG。PDF、XLSX 和标注 ZIP 的已登记版本可在「加工与质量」中处理。</FieldDescription></Field>
            <Field><FieldLabel htmlFor={`${fieldId}-upstream`}>来源版本标识（可选）</FieldLabel><Input id={`${fieldId}-upstream`} maxLength={200} value={upstream} onChange={event => setUpstream(event.target.value)} /></Field>
            <Field><FieldLabel htmlFor={`${fieldId}-published`}>来源发布时间（可选，本地时间）</FieldLabel><Input id={`${fieldId}-published`} type="datetime-local" step="1" value={publishedAt} onChange={event => setPublishedAt(event.target.value)} /></Field>
          </FieldGroup></FieldSet>
          {validation ? <Alert variant="destructive"><AlertDescription>{validation}</AlertDescription></Alert> : null}
          {upload.isError ? <Alert variant="destructive"><AlertTitle>导入未完成</AlertTitle><AlertDescription><p>{errorMessage(upload.error)}</p><p>{creationUncertain ? '资料登记结果尚不确定，已停止重复登记。请返回资料列表刷新检查；如果已出现，请从它的详情中导入版本。' : '文件与填写内容不变时，重试会沿用同一次导入。'}</p></AlertDescription></Alert> : null}
          <div className="flex flex-wrap justify-end gap-2"><Button variant="outline" type="button" onClick={onClose} disabled={upload.isPending}>{creationUncertain ? '返回资料列表' : '取消'}</Button><Button type="submit" disabled={upload.isPending || creationUncertain || (!existingAsset && (sources.isPending || sources.isError || sources.data?.length === 0))}>{upload.isPending ? '正在导入并检查…' : upload.isError ? '重试导入' : '导入并检查'}</Button></div>
        </form>
      )}
    </DialogShell>
  );
}
