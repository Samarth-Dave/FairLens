import { useParams, Link } from 'react-router-dom'
import { useFirestoreDoc } from '../hooks/useFirestoreDoc'
import { useMitigate, useCreateReport } from '../hooks/useAudit'
import type { Audit } from '../types'
import { Card, CardHeader } from '../components/ui/Card'
import ProgressTracker from '../components/audit/ProgressTracker'
import RiskScoreGauge from '../components/audit/RiskScoreGauge'
import MetricCard from '../components/audit/MetricCard'
import SHAPViewer from '../components/audit/SHAPViewer'
import IntersectionalHeatmap from '../components/audit/IntersectionalHeatmap'
import GeminiExplanation from '../components/gemini/GeminiExplanation'
import { Button } from '../components/ui/Button'
import { Spinner } from '../components/ui/Spinner'
import { useState } from 'react'
import { Alert } from '../components/ui/Alert'
import { BarChart2, Download, FileText, Zap } from 'lucide-react'

const COMPLIANCE_STANDARDS = [
  { value: 'eu_ai_act', label: 'EU AI Act' },
  { value: 'nyc_ll144', label: 'NYC LL144' },
  { value: 'eeoc', label: 'EEOC' },
  { value: 'model_card', label: 'Model Card' },
]

export default function ModelAuditPage() {
  const { id } = useParams<{ id: string }>()
  const { data: audit, loading } = useFirestoreDoc<Audit>(`audits/${id}`)
  const mitigate = useMitigate()
  const createReport = useCreateReport()

  const [reportStandard, setReportStandard] = useState('eu_ai_act')
  const [reportUrl, setReportUrl] = useState<string | null>(null)
  const [reportError, setReportError] = useState<string | null>(null)
  const [mitigateError, setMitigateError] = useState<string | null>(null)

  if (loading) return <div className="flex justify-center py-20"><Spinner size="lg" /></div>
  if (!audit) return <div className="text-center py-20 text-slate-400">Audit not found</div>

  const results = audit.results
  const sensitiveCol = audit.sensitiveCols[0]
  const metricsBySc = results?.metrics?.[sensitiveCol] || {}

  const handleMitigate = async (algorithm: string) => {
    setMitigateError(null)
    try {
      const result = await mitigate.mutateAsync({ auditId: id!, algorithm })
      window.location.href = `/app/audits/${id}/mitigate`
    } catch (e: any) {
      setMitigateError(e.response?.data?.detail || e.message)
    }
  }

  const handleReport = async () => {
    setReportError(null)
    try {
      const result = await createReport.mutateAsync({ auditId: id!, standard: reportStandard })
      setReportUrl(result.signedUrl)
    } catch (e: any) {
      setReportError(e.response?.data?.detail || e.message)
    }
  }

  return (
    <div className="space-y-6 max-w-5xl">
      {/* Header */}
      <div className="flex items-start justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-3">
            <BarChart2 size={22} className="text-violet-500" />
            Model Fairness Audit
          </h1>
          <p className="text-slate-500 text-sm mt-1">
            Protected attributes: {audit.sensitiveCols.join(', ')} · Label: {audit.labelCol}
          </p>
        </div>
      </div>

      {/* Progress */}
      {audit.status !== 'completed' && audit.status !== 'failed' && (
        <Card>
          <CardHeader title="Audit Progress" subtitle="Computing fairness metrics..." />
          <ProgressTracker status={audit.status} progress={audit.progress} label="Model Audit" error={audit.error} />
        </Card>
      )}

      {/* Failed */}
      {audit.status === 'failed' && (
        <Alert variant="error" title="Audit Failed">{audit.error || 'Unknown error'}</Alert>
      )}

      {results && (
        <>
          {/* Risk score + overview */}
          <div className="grid sm:grid-cols-3 gap-5">
            <Card className="flex flex-col items-center justify-center py-4">
              <p className="text-xs font-medium text-slate-500 mb-2 uppercase tracking-wide">Bias Risk Score</p>
              <RiskScoreGauge score={results.overallRiskScore} />
            </Card>
            <Card className="sm:col-span-2">
              <CardHeader title="Audit Overview" />
              <dl className="grid grid-cols-2 gap-3 text-sm">
                <div><dt className="text-slate-400">Model</dt><dd className="font-medium">{results.modelName}</dd></div>
                <div><dt className="text-slate-400">Accuracy</dt><dd className="font-medium">{((results.accuracy || 0) * 100).toFixed(1)}%</dd></div>
                <div><dt className="text-slate-400">Sensitive columns</dt><dd className="font-medium">{audit.sensitiveCols.join(', ')}</dd></div>
                <div><dt className="text-slate-400">Label column</dt><dd className="font-medium">{audit.labelCol}</dd></div>
              </dl>
            </Card>
          </div>

          {/* Gemini Summary */}
          <GeminiExplanation text={results.geminiSummary} title="Gemini Audit Assessment" />

          {/* Metrics */}
          <div>
            <h2 className="text-lg font-semibold text-slate-900 mb-4">Fairness Metrics — {sensitiveCol}</h2>
            <div className="grid sm:grid-cols-2 gap-5">
              {Object.entries(metricsBySc).map(([key, metric]) => (
                <MetricCard key={key} metricKey={key} metric={metric as any} />
              ))}
            </div>
          </div>

          {/* SHAP */}
          {results.shapSummary && results.shapSummary.length > 0 && (
            <Card>
              <CardHeader
                title="Feature Importance (SHAP)"
                subtitle="Top features driving model predictions, with per-group bias deltas"
              />
              <SHAPViewer entries={results.shapSummary} sensitiveCol={sensitiveCol} />
            </Card>
          )}

          {/* Intersectional */}
          {results.intersectional && Object.keys(results.intersectional).length > 0 && audit.sensitiveCols.length >= 2 && (
            <Card>
              <CardHeader
                title="Intersectional Analysis"
                subtitle={`Selection rates for combinations of ${audit.sensitiveCols[0]} × ${audit.sensitiveCols[1]}`}
              />
              <IntersectionalHeatmap
                data={results.intersectional}
                colA={audit.sensitiveCols[0]}
                colB={audit.sensitiveCols[1]}
              />
            </Card>
          )}

          {/* Mitigation */}
          {audit.status === 'completed' && (
            <Card>
              <CardHeader title={<div className="flex items-center gap-2"><Zap size={18} className="text-amber-500" /> Apply Bias Mitigation</div>} />
              {mitigateError && <Alert variant="error" className="mb-3">{mitigateError}</Alert>}
              <div className="flex gap-3 flex-wrap">
                <Button variant="secondary" onClick={() => handleMitigate('reweighing')} loading={mitigate.isPending} id="btn-reweighing">
                  Reweighing (AIF360)
                </Button>
                <Button variant="secondary" onClick={() => handleMitigate('equalized_odds_pp')} loading={mitigate.isPending} id="btn-eqodds">
                  Equalized Odds Post-Processing
                </Button>
              </div>
              <p className="text-xs text-slate-400 mt-3">Mitigation trains a debiased model and computes before/after fairness metrics.</p>
            </Card>
          )}

          {/* Report */}
          <Card>
            <CardHeader title={<div className="flex items-center gap-2"><FileText size={18} className="text-emerald-500" /> Generate Compliance Report</div>} />
            {reportError && <Alert variant="error" className="mb-3">{reportError}</Alert>}
            {reportUrl ? (
              <div className="flex items-center gap-3">
                <Alert variant="success">Report generated successfully!</Alert>
                <a href={reportUrl} target="_blank" rel="noopener noreferrer">
                  <Button variant="secondary"><Download size={16} /> Download PDF</Button>
                </a>
              </div>
            ) : (
              <div className="flex gap-3 items-end">
                <div>
                  <label className="label" htmlFor="report-standard">Compliance Standard</label>
                  <select id="report-standard" className="input" value={reportStandard} onChange={e => setReportStandard(e.target.value)}>
                    {COMPLIANCE_STANDARDS.map(s => <option key={s.value} value={s.value}>{s.label}</option>)}
                  </select>
                </div>
                <Button onClick={handleReport} loading={createReport.isPending} id="generate-report-btn">
                  Generate PDF
                </Button>
              </div>
            )}
          </Card>
        </>
      )}
    </div>
  )
}
