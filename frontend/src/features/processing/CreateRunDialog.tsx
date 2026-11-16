import { useId, useState } from 'react'
import type { FormEvent } from 'react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { api } from '@/api/client'
import type { AnnotationConfig, ProcessingRequest, ProcessingRunRead, VersionRead, XlsxConfig } from '@/api/client'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import { Field, FieldDescription, FieldGroup, FieldLabel, FieldLegend, FieldSet } from '@/components/ui/field'
import { Input } from '@/components/ui/input'
import { NativeSelect, NativeSelectOption } from '@/components/ui/native-select'
import { DialogShell } from '@/features/catalog/DialogShell'
import { ReadError, refreshProcessing, useRequestKey } from './shared'

type SheetContextRow = { id: string; name: string; unit: string; period: string }
type CocoSplitRow = { id: string; name: string; annotations: string; images: string }

export function processingFormat(filename: string) {
  return /\.pdf$/i.test(filename) ? 'pdf' : /\.xlsx$/i.test(filename) ? 'xlsx' : /\.zip$/i.test(filename) ? 'zip' : null
}

export function CreateRunDialog({ version, onClose, onCreated }: { version: VersionRead; onClose: () => void; onCreated: (run: ProcessingRunRead) => void }) {
  const id = useId()
  const client = useQueryClient()
  const keyFor = useRequestKey()
  const format = processingFormat(version.original_filename)
  const [ocr, setOcr] = useState<'auto' | 'off' | 'force'>('auto')
  const [pages, setPages] = useState(10)
  const [timeout, setTimeout] = useState(format === 'pdf' ? 180 : 60)
  const [sheets, setSheets] = useState(50)
  const [cells, setCells] = useState(100000)
  const [contextRows, setContextRows] = useState<SheetContextRow[]>([])
  const [annotation, setAnnotation] = useState<'coco' | 'yolo'>('coco')
  const [splitRows, setSplitRows] = useState<CocoSplitRow[]>([{ id: 'initial', name: 'train', annotations: 'train/_annotations.coco.json', images: 'train' }])
  const [yaml, setYaml] = useState('data.yaml')
  const [images, setImages] = useState(500)
  const [annotations, setAnnotations] = useState(50000)
  const [validation, setValidation] = useState('')
  const create = useMutation({
    mutationFn: (input: ProcessingRequest) => api.createProcessing(version.id, input, keyFor({ version: version.id, input })),
    onSuccess: async run => { await refreshProcessing(client); onCreated(run) },
  })

  function updateContext(rowId: string, field: 'name' | 'unit' | 'period', value: string) {
    setContextRows(rows => rows.map(row => row.id === rowId ? { ...row, [field]: value } : row))
  }

  function updateSplit(rowId: string, field: 'name' | 'annotations' | 'images', value: string) {
    setSplitRows(rows => rows.map(row => row.id === rowId ? { ...row, [field]: value } : row))
  }

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setValidation('')
    try {
      let input: ProcessingRequest
      if (format === 'pdf') input = { processor_name: 'docling-pdf', processor_version: '2.150.0', config: { ocr_mode: ocr, max_pages: pages, timeout_seconds: timeout } }
      else if (format === 'xlsx') {
        const names = contextRows.map(row => row.name.trim())
        if (contextRows.length > 50 || names.some(name => !name)) throw new Error('请填写每条口径的工作表名称，最多 50 张工作表。')
        if (new Set(names).size !== names.length) throw new Error('工作表名称不能重复，请合并或移除重复的工作表口径。')
        const sheetContext: XlsxConfig['sheet_context'] = Object.fromEntries(contextRows.map(row => [row.name.trim(), {
          ...(row.unit.trim() ? { unit: row.unit.trim() } : {}),
          ...(row.period.trim() ? { period: row.period.trim() } : {}),
        }]))
        input = { processor_name: 'xlsx-semantic', processor_version: '3.1.5', config: { max_sheets: sheets, max_cells: cells, timeout_seconds: timeout, sheet_context: sheetContext } }
      } else if (format === 'zip') {
        const config: AnnotationConfig = { format: annotation, max_images: images, max_annotations: annotations, timeout_seconds: timeout }
        if (annotation === 'coco') {
          const names = splitRows.map(row => row.name.trim())
          if (!splitRows.length || splitRows.length > 10 || splitRows.some(row => !row.name.trim() || !row.annotations.trim() || !row.images.trim())) throw new Error('请为每个 split 填写名称、标注文件包内路径和图片包内目录，至少 1 组，最多 10 组。')
          if (new Set(names).size !== names.length) throw new Error('split 名称不能重复，请合并或移除重复的 split。')
          config.coco_splits = Object.fromEntries(splitRows.map(row => [row.name.trim(), { annotations: row.annotations.trim(), images: row.images.trim() }]))
        } else config.yolo_yaml = yaml.trim()
        input = { processor_name: 'detection-package', processor_version: '1', config }
      } else throw new Error('当前仅支持 PDF、XLSX 和标注 ZIP。')
      create.mutate(input)
    } catch (error) { setValidation(error instanceof Error ? error.message : '请检查配置。') }
  }

  return <DialogShell title="新建加工" subtitle="固定输入与配置；HTTP 请求只加入队列。" onClose={onClose} busy={create.isPending} className="[&_[data-slot=native-select-wrapper]]:max-w-full">
    <Alert><AlertTitle>执行由现有本机入口启动</AlertTitle><AlertDescription>提交后不会即时解析。需由操作者使用现有加工执行入口运行该任务，再刷新任务状态。原件隔离与派生发布独立，创建加工不会解除原件隔离。</AlertDescription></Alert>
    <div className="flex flex-col gap-1 text-sm break-all"><p>固定输入：v{version.number} · {version.original_filename}</p><p className="text-muted-foreground">SHA-256：{version.content_sha256}</p><p>处理器：{format === 'pdf' ? 'docling-pdf@2.150.0' : format === 'xlsx' ? 'xlsx-semantic@3.1.5' : 'detection-package@1'}</p></div>
    <form onSubmit={submit} className="flex flex-col gap-6"><FieldGroup>
      {format === 'pdf' && <><Field><FieldLabel htmlFor={`${id}-ocr`}>OCR 模式</FieldLabel><NativeSelect id={`${id}-ocr`} value={ocr} onChange={event => setOcr(event.target.value as typeof ocr)}><NativeSelectOption value="auto">按需 OCR</NativeSelectOption><NativeSelectOption value="off">关闭 OCR</NativeSelectOption><NativeSelectOption value="force">强制 OCR</NativeSelectOption></NativeSelect></Field><Field><FieldLabel htmlFor={`${id}-pages`}>最大页数</FieldLabel><Input id={`${id}-pages`} type="number" min={1} max={20} required value={pages} onChange={event => setPages(event.target.valueAsNumber)} /><FieldDescription>超出限制会明确阻断发布，不截取前几页冒充完整结果。</FieldDescription></Field></>}
      {format === 'xlsx' && <><FieldGroup className="grid gap-4 sm:grid-cols-2"><Field><FieldLabel htmlFor={`${id}-sheets`}>最大工作表数</FieldLabel><Input id={`${id}-sheets`} type="number" min={1} max={50} required value={sheets} onChange={event => setSheets(event.target.valueAsNumber)} /></Field><Field><FieldLabel htmlFor={`${id}-cells`}>最大单元格数</FieldLabel><Input id={`${id}-cells`} type="number" min={1} max={100000} required value={cells} onChange={event => setCells(event.target.valueAsNumber)} /></Field></FieldGroup>
        <FieldSet><FieldLegend>工作表口径</FieldLegend><FieldDescription>按需添加，最多 50 张工作表。单位和期间可选；未确认的口径仍需人工核对。</FieldDescription>
          {contextRows.map((row, index) => {
            const duplicate = Boolean(row.name.trim()) && contextRows.some(other => other.id !== row.id && other.name.trim() === row.name.trim())
            return <FieldSet key={row.id}><FieldLegend variant="label">工作表口径 {index + 1}</FieldLegend><FieldGroup>
              <Field data-invalid={duplicate}><FieldLabel htmlFor={`${id}-sheet-${row.id}`}>工作表名称</FieldLabel><Input id={`${id}-sheet-${row.id}`} required value={row.name} aria-invalid={duplicate} onChange={event => updateContext(row.id, 'name', event.target.value)} />{duplicate && <FieldDescription>工作表名称不能重复。</FieldDescription>}</Field>
              <FieldGroup className="grid gap-4 sm:grid-cols-2"><Field><FieldLabel htmlFor={`${id}-unit-${row.id}`}>单位</FieldLabel><Input id={`${id}-unit-${row.id}`} maxLength={100} placeholder="例如：万元" value={row.unit} onChange={event => updateContext(row.id, 'unit', event.target.value)} /></Field><Field><FieldLabel htmlFor={`${id}-period-${row.id}`}>期间</FieldLabel><Input id={`${id}-period-${row.id}`} maxLength={200} placeholder="例如：2026 年" value={row.period} onChange={event => updateContext(row.id, 'period', event.target.value)} /></Field></FieldGroup>
              <Button type="button" variant="outline" disabled={create.isPending} onClick={() => setContextRows(rows => rows.filter(item => item.id !== row.id))}>移除此工作表</Button>
            </FieldGroup></FieldSet>
          })}
          <Button type="button" variant="outline" disabled={create.isPending || contextRows.length >= 50} onClick={() => { const row: SheetContextRow = { id: crypto.randomUUID(), name: '', unit: '', period: '' }; setContextRows(rows => rows.length < 50 ? [...rows, row] : rows) }}>添加工作表口径</Button>
        </FieldSet></>}
      {format === 'zip' && <><Field><FieldLabel htmlFor={`${id}-format`}>标注格式</FieldLabel><NativeSelect id={`${id}-format`} value={annotation} onChange={event => setAnnotation(event.target.value as typeof annotation)}><NativeSelectOption value="coco">COCO 矩形检测</NativeSelectOption><NativeSelectOption value="yolo">YOLO 矩形检测</NativeSelectOption></NativeSelect></Field>{annotation === 'coco' ? <FieldSet><FieldLegend>COCO split 配置</FieldLegend><FieldDescription>填写 ZIP 内的真实路径，最多 10 组；不会自动发现或推断 split。</FieldDescription>
        {splitRows.map((row, index) => {
          const duplicate = Boolean(row.name.trim()) && splitRows.some(other => other.id !== row.id && other.name.trim() === row.name.trim())
          return <FieldSet key={row.id}><FieldLegend variant="label">split {index + 1}</FieldLegend><FieldGroup>
            <Field data-invalid={duplicate}><FieldLabel htmlFor={`${id}-split-${row.id}`}>split 名称</FieldLabel><Input id={`${id}-split-${row.id}`} required value={row.name} aria-invalid={duplicate} onChange={event => updateSplit(row.id, 'name', event.target.value)} />{duplicate && <FieldDescription>split 名称不能重复。</FieldDescription>}</Field>
            <Field><FieldLabel htmlFor={`${id}-annotation-${row.id}`}>标注文件包内路径</FieldLabel><Input id={`${id}-annotation-${row.id}`} required maxLength={512} value={row.annotations} onChange={event => updateSplit(row.id, 'annotations', event.target.value)} /></Field>
            <Field><FieldLabel htmlFor={`${id}-image-dir-${row.id}`}>图片包内目录</FieldLabel><Input id={`${id}-image-dir-${row.id}`} required maxLength={512} value={row.images} onChange={event => updateSplit(row.id, 'images', event.target.value)} /></Field>
            <Button type="button" variant="outline" disabled={create.isPending} onClick={() => setSplitRows(rows => rows.filter(item => item.id !== row.id))}>移除此 split</Button>
          </FieldGroup></FieldSet>
        })}
        <Button type="button" variant="outline" disabled={create.isPending || splitRows.length >= 10} onClick={() => { const row: CocoSplitRow = { id: crypto.randomUUID(), name: '', annotations: '', images: '' }; setSplitRows(rows => rows.length < 10 ? [...rows, row] : rows) }}>添加 split</Button>
      </FieldSet> : <Field><FieldLabel htmlFor={`${id}-yaml`}>YOLO 包内 YAML 位置</FieldLabel><Input id={`${id}-yaml`} required maxLength={512} value={yaml} onChange={event => setYaml(event.target.value)} /><FieldDescription>仅引用包内文件，不执行 YAML download，也不读取外部路径。</FieldDescription></Field>}<FieldGroup className="grid gap-4 sm:grid-cols-2"><Field><FieldLabel htmlFor={`${id}-images`}>最大图片数</FieldLabel><Input id={`${id}-images`} type="number" min={1} max={500} required value={images} onChange={event => setImages(event.target.valueAsNumber)} /></Field><Field><FieldLabel htmlFor={`${id}-annotations`}>最大标注数</FieldLabel><Input id={`${id}-annotations`} type="number" min={1} max={50000} required value={annotations} onChange={event => setAnnotations(event.target.valueAsNumber)} /></Field></FieldGroup></>}
      <Field><FieldLabel htmlFor={`${id}-timeout`}>超时秒数</FieldLabel><Input id={`${id}-timeout`} type="number" min={1} max={format === 'pdf' ? 300 : 120} required value={timeout} onChange={event => setTimeout(event.target.valueAsNumber)} /></Field>
    </FieldGroup>
      {validation && <p role="alert" className="text-sm text-destructive">{validation}</p>}{create.isError && <ReadError error={create.error} />}
      <div className="flex flex-wrap justify-end gap-2"><Button type="button" variant="outline" disabled={create.isPending} onClick={onClose}>取消</Button><Button type="submit" disabled={create.isPending || !format}>{create.isPending ? '正在加入队列…' : '加入加工队列'}</Button></div>
    </form>
  </DialogShell>
}
