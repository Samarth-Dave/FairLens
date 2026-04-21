import type { ShapEntry } from '../../types'
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell
} from 'recharts'

interface SHAPViewerProps {
  entries: ShapEntry[]
  sensitiveCol?: string
}

export default function SHAPViewer({ entries, sensitiveCol }: SHAPViewerProps) {
  const top20 = entries.slice(0, 15)

  return (
    <div className="space-y-4">
      <div className="h-72">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={top20} layout="vertical" margin={{ left: 100, right: 20 }}>
            <XAxis type="number" fontSize={11} />
            <YAxis type="category" dataKey="feature" fontSize={11} width={95} />
            <Tooltip formatter={(v: number) => [v.toFixed(4), 'Mean |SHAP|']} />
            <Bar dataKey="meanAbsShap" radius={[0, 4, 4, 0]}>
              {top20.map((entry, i) => (
                <Cell key={i} fill={i < 5 ? '#4F46E5' : i < 10 ? '#7C3AED' : '#A78BFA'} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>

      {sensitiveCol && top20.length > 0 && (
        <div>
          <h4 className="text-sm font-semibold text-slate-700 mb-3">
            Per-Group SHAP Delta vs Global Mean ({sensitiveCol})
          </h4>
          <div className="space-y-2">
            {top20.slice(0, 8).map((entry) => {
              const deltas = Object.entries(entry.perGroupDelta || {})
              if (deltas.length === 0) return null
              return (
                <div key={entry.feature} className="flex items-center gap-3 text-xs">
                  <span className="font-mono w-32 flex-shrink-0 text-slate-700 truncate">{entry.feature}</span>
                  <div className="flex gap-2 flex-wrap">
                    {deltas.map(([group, delta]) => (
                      <span
                        key={group}
                        className={`px-2 py-0.5 rounded font-medium ${delta > 0 ? 'bg-red-100 text-red-700' : 'bg-emerald-100 text-emerald-700'}`}
                      >
                        {group}: {delta > 0 ? '+' : ''}{delta.toFixed(3)}
                      </span>
                    ))}
                  </div>
                </div>
              )
            })}
          </div>
        </div>
      )}
    </div>
  )
}
