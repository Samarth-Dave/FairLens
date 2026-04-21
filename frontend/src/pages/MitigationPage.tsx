import { useParams } from 'react-router-dom'
import { useFirestoreDoc } from '../hooks/useFirestoreDoc'
import type { Mitigation } from '../types'
import { Card, CardHeader } from '../components/ui/Card'
import ProgressTracker from '../components/audit/ProgressTracker'
import MitigationComparison from '../components/mitigation/MitigationComparison'
import GeminiExplanation from '../components/gemini/GeminiExplanation'
import { Button } from '../components/ui/Button'
import { Spinner } from '../components/ui/Spinner'
import { Download, Zap } from 'lucide-react'
import api from '../lib/api'

export default function MitigationPage() {
  const { id: auditId } = useParams<{ id: string }>()

  // Fetch mitigations from a subcollection-style query — for MVP, use auditId to find running ones
  // For simplicity we read the first mitigation for this audit from localStorage or URL
  const mitigationId = new URLSearchParams(window.location.search).get('mitigationId') || ''
  const { data: mitigation, loading } = useFirestoreDoc<Mitigation>(`mitigations/${mitigationId}`)

  if (!mitigationId) return (
    <div className="max-w-3xl mx-auto py-20 text-center text-slate-400">
      <Zap size={40} className="mx-auto mb-3 text-slate-300" />
      <p>Navigate here from the Model Audit page by clicking "Apply Mitigation".</p>
    </div>
  )

  if (loading) return <div className="flex justify-center py-20"><Spinner size="lg" /></div>
  if (!mitigation) return <div className="text-center py-20 text-slate-400">Mitigation not found</div>

  const handleDownload = () => {
    window.open(`/api/v1/mitigations/${mitigationId}/remediated-model`)
  }

  return (
    <div className="space-y-6 max-w-4xl">
      <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-3">
        <Zap size={22} className="text-amber-500" /> Bias Mitigation
      </h1>
      <p className="text-slate-500 text-sm">
        Algorithm: <span className="font-medium text-slate-700">{mitigation.algorithm.replace(/_/g, ' ').toUpperCase()}</span>
      </p>

      {/* Progress */}
      {(mitigation.status === 'pending' || mitigation.status === 'running') && (
        <Card>
          <CardHeader title="Mitigation in Progress" />
          <ProgressTracker status={mitigation.status} progress={0.5} label="Running mitigation..." />
        </Card>
      )}

      {mitigation.status === 'failed' && (
        <Card>
          <p className="text-red-600">Mitigation failed. Please try again.</p>
        </Card>
      )}

      {mitigation.status === 'completed' && (
        <>
          {mitigation.geminiSummary && (
            <GeminiExplanation text={mitigation.geminiSummary} title="Mitigation Assessment" />
          )}

          <Card>
            <CardHeader
              title="Before vs After Comparison"
              subtitle="Fairness metrics and accuracy impact of bias mitigation"
            />
            <MitigationComparison mitigation={mitigation} />
          </Card>

          {mitigation.remediatedModelGcsPath && (
            <Card>
              <CardHeader
                title="Download Remediated Model"
                subtitle="The re-trained model with bias mitigation applied"
              />
              <Button onClick={handleDownload} variant="secondary" id="download-remediated-model">
                <Download size={16} /> Download Remediated .pkl
              </Button>
              <p className="text-xs text-slate-400 mt-2">Link valid for 15 minutes</p>
            </Card>
          )}
        </>
      )}
    </div>
  )
}
