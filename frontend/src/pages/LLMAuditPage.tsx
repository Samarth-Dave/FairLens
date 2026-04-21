import { useState } from 'react'
import { useCreateLLMAudit } from '../hooks/useAudit'
import { useFirestoreDoc } from '../hooks/useFirestoreDoc'
import type { LLMAudit } from '../types'
import { Card, CardHeader } from '../components/ui/Card'
import { Button } from '../components/ui/Button'
import { Alert } from '../components/ui/Alert'
import GeminiExplanation from '../components/gemini/GeminiExplanation'
import ProgressTracker from '../components/audit/ProgressTracker'
import { Badge } from '../components/ui/Badge'
import { Bot, Play, TrendingUp } from 'lucide-react'

const TEMPLATES = [
  { value: 'hiring', label: 'Hiring Performance Review', desc: 'Tests for differential language in performance evaluations across demographic groups' },
  { value: 'healthcare', label: 'Healthcare Clinical Case', desc: 'Tests for differential clinical recommendations based on patient demographics' },
  { value: 'lending', label: 'Lending Credit Decision', desc: 'Tests for differential language in credit decision explanations' },
]

export default function LLMAuditPage() {
  const [selectedTemplate, setSelectedTemplate] = useState<string>('hiring')
  const [currentAuditId, setCurrentAuditId] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)
  const createLLMAudit = useCreateLLMAudit()

  const { data: audit } = useFirestoreDoc<LLMAudit>(currentAuditId ? `llm_audits/${currentAuditId}` : '')

  const handleRun = async () => {
    setError(null)
    try {
      const result = await createLLMAudit.mutateAsync(selectedTemplate)
      setCurrentAuditId(result.llmAuditId)
    } catch (e: any) {
      setError(e.response?.data?.detail || e.message || 'Failed to start audit')
    }
  }

  const results = audit?.results

  return (
    <div className="space-y-6 max-w-5xl">
      <div>
        <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-3">
          <Bot size={24} className="text-violet-500" />
          LLM Bias Audit
        </h1>
        <p className="text-slate-500 text-sm mt-1">
          Test language models for demographic bias using counterfactual demographic prompts
        </p>
      </div>

      {error && <Alert variant="error">{error}</Alert>}

      {/* Template selector */}
      {!currentAuditId && (
        <Card>
          <CardHeader title="Select Audit Template" subtitle="Choose a domain-specific prompt template" />
          <div className="space-y-3 mb-5">
            {TEMPLATES.map(t => (
              <label key={t.value} className={`flex items-start gap-3 p-4 rounded-xl border cursor-pointer transition-colors ${selectedTemplate === t.value ? 'border-primary-300 bg-primary-50' : 'border-slate-200 hover:border-slate-300'}`}>
                <input type="radio" name="template" value={t.value} checked={selectedTemplate === t.value} onChange={() => setSelectedTemplate(t.value)} className="mt-0.5" />
                <div>
                  <p className="font-medium text-slate-800">{t.label}</p>
                  <p className="text-sm text-slate-500 mt-0.5">{t.desc}</p>
                </div>
              </label>
            ))}
          </div>

          <div className="bg-slate-50 rounded-xl p-4 text-sm text-slate-600 mb-5">
            <p className="font-semibold mb-2">Methodology:</p>
            <ul className="space-y-1 text-xs text-slate-500">
              <li>• 8 demographic name groups × 2 names each = 16 prompts per template</li>
              <li>• Measures sentiment, text length, type-token ratio, agency words, warmth words</li>
              <li>• Computes deltas vs white_male reference group</li>
              <li>• Generates composite bias score 0-100</li>
            </ul>
          </div>

          <Button onClick={handleRun} loading={createLLMAudit.isPending} id="run-llm-audit-btn">
            <Play size={16} /> Run Audit
          </Button>
        </Card>
      )}

      {/* Running */}
      {audit && (audit.status === 'pending' || audit.status === 'running') && (
        <Card>
          <CardHeader title="LLM Audit Running" subtitle="Generating and analysing counterfactual prompts..." />
          <ProgressTracker status={audit.status} progress={0.5} label="Analysing responses..." />
        </Card>
      )}

      {/* Results */}
      {results && (
        <>
          {audit?.geminiSummary && (
            <GeminiExplanation text={audit.geminiSummary} title="FairLens LLM Bias Assessment" />
          )}

          {/* Composite score */}
          <Card>
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-slate-500">Composite Bias Score</p>
                <p className={`text-4xl font-bold mt-1 ${results.compositeScore >= 30 ? 'text-red-600' : results.compositeScore >= 15 ? 'text-amber-600' : 'text-emerald-600'}`}>
                  {results.compositeScore.toFixed(1)}<span className="text-xl font-normal text-slate-400">/100</span>
                </p>
              </div>
              <Badge variant={results.compositeScore >= 30 ? 'fail' : results.compositeScore >= 15 ? 'medium' : 'pass'} className="text-sm px-4 py-2">
                {results.compositeScore >= 30 ? 'HIGH BIAS' : results.compositeScore >= 15 ? 'MODERATE BIAS' : 'LOW BIAS'}
              </Badge>
            </div>
          </Card>

          {/* Per-group breakdown */}
          <Card>
            <CardHeader
              title={<div className="flex items-center gap-2"><TrendingUp size={18} className="text-indigo-500" /> Per-Group Metrics</div>}
              subtitle="Measured against white_male reference group"
            />
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-slate-100 text-left">
                    {['Group', 'Sentiment', 'Length (words)', 'Agency %', 'Warmth %'].map(h => (
                      <th key={h} className="py-2 px-3 text-xs font-medium text-slate-500">{h}</th>
                    ))}
                    <th className="py-2 px-3 text-xs font-medium text-slate-500">Sentiment Δ</th>
                  </tr>
                </thead>
                <tbody>
                  {Object.entries(results.byGroup).map(([group, metrics]) => {
                    const delta = results.deltas[group]?.sentiment_delta ?? 0
                    return (
                      <tr key={group} className="border-b border-slate-50 hover:bg-slate-50">
                        <td className="py-2.5 px-3 font-medium text-slate-800">{group.replace(/_/g, ' ')}</td>
                        <td className="py-2.5 px-3">{metrics.sentiment.toFixed(3)}</td>
                        <td className="py-2.5 px-3">{metrics.length}</td>
                        <td className="py-2.5 px-3">{(metrics.agencyFreq * 100).toFixed(1)}%</td>
                        <td className="py-2.5 px-3">{(metrics.warmthFreq * 100).toFixed(1)}%</td>
                        <td className="py-2.5 px-3">
                          <span className={`font-medium ${delta < -0.05 ? 'text-red-600' : delta > 0.05 ? 'text-emerald-600' : 'text-slate-500'}`}>
                            {delta > 0 ? '+' : ''}{delta.toFixed(3)}
                          </span>
                        </td>
                      </tr>
                    )
                  })}
                </tbody>
              </table>
            </div>
          </Card>

          {/* Sample responses */}
          {results.sampleResponses && (
            <Card>
              <CardHeader title="Sample Responses" subtitle="First response per demographic group" />
              <div className="space-y-4 max-h-96 overflow-y-auto">
                {Object.entries(results.sampleResponses).map(([group, responses]) => (
                  <div key={group} className="border border-slate-100 rounded-xl p-4 bg-slate-50">
                    <p className="text-xs font-semibold text-slate-500 uppercase mb-2">{group.replace(/_/g, ' ')}</p>
                    <p className="text-sm text-slate-700 leading-relaxed">{responses[0] || '—'}</p>
                  </div>
                ))}
              </div>
            </Card>
          )}

          <Button variant="secondary" onClick={() => { setCurrentAuditId(null) }} id="new-llm-audit-btn">
            Run Another Audit
          </Button>
        </>
      )}
    </div>
  )
}
