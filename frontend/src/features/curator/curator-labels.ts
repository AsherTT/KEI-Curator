import type {
  AcquisitionPhase,
  CuratorTask,
  CuratorTurn,
  InvestigationCandidate,
} from '@/api/client'

export const taskStatusLabels: Record<CuratorTask['status'], string> = {
  processing: '正在处理取数任务…',
  satisfied: '已找到符合条件的发布。',
  partial: '已找到部分符合条件的证据。',
  needs_clarification: '请补充取数条件。',
  needs_authorization: '需要确认来源准入或授权。',
  no_results: '当前没有可交付的匹配结果。',
  failed: '本轮取数失败。',
  cancelled: '已停止本轮取数。',
}

export const connectorLabels: Record<InvestigationCandidate['connector_kind'], string> = {
  official_http: '官方 HTTP',
  huggingface: 'Hugging Face',
  roboflow: 'Roboflow',
  registered: '已登记来源',
}

export const licenseStatusLabels: Record<InvestigationCandidate['license_status'], string> = {
  verified: '许可已核实',
  unverified: '许可待核实',
  blocked: '不可准入',
}

export const acquisitionPhaseLabels: Record<AcquisitionPhase, string> = {
  awaiting_admission: '待确认来源准入',
  source_admitted: '来源已准入，待提交获取',
  queued_check: '已排队检查上游',
  checking: '正在检查上游版本',
  check_failed: '上游检查失败',
  discovered: '已发现固定版本',
  acquiring: '正在受控获取原件',
  acquisition_failed: '受控获取失败',
  pending_quality_review: '原件已取回，待质量核对发布',
  quality_blocked: '质量或授权门禁阻断',
  published_deliverable: '已正式发布，可交付证据',
  cancelled: '已取消',
}

export const turnActionLabels: Record<CuratorTurn['action'], string> = {
  message: '你',
  admit: '来源准入确认',
  acquire: '受控获取提交',
  cancel: '取消任务',
}

export const needKindLabels = {
  document: '文档 / PDF',
  table: '结构化表格',
  dataset: 'COCO 标注集',
} as const

export const purposeLabels = {
  internal: '内部分析',
  external: '对外发布',
} as const

export const ACTIVE_ACQUISITION_PHASES: ReadonlySet<AcquisitionPhase> = new Set([
  'queued_check',
  'checking',
  'discovered',
  'acquiring',
])

export const CANCELLABLE_ACQUISITION_PHASES: ReadonlySet<AcquisitionPhase> = new Set([
  'source_admitted',
  'queued_check',
  'checking',
  'discovered',
  'acquiring',
  'pending_quality_review',
])

export const TERMINAL_ERROR_PHASES: ReadonlySet<AcquisitionPhase> = new Set([
  'check_failed',
  'acquisition_failed',
  'quality_blocked',
])

export function acquisitionStageIndex(phase: AcquisitionPhase): number {
  switch (phase) {
    case 'awaiting_admission':
      return 0
    case 'source_admitted':
      return 1
    case 'queued_check':
    case 'checking':
    case 'check_failed':
    case 'discovered':
    case 'acquiring':
    case 'acquisition_failed':
      return 2
    case 'pending_quality_review':
    case 'quality_blocked':
      return 3
    case 'published_deliverable':
      return 4
    case 'cancelled':
      return -1
  }
}

export function isModelTurnInFlight(task: CuratorTask | undefined): boolean {
  if (!task || task.status !== 'processing') return false
  return !task.acquisition || task.acquisition.phase === 'awaiting_admission'
}

export function turnStatusLabel(status: CuratorTurn['status']): string {
  if (status in taskStatusLabels) return taskStatusLabels[status as CuratorTask['status']]
  if (status in acquisitionPhaseLabels) return acquisitionPhaseLabels[status as AcquisitionPhase]
  return String(status)
}
