import { useId, useRef, useState } from 'react'
import type { FormEvent } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { api, type AssetRead, type SourceRead, type Subscription, type SubscriptionCreate } from '@/api/client'
import { Button } from '@/components/ui/button'
import { Field, FieldDescription, FieldGroup, FieldLabel } from '@/components/ui/field'
import { Input } from '@/components/ui/input'
import { NativeSelect, NativeSelectOption } from '@/components/ui/native-select'
import { DialogShell } from '@/features/catalog/DialogShell'
import { SourceManagerContent } from '@/features/catalog/SourceManager'
import { WorkbenchError, sourceTypes } from './shared'

const roboflowSlug = '[A-Za-z0-9](?:[A-Za-z0-9_-]{0,98}[A-Za-z0-9])?'
const roboflowOrigin = new RegExp(`^https://universe\\.roboflow\\.com/(${roboflowSlug})/(${roboflowSlug})/?$`)
const huggingfaceOrigin = /^https:\/\/huggingface\.co(?::443)?\/?$/i

function sourceKind(source: SourceRead, officialOrigins: Set<string>) {
  const origin = source.origin_url ?? ''
  if (officialOrigins.has(origin)) return 'official_http'
  if (huggingfaceOrigin.test(origin)) return 'huggingface'
  if (roboflowOrigin.test(origin)) return 'roboflow'
  return null
}

export function SubscriptionDialog({ onClose, onCreated }: { onClose: () => void; onCreated: (item: Subscription) => void }) {
  const id = useId()
  const client = useQueryClient()
  const [name, setName] = useState('')
  const [sourceId, setSourceId] = useState('')
  const [assetId, setAssetId] = useState('')
  const [newAssetName, setNewAssetName] = useState('')
  const [editingSources, setEditingSources] = useState(false)
  const [schedule, setSchedule] = useState<'daily' | 'manual'>('manual')
  const [resource, setResource] = useState('')
  const [repoId, setRepoId] = useState('')
  const [file, setFile] = useState('')
  const [revision, setRevision] = useState('main')
  const [format, setFormat] = useState<'coco' | 'yolov5'>('coco')
  const request = useRef<{ body: string; key: string } | null>(null)
  const options = useQuery({ queryKey: ['subscription-options'], queryFn: ({ signal }) => api.subscriptionOptions(signal) })
  const sources = useQuery({ queryKey: ['sources'], queryFn: api.sources })
  const assets = useQuery({
    queryKey: ['catalog', 'subscription-asset-options', sourceId],
    enabled: Boolean(sourceId),
    queryFn: async ({ signal }) => {
      const items: AssetRead[] = []
      for (let offset = 0; ; offset += 100) {
        const page = await api.catalog({ source_id: sourceId, limit: 100, offset }, signal)
        items.push(...page.items.map(item => item.asset))
        if (items.length >= page.total || !page.items.length) return items
      }
    },
  })
  const officialOrigins = new Set(options.data?.official_resources.map(item => item.origin_url))
  const eligibleSources = sources.data?.filter(source => sourceKind(source, officialOrigins) !== null) ?? []
  const source = eligibleSources.find(item => item.id === sourceId)
  const kind = source && sourceKind(source, officialOrigins)
  const official = options.data?.official_resources.filter(item => item.origin_url === source?.origin_url) ?? []
  const eligibleAssets = assets.data?.filter(asset => {
    if (kind === 'official_http') return official.some(item => item.asset_kind === asset.kind)
    if (kind === 'roboflow') return asset.kind === 'image'
    return asset.kind === 'text' || asset.kind === 'table'
  }) ?? []
  const asset = eligibleAssets.find(item => item.id === assetId)
  const creatingAsset = assetId === 'new'
  const resources = creatingAsset ? official : official.filter(item => item.asset_kind === asset?.kind)
  const rf = source?.origin_url?.match(roboflowOrigin)
  const save = useMutation({
    mutationFn: (input: SubscriptionCreate) => {
      const body = JSON.stringify(input)
      if (request.current?.body !== body) request.current = { body, key: crypto.randomUUID() }
      return api.createSubscription(input, request.current.key)
    },
    onSuccess: item => {
      client.setQueryData(['subscription', item.id], item)
      void client.invalidateQueries({ queryKey: ['subscriptions'] })
      void client.invalidateQueries({ queryKey: ['catalog'] })
      onCreated(item)
    },
  })
  const hfAssetMatches = creatingAsset || kind !== 'huggingface' ||
    asset?.kind === (/\.(csv|tsv|xlsx|xlsm|parquet)$/i.test(file.trim()) ? 'table' : 'text')
  const maySave = name.trim() && source?.approved_for_use && source.license_name?.trim()
    && (creatingAsset ? Boolean(newAssetName.trim()) : Boolean(asset)) && hfAssetMatches && (kind === 'official_http' ? resources.some(item => item.key === resource)
      : kind === 'huggingface' ? repoId.trim() && file.trim() && revision.trim() : Boolean(rf))

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!maySave || !kind || save.isPending) return
    let target: SubscriptionCreate['target']
    if (kind === 'official_http') target = { kind, resource }
    else if (kind === 'huggingface') target = { kind, repo_id: repoId.trim(), path: file.trim(), revision: revision.trim() }
    else {
      if (!rf) return
      target = { kind, workspace: rf[1], project: rf[2], format }
    }
    const destination = creatingAsset ? { new_asset_name: newAssetName.trim() } : { asset_id: assetId }
    save.mutate({ name: name.trim(), source_id: sourceId, ...destination, target, schedule, timezone: 'Asia/Shanghai' })
  }

  const problem = options.error ?? sources.error ?? assets.error
  if (editingSources) return <DialogShell title="登记或核对来源" subtitle="返回后继续填写当前订阅。" onClose={() => setEditingSources(false)} className="sm:max-w-2xl">
    <Button variant="outline" onClick={() => setEditingSources(false)}>返回当前订阅</Button>
    <SourceManagerContent />
  </DialogShell>
  return <DialogShell title="新增订阅" subtitle="选择来源和保存更新的位置，设置检查计划。" busy={save.isPending} onClose={onClose} className="sm:max-w-2xl">
    {problem && <WorkbenchError error={problem} title="暂时无法读取订阅选项" retry={() => {
      if (options.isError) void options.refetch()
      if (sources.isError) void sources.refetch()
      if (assets.isError) void assets.refetch()
    }} />}
    <form onSubmit={submit} className="flex flex-col gap-5">
      <FieldGroup>
        <Field><FieldLabel htmlFor={`${id}-name`}>订阅名称</FieldLabel><Input id={`${id}-name`} maxLength={200} required value={name} onChange={event => setName(event.target.value)} /></Field>
        <Field><FieldLabel htmlFor={`${id}-source`}>来源</FieldLabel>
          <NativeSelect id={`${id}-source`} required value={sourceId} disabled={sources.isPending || options.isPending} onChange={event => { setSourceId(event.target.value); setAssetId(''); setResource('') }}>
            <NativeSelectOption value="">选择已登记来源</NativeSelectOption>
            {eligibleSources.map(item => <NativeSelectOption key={item.id} value={item.id}>{item.name}{item.approved_for_use ? '' : ' · 许可未批准'}</NativeSelectOption>)}
          </NativeSelect>
          {kind && <FieldDescription>{sourceTypes[kind]} · {source?.license_name || '许可待核实'}</FieldDescription>}
          <FieldDescription><button type="button" className="underline" onClick={() => setEditingSources(true)}>登记或核对来源</button></FieldDescription>
          {kind === 'roboflow' && options.data?.roboflow_configured === false && <FieldDescription>可保存订阅。配置 Roboflow 凭据后才能检查和获取。</FieldDescription>}
        </Field>
        <Field><FieldLabel htmlFor={`${id}-asset`}>目标资产</FieldLabel>
          <NativeSelect id={`${id}-asset`} required value={assetId} disabled={!sourceId || assets.isPending} onChange={event => { setAssetId(event.target.value); setResource('') }}>
            <NativeSelectOption value="">选择同源资产</NativeSelectOption>
            <NativeSelectOption value="new">新建接收更新的资产</NativeSelectOption>
            {eligibleAssets.map(item => <NativeSelectOption key={item.id} value={item.id}>{item.name}</NativeSelectOption>)}
          </NativeSelect>
          {source && assets.isSuccess && !eligibleAssets.length && <FieldDescription>此来源还没有相容的资产。可选择新建，保存计划后再获取第一份数据。</FieldDescription>}
        </Field>
        {creatingAsset && <Field><FieldLabel htmlFor={`${id}-new-asset`}>新资产名称</FieldLabel><Input id={`${id}-new-asset`} required maxLength={200} value={newAssetName} onChange={event => setNewAssetName(event.target.value)} /></Field>}
        {kind === 'official_http' && <Field><FieldLabel htmlFor={`${id}-resource`}>官方资源</FieldLabel><NativeSelect id={`${id}-resource`} required value={resource} disabled={!asset && !creatingAsset} onChange={event => setResource(event.target.value)}><NativeSelectOption value="">选择固定资源</NativeSelectOption>{resources.map(item => <NativeSelectOption key={item.key} value={item.key}>{item.filename}</NativeSelectOption>)}</NativeSelect></Field>}
        {kind === 'huggingface' && <>
          <Field><FieldLabel htmlFor={`${id}-repo`}>数据集仓库</FieldLabel><Input id={`${id}-repo`} placeholder="owner/dataset" required maxLength={200} value={repoId} onChange={event => setRepoId(event.target.value)} /></Field>
          <Field><FieldLabel htmlFor={`${id}-file`}>仓库内文件</FieldLabel><Input id={`${id}-file`} placeholder="data/report.csv" required maxLength={500} value={file} onChange={event => setFile(event.target.value)} />{asset && file && !hfAssetMatches && <FieldDescription>文件类型与目标资产不相容。</FieldDescription>}</Field>
          <Field><FieldLabel htmlFor={`${id}-revision`}>分支、标签或提交</FieldLabel><Input id={`${id}-revision`} required maxLength={200} value={revision} onChange={event => setRevision(event.target.value)} /></Field>
        </>}
        {kind === 'roboflow' && <Field><FieldLabel htmlFor={`${id}-format`}>导出格式</FieldLabel><NativeSelect id={`${id}-format`} value={format} onChange={event => setFormat(event.target.value === 'yolov5' ? 'yolov5' : 'coco')}><NativeSelectOption value="coco">COCO</NativeSelectOption><NativeSelectOption value="yolov5">YOLOv5</NativeSelectOption></NativeSelect><FieldDescription>{rf?.slice(1).join(' / ')}</FieldDescription></Field>}
        <Field><FieldLabel htmlFor={`${id}-schedule`}>检查计划</FieldLabel><NativeSelect id={`${id}-schedule`} value={schedule} onChange={event => setSchedule(event.target.value === 'daily' ? 'daily' : 'manual')}><NativeSelectOption value="manual">仅手动检查</NativeSelectOption><NativeSelectOption value="daily">每日 09:00（北京时间）</NativeSelectOption></NativeSelect></Field>
      </FieldGroup>
      {save.isError && <WorkbenchError error={save.error} />}
      <div className="flex justify-end gap-2"><Button type="button" variant="outline" disabled={save.isPending} onClick={onClose}>取消</Button><Button type="submit" disabled={!maySave || save.isPending || Boolean(problem)}>{save.isPending ? '正在保存' : '保存订阅'}</Button></div>
    </form>
  </DialogShell>
}
