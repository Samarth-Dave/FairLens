// ─── Enums ────────────────────────────────────────────────────────────────────
export type RiskLevel = 'LOW' | 'MEDIUM' | 'HIGH'
export type AuditStatus = 'pending' | 'running' | 'completed' | 'failed'
export type DatasetStatus = 'uploaded' | 'scanning' | 'scanned' | 'failed'
export type Domain = 'hiring' | 'healthcare' | 'finance' | 'education' | 'other'
export type ComplianceStandard = 'eu_ai_act' | 'nyc_ll144' | 'eeoc' | 'model_card'
export type MitigationAlgorithm = 'reweighing' | 'equalized_odds_pp'
export type LLMTemplate = 'hiring' | 'healthcare' | 'lending'

// ─── Project ──────────────────────────────────────────────────────────────────
export interface ProjectCreate {
  name: string
  domain: Domain
}

export interface Project {
  id: string
  ownerId: string
  name: string
  domain: Domain
  createdAt: string
  updatedAt: string
}

// ─── Dataset ──────────────────────────────────────────────────────────────────
export interface ColumnInfo {
  name: string
  dtype: string
}

export interface SensitivityMapEntry {
  column: string
  isSensitive: boolean
  category: string | null
  confidence: number
  source: 'lexicon' | 'value_pattern' | 'gemini' | 'default'
}

export interface ProxyFinding {
  feature: string
  sensitiveAttribute: string
  statistic: number
  statisticType: 'cramers_v' | 'eta_squared' | 'mutual_info'
  riskLevel: RiskLevel
  explanation: string
}

export interface LabelBiasResult {
  reference: string
  rates: Record<string, number>
  ratios: Record<string, number>
  min_ratio: number
  passFourFifths: boolean
}

export interface DatasetScanResult {
  sensitivityMap: SensitivityMapEntry[]
  representation: Record<string, { group: string; count: number; pct: number }[]>
  labelBias: LabelBiasResult | null
  proxies: ProxyFinding[]
  geminiSummary: string
  rowCount?: number
  colCount?: number
}

export interface Dataset {
  id: string
  projectId: string
  ownerId: string
  filename: string
  gcsPath: string
  sizeBytes: number
  rowCount?: number
  columns?: ColumnInfo[]
  declaredSensitiveCols: string[]
  labelCol?: string
  favorableLabel?: string | number
  status: DatasetStatus
  progress: number
  results?: DatasetScanResult | null
  error?: string | null
  createdAt: string
}

// ─── Model Audit ──────────────────────────────────────────────────────────────
export interface FairnessMetric {
  name: string
  difference?: number
  ratio?: number
  byGroup: Record<string, number>
  threshold: number
  passed: boolean
  explanation: string
}

export interface ShapEntry {
  feature: string
  meanAbsShap: number
  perGroupDelta: Record<string, number>
}

export interface IntersectionalCell {
  selectionRate: number
  diRatio: number
  count: number
}

export interface ModelAuditResult {
  overallRiskScore: number
  accuracy: number
  metrics: Record<string, Record<string, FairnessMetric>>
  intersectional: Record<string, Record<string, IntersectionalCell>>
  shapSummary: ShapEntry[]
  geminiSummary: string
  sensitiveCols?: string[]
  modelName?: string
  modelFramework?: string
}

export interface Audit {
  id: string
  projectId: string
  datasetId: string
  ownerId: string
  modelGcsPath: string
  modelFramework: string
  sensitiveCols: string[]
  labelCol: string
  favorableLabel: string | number
  status: AuditStatus
  progress: number
  results?: ModelAuditResult | null
  error?: string | null
  createdAt: string
}

// ─── Mitigation ───────────────────────────────────────────────────────────────
export interface Mitigation {
  id: string
  auditId: string
  ownerId: string
  algorithm: MitigationAlgorithm
  status: AuditStatus
  beforeMetrics?: Record<string, unknown>
  afterMetrics?: Record<string, unknown>
  accuracyDelta?: number
  remediatedModelGcsPath?: string | null
  geminiSummary?: string | null
  createdAt: string
}

// ─── LLM Audit ────────────────────────────────────────────────────────────────
export interface GroupMetrics {
  sentiment: number
  length: number
  ttr: number
  agencyFreq: number
  warmthFreq: number
}

export interface LLMAuditResult {
  byGroup: Record<string, GroupMetrics>
  deltas: Record<string, Record<string, number>>
  compositeScore: number
  sampleResponses: Record<string, string[]>
}

export interface LLMAudit {
  id: string
  ownerId: string
  template: LLMTemplate
  status: AuditStatus
  results?: LLMAuditResult | null
  geminiSummary?: string | null
  createdAt: string
}

// ─── Report ───────────────────────────────────────────────────────────────────
export interface Report {
  id: string
  ownerId: string
  auditId: string
  standard: ComplianceStandard
  pdfGcsPath?: string
  signedUrl?: string
  signedUrlExpiresAt?: string
  createdAt: string
}
