import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts'
import { formatPercent } from '../../lib/utils'

interface RepresentationTableProps {
  data: Record<string, { group: string; count: number; pct: number }[]>
}

const COLORS = ['#4F46E5', '#7C3AED', '#059669', '#F59E0B', '#DC2626', '#0EA5E9', '#8B5CF6']

export default function RepresentationTable({ data }: RepresentationTableProps) {
  return (
    <div className="space-y-6">
      {Object.entries(data).map(([col, groups]) => (
        <div key={col}>
          <h4 className="text-sm font-semibold text-slate-700 mb-3 font-mono">{col}</h4>
          <div className="h-48">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={groups} layout="vertical" margin={{ left: 60, right: 30 }}>
                <XAxis type="number" tickFormatter={v => `${(v * 100).toFixed(0)}%`} fontSize={11} />
                <YAxis type="category" dataKey="group" fontSize={11} width={55} />
                <Tooltip
                  formatter={(v: number) => [formatPercent(v), 'Percentage']}
                  labelFormatter={(l) => `Group: ${l}`}
                />
                <Bar dataKey="pct" radius={[0, 4, 4, 0]}>
                  {groups.map((_, i) => (
                    <Cell key={i} fill={COLORS[i % COLORS.length]} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
          <div className="flex gap-3 flex-wrap mt-2">
            {groups.map((g, i) => (
              <div key={g.group} className="flex items-center gap-1.5 text-xs text-slate-600">
                <div className="w-3 h-3 rounded-sm" style={{ backgroundColor: COLORS[i % COLORS.length] }} />
                <span>{g.group}: {g.count.toLocaleString()} ({formatPercent(g.pct)})</span>
              </div>
            ))}
          </div>
        </div>
      ))}
    </div>
  )
}
