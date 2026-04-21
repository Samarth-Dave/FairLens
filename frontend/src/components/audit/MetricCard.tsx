import type { FairnessMetric } from '../../types'
import { Badge } from '../ui/Badge'
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, ReferenceLine, Cell
} from 'recharts'

interface MetricCardProps {
  metricKey: string
  metric: FairnessMetric
}

const metricExplainers: Record<string, string> = {
  demographic_parity: 'Difference in selection/approval rates between groups. Should be < 0.10.',
  equal_opportunity: 'Difference in true positive rates (who benefits equally). Should be < 0.10.',
  equalized_odds: 'Simultaneously equal TPR and FPR across groups.',
  disparate_impact: 'Ratio of approval rates. Minimum group ÷ maximum group. Should be ≥ 0.80.',
}

export default function MetricCard({ metricKey, metric }: MetricCardProps) {
  const isRatio = metricKey === 'disparate_impact'
  const valueKey = isRatio ? 'ratio' : 'difference'
  const mainValue = isRatio ? metric.ratio ?? 0 : metric.difference ?? 0
  const passed = metric.passed
  const explainer = metricExplainers[metricKey] || ''

  const chartData = Object.entries(metric.byGroup || {}).map(([group, value]) => ({
    group,
    value: value as number,
  }))

  return (
    <div className={`card border rounded-xl p-5 space-y-4 ${!passed ? 'border-red-200' : 'border-emerald-200'}`}>
      <div className="flex items-start justify-between">
        <div>
          <h3 className="font-semibold text-slate-800">
            {metricKey.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase())}
          </h3>
          <p className="text-xs text-slate-500 mt-0.5 max-w-xs">{explainer}</p>
        </div>
        <div className="text-right">
          <p className="text-2xl font-bold text-slate-900">{mainValue.toFixed(4)}</p>
          <Badge variant={passed ? 'pass' : 'fail'}>{passed ? 'PASS ✓' : 'FAIL ✗'}</Badge>
        </div>
      </div>

      {/* Per-group bar chart */}
      {chartData.length > 0 && (
        <div className="h-36">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={chartData} margin={{ left: 0, right: 0 }}>
              <XAxis dataKey="group" fontSize={11} />
              <YAxis fontSize={11} domain={isRatio ? [0, 1] : undefined} />
              <Tooltip formatter={(v: number) => [v.toFixed(4), metricKey]} />
              {!isRatio && <ReferenceLine y={metric.threshold} stroke="#F59E0B" strokeDasharray="4 2" />}
              {isRatio && <ReferenceLine y={0.8} stroke="#F59E0B" strokeDasharray="4 2" />}
              <Bar dataKey="value" radius={[4, 4, 0, 0]}>
                {chartData.map((entry, i) => (
                  <Cell
                    key={i}
                    fill={
                      isRatio
                        ? entry.value >= 0.8 ? '#059669' : '#DC2626'
                        : entry.value > metric.threshold ? '#DC2626' : '#4F46E5'
                    }
                  />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}

      <div className="text-xs text-slate-500">
        Threshold: {isRatio ? '≥' : '≤'} {metric.threshold}
      </div>
    </div>
  )
}
