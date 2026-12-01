import { useId, useState } from 'react';
import type { FormEvent } from 'react';
import { useIsMutating, useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { api, ApiError, errorMessage } from '../../api/client';
import type { SourceApproval, SourceInput, SourceRead } from '../../api/client';
import { DialogShell } from './DialogShell';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Checkbox } from '@/components/ui/checkbox';
import { Empty, EmptyDescription, EmptyHeader, EmptyTitle } from '@/components/ui/empty';
import { Field, FieldDescription, FieldGroup, FieldLabel, FieldSet } from '@/components/ui/field';
import { Input } from '@/components/ui/input';
import { Textarea } from '@/components/ui/textarea';

type Props = { onClose: () => void };

function SourceEditor({ source }: { source: SourceRead }) {
  const fieldId = useId();
  const queryClient = useQueryClient();
  const [license, setLicense] = useState(source.license_name ?? '');
  const [notes, setNotes] = useState(source.usage_notes ?? '');
  const [approved, setApproved] = useState(source.approved_for_use);
  const [message, setMessage] = useState('');
  const save = useMutation({
    mutationKey: ['sources', 'approval', source.id],
    mutationFn: (input: SourceApproval) => api.updateApproval(source.id, input),
    onSuccess: async () => {
      setMessage('来源许可与使用状态已保存。');
      await Promise.all([
        queryClient.invalidateQueries({ queryKey: ['sources'] }),
        queryClient.invalidateQueries({ queryKey: ['catalog'] }),
        queryClient.invalidateQueries({ queryKey: ['versions'] }),
        queryClient.invalidateQueries({ queryKey: ['subscriptions'] }),
        queryClient.invalidateQueries({ queryKey: ['subscription'] }),
        queryClient.invalidateQueries({ queryKey: ['derived-releases'] }),
      ]);
    },
  });

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (save.isPending) return;
    setMessage('');
    save.mutate({ approved_for_use: approved, license_name: license.trim() || null, usage_notes: notes.trim() || null });
  }

  return (
    <Card role="article">
      <CardHeader><div className="flex flex-wrap items-center justify-between gap-3"><CardTitle role="heading" aria-level={3}>{source.name}</CardTitle><Badge variant="outline">{source.approved_for_use ? '允许使用' : '尚未批准'}</Badge></div><CardDescription>当前许可：{source.license_name || '未记录'}</CardDescription>{source.origin_url ? <a className="text-sm underline underline-offset-4" href={source.origin_url} target="_blank" rel="noreferrer">查看来源网站</a> : <p className="text-sm text-muted-foreground">未记录来源网址</p>}</CardHeader>
      <CardContent><form className="flex flex-col gap-5" onSubmit={submit}>
        <FieldSet disabled={save.isPending}><FieldGroup>
          <Field><FieldLabel htmlFor={`${fieldId}-license`}>许可名称</FieldLabel><Input id={`${fieldId}-license`} maxLength={200} value={license} onChange={event => setLicense(event.target.value)} required={approved} /></Field>
          <Field><FieldLabel htmlFor={`${fieldId}-notes`}>用途与限制</FieldLabel><Textarea id={`${fieldId}-notes`} maxLength={2000} rows={3} value={notes} onChange={event => setNotes(event.target.value)} /></Field>
          <Field orientation="horizontal"><Checkbox id={`${fieldId}-approval`} checked={approved} onCheckedChange={value => setApproved(value === true)} /><FieldLabel htmlFor={`${fieldId}-approval`}>允许该来源的资料发布和获取</FieldLabel></Field>
        </FieldGroup></FieldSet>
        <FieldDescription>请按真实许可确认用途。撤销后，该来源的已发布版本也将停止获取。</FieldDescription>
        {save.isError ? <Alert variant="destructive"><AlertDescription>{errorMessage(save.error)}</AlertDescription></Alert> : null}
        {message ? <Alert role="status"><AlertDescription>{message}</AlertDescription></Alert> : null}
        <Button variant="outline" type="submit" className="self-end" disabled={save.isPending}>{save.isPending ? '正在保存…' : '保存许可与使用状态'}</Button>
      </form></CardContent>
    </Card>
  );
}

export function SourceManagerContent() {
  const fieldId = useId();
  const queryClient = useQueryClient();
  const sources = useQuery({ queryKey: ['sources'], queryFn: () => api.sources() });
  const [name, setName] = useState('');
  const [origin, setOrigin] = useState('');
  const [license, setLicense] = useState('');
  const [notes, setNotes] = useState('');
  const [approved, setApproved] = useState(false);
  const [message, setMessage] = useState('');
  const [validation, setValidation] = useState('');
  const [creationUncertain, setCreationUncertain] = useState(false);
  const create = useMutation({
    mutationKey: ['sources', 'create'],
    mutationFn: (input: SourceInput) => api.createSource(input),
    onError: (error) => {
      if (!(error instanceof ApiError && [400, 401, 403, 404, 409, 413, 415, 422].includes(error.status))) {
        setCreationUncertain(true);
        void queryClient.invalidateQueries({ queryKey: ['sources'] });
      }
    },
    onSuccess: async (source) => {
      setName(''); setOrigin(''); setLicense(''); setNotes(''); setApproved(false);
      setMessage(`已登记来源「${source.name}」。`);
      await queryClient.invalidateQueries({ queryKey: ['sources'] });
    },
  });

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (create.isPending || creationUncertain) return;
    setMessage(''); setValidation('');
    if (!name.trim()) { setValidation('请填写来源名称。'); return; }
    if (approved && !license.trim()) { setValidation('批准使用前，请填写许可名称。'); return; }
    if (origin.trim()) {
      try {
        const url = new URL(origin.trim());
        if (!['http:', 'https:'].includes(url.protocol)) throw new Error();
      } catch { setValidation('来源网址需要以 http:// 或 https:// 开头。'); return; }
    }
    create.mutate({ name: name.trim(), origin_url: origin.trim() || null, license_name: license.trim() || null, usage_notes: notes.trim() || null, approved_for_use: approved });
  }

  return (
    <div className="flex flex-col gap-8">
      <section className="flex flex-col gap-5">
        <h3 className="text-lg font-semibold">登记来源</h3>
        <form className="flex flex-col gap-5" onSubmit={submit}>
          <FieldSet disabled={create.isPending || creationUncertain}><FieldGroup>
            <FieldGroup className="grid gap-5 sm:grid-cols-2">
              <Field data-invalid={Boolean(validation)}><FieldLabel htmlFor={`${fieldId}-name`}>来源名称</FieldLabel><Input id={`${fieldId}-name`} required aria-invalid={Boolean(validation)} maxLength={200} autoComplete="off" value={name} onChange={event => setName(event.target.value)} /></Field>
              <Field><FieldLabel htmlFor={`${fieldId}-url`}>来源网址（可选）</FieldLabel><Input id={`${fieldId}-url`} type="url" value={origin} onChange={event => setOrigin(event.target.value)} /></Field>
            </FieldGroup>
            <Field><FieldLabel htmlFor={`${fieldId}-license`}>许可名称{approved ? '' : '（可选）'}</FieldLabel><Input id={`${fieldId}-license`} required={approved} maxLength={200} value={license} onChange={event => setLicense(event.target.value)} /></Field>
            <Field><FieldLabel htmlFor={`${fieldId}-notes`}>用途与限制（可选）</FieldLabel><Textarea id={`${fieldId}-notes`} rows={3} maxLength={2000} value={notes} onChange={event => setNotes(event.target.value)} /></Field>
            <Field orientation="horizontal"><Checkbox id={`${fieldId}-approval`} checked={approved} onCheckedChange={value => setApproved(value === true)} /><FieldLabel htmlFor={`${fieldId}-approval`}>已核对许可，允许用于发布和获取</FieldLabel></Field>
          </FieldGroup></FieldSet>
          {validation ? <Alert variant="destructive"><AlertDescription>{validation}</AlertDescription></Alert> : null}
          {create.isError ? <Alert variant="destructive"><AlertDescription>{errorMessage(create.error)}</AlertDescription></Alert> : null}
          {creationUncertain ? <FieldDescription>登记结果暂不确定，已停止重复登记。请核对下方来源列表；需要重新登记时，先关闭窗口再打开。</FieldDescription> : null}
          {message ? <Alert role="status"><AlertDescription>{message}</AlertDescription></Alert> : null}
          <Button type="submit" className="self-end" disabled={create.isPending || creationUncertain}>{create.isPending ? '正在登记…' : '登记来源'}</Button>
        </form>
      </section>
      <section className="flex flex-col gap-5" aria-label="已登记来源">
        <h3 className="text-lg font-semibold">已登记来源</h3>
        {sources.isPending ? <p role="status">正在读取来源…</p> : null}
        {sources.isError ? <Alert variant="destructive"><AlertDescription><p>{errorMessage(sources.error)}</p><Button variant="outline" type="button" onClick={() => void sources.refetch()} disabled={sources.isFetching}>重试读取</Button></AlertDescription></Alert> : null}
        {sources.data?.length === 0 ? <Empty className="border"><EmptyHeader><EmptyTitle role="heading" aria-level={3}>还没有来源</EmptyTitle><EmptyDescription>登记后就可以导入资料。</EmptyDescription></EmptyHeader></Empty> : null}
        <div className="flex flex-col gap-4">{sources.data?.map(source => <SourceEditor key={source.id} source={source} />)}</div>
      </section>
    </div>
  );
}

export function SourceManager({ onClose }: Props) {
  const busy = useIsMutating({ mutationKey: ['sources'] }) > 0;
  return <DialogShell title="来源与许可" subtitle="登记资料从哪里来，以及允许怎样使用。" onClose={onClose} busy={busy}><SourceManagerContent /></DialogShell>;
}
