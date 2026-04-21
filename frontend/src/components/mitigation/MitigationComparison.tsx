import type { Mitigation } from '../../types'
import {
  RadarChart, Radar, PolarGrid, PolarAngleAxis, PolarRadiusAxis, ResponsiveContainer, Tooltip
} from 'recharts'

interface MitigationComparisonProps {
  mitigation: Mitigation
}

function extractMetrics(metrics: Record<string, unknown> | undefined | null) {
  if (!metrics) return { dp: 0, eo: 0, di: 0, accuracy: 0 }
  const dp = (metrics.demographic_parity as any)?.difference ?? 0
  const eo = (metrics.equal_opportunity as any)?.difference ?? 0
  const di = (metrics.disparate_impact as any)?.ratio ?? 0
  const accuracy = (metrics as any)?.accuracy ?? 0
  return { dp, eo, di, accuracy }
}

export default function MitigationComparison({ mitigation }: MitigationComparisonProps) {
  const before = extractMetrics(mitigation.beforeMetrics as Record<string, unknown>)
  const after = extractMetrics(mitigation.afterMetrics as Record<string, unknown>)

  const radarData = [
    { metric: 'Dem Parity', before: Number((1 - before.dp).toFixed(4)), after: Number((1 - after.dp).toFixed(4)) },
    { metric: 'Eq Opp', before: Number((1 - before.eo).toFixed(4)), after: Number((1 - after.eo).toFixed(4)) },
    { metric: 'Disp Impact', before: Number(before.di.toFixed(4)), after: Number(after.di.toFixed(4)) },
    { metric: 'Accuracy', before: Number(before.accuracy.toFixed(4)), after: Number(after.accuracy.toFixed(4)) },
  ]

  const delta = mitigation.accuracyDelta ?? 0

  return (
    <div className="space-y-5">
      <div className="h-64">
        <ResponsiveContainer width="100%" height="100%">
          <RadarChart data={radarData}>
            <PolarGrid />
            <PolarAngleAxis dataKey="metric" fontSize={11} />
            <PolarRadiusAxis angle={30} domain={[0, 1]} fontSize={10} />
            <Radar name="Before" dataKey="before" stroke="#DC2626" fill="#DC2626" fillOpacity={0.15} />
            <Radar name="After" dataKey="after" stroke="#059669" fill="#059669" fillOpacity={0.15} />
            <Tooltip formatter={(v: number) => v.toFixed(4)} />
          </RadarChart>
        </ResponsiveContainer>
      </div>

      <div className="flex items-center justify-between text-sm px-2">
        <div className="flex items-center gap-2">
          <div className="w-3 h-0.5 bg-red-600" />
          <span className="text-slate-600">Before mitigation</span>
        </div>
        <div className="flex items-center gap-2">
          <div className="w-3 h-0.5 bg-emerald-600" />
          <span className="text-slate-600">After mitigation</span>
        </div>
      </div>

      <div className={`text-center p-3 rounded-xl border text-sm font-semibold ${delta >= 0 ? 'bg-emerald-50 border-emerald-200 text-emerald-800' : 'bg-amber-50 border-amber-200 text-amber-800'}`}>
        Accuracy change: {delta >= 0 ? '+' : ''}{(delta * 100).toFixed(2)}%
        {Math.abs(delta) <= 0.02 ? ' (within acceptable range ✓)' : Math.abs(delta) < 0.05 ? ' (moderate trade-off)' : ' (significant trade-off — review)'}
      </div>
    </div>
  )
}
