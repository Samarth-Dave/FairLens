import { useParams } from 'react-router-dom'
import { useFirestoreDoc } from '../hooks/useFirestoreDoc'
import type { Dataset } from '../types'
import { Card, CardHeader } from '../components/ui/Card'
import ProgressTracker from '../components/audit/ProgressTracker'
import SensitivityMap from '../components/dataset/SensitivityMap'
import RepresentationTable from '../components/dataset/RepresentationTable'
import LabelBiasPanel from '../components/dataset/LabelBiasPanel'
import ProxyFeatureCard from '../components/dataset/ProxyFeatureCard'
import GeminiExplanation from '../components/gemini/GeminiExplanation'
import { Spinner } from '../components/ui/Spinner'
import { ShieldAlert, BarChart, AlertTriangle, Sparkles, Database } from 'lucide-react'

export default function DatasetScanPage() {
  const { id } = useParams<{ id: string }>()
  const { data: dataset, loading } = useFirestoreDoc<Dataset>(`datasets/${id}`)

  if (loading) return <div className="flex justify-center py-20"><Spinner size="lg" /></div>
  if (!dataset) return <div className="text-center py-20 text-slate-400">Dataset not found</div>

  const results = dataset.results
  const isRunning = dataset.status === 'scanning'

  return (
    <div className="space-y-6 max-w-5xl">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-3">
          <Database size={22} className="text-indigo-500" />
          {dataset.filename}
        </h1>
        <p className="text-slate-500 text-sm mt-1">
          {dataset.rowCount?.toLocaleString() ?? '?'} rows · {dataset.columns?.length ?? '?'} columns
        </p>
      </div>

      {/* Progress */}
      {(isRunning || dataset.status === 'pending') && (
        <Card>
          <CardHeader title="Scan Progress" subtitle="Analysing your dataset for bias..." />
          <ProgressTracker
            status={dataset.status as any}
            progress={dataset.progress}
            label="Dataset Scan"
            error={dataset.error}
          />
        </Card>
      )}

      {results && (
        <>
          {/* Gemini summary */}
          <GeminiExplanation text={results.geminiSummary} title="FairLens AI Summary" />

          {/* Sensitivity map */}
          <Card>
            <CardHeader
              title={<div className="flex items-center gap-2"><ShieldAlert size={18} className="text-amber-500" /> Sensitive Attribute Detection</div>}
              subtitle={`${results.sensitivityMap?.filter(e => e.isSensitive).length ?? 0} sensitive columns detected`}
            />
            {results.sensitivityMap && <SensitivityMap entries={results.sensitivityMap} />}
          </Card>

          {/* Representation */}
          {results.representation && Object.keys(results.representation).length > 0 && (
            <Card>
              <CardHeader
                title={<div className="flex items-center gap-2"><BarChart size={18} className="text-indigo-500" /> Demographic Representation</div>}
                subtitle="Distribution of protected groups in the dataset"
              />
              <RepresentationTable data={results.representation} />
            </Card>
          )}

          {/* Label bias */}
          {results.labelBias && (
            <Card>
              <CardHeader
                title={<div className="flex items-center gap-2"><AlertTriangle size={18} className="text-amber-500" /> Label Bias — 4/5ths Rule</div>}
                subtitle={`Label column: ${dataset.labelCol}`}
              />
              <LabelBiasPanel data={results.labelBias} />
            </Card>
          )}

          {/* Proxy features */}
          {results.proxies && results.proxies.length > 0 && (
            <div>
              <div className="flex items-center gap-2 mb-4">
                <AlertTriangle size={18} className="text-orange-500" />
                <h2 className="text-lg font-semibold text-slate-900">Proxy Features ({results.proxies.length})</h2>
              </div>
              <div className="grid sm:grid-cols-2 gap-4">
                {results.proxies.map(proxy => (
                  <ProxyFeatureCard key={`${proxy.feature}-${proxy.sensitiveAttribute}`} finding={proxy} />
                ))}
              </div>
            </div>
          )}

          {results.proxies?.length === 0 && (
            <Card>
              <div className="text-center py-6 text-emerald-700">
                <ShieldAlert size={32} className="mx-auto mb-2 text-emerald-500" />
                <p className="font-semibold">No proxy features detected ✓</p>
                <p className="text-sm text-slate-500 mt-1">No high/medium-risk proxy features found in this dataset</p>
              </div>
            </Card>
          )}
        </>
      )}

      {dataset.status === 'failed' && (
        <Card>
          <div className="text-center py-8">
            <p className="text-red-600 font-semibold mb-2">Scan Failed</p>
            <p className="text-sm text-slate-500">{dataset.error || 'Unknown error'}</p>
          </div>
        </Card>
      )}
    </div>
  )
}
