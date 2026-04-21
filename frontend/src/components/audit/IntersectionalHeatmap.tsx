import type { IntersectionalCell } from '../../types'

interface IntersectionalHeatmapProps {
  data: Record<string, Record<string, IntersectionalCell>>
  colA: string
  colB: string
}

function getBg(ratio: number) {
  if (ratio < 0.5) return 'bg-red-600 text-white'
  if (ratio < 0.7) return 'bg-red-300 text-red-900'
  if (ratio < 0.8) return 'bg-amber-200 text-amber-900'
  if (ratio < 0.9) return 'bg-amber-100 text-amber-800'
  return 'bg-emerald-100 text-emerald-800'
}

export default function IntersectionalHeatmap({ data, colA, colB }: IntersectionalHeatmapProps) {
  const groupsA = Object.keys(data)
  const groupsB = groupsA.length > 0 ? Object.keys(data[groupsA[0]]) : []

  if (groupsA.length === 0) return <p className="text-sm text-slate-400">No intersectional data.</p>

  return (
    <div className="overflow-x-auto">
      <table className="text-xs border-collapse">
        <thead>
          <tr>
            <th className="p-2 text-slate-500 font-medium text-left">{colA} \ {colB}</th>
            {groupsB.map(b => (
              <th key={b} className="p-2 text-slate-600 font-medium text-center min-w-[80px]">{b}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {groupsA.map(a => (
            <tr key={a}>
              <td className="p-2 font-medium text-slate-700">{a}</td>
              {groupsB.map(b => {
                const cell = data[a]?.[b]
                if (!cell) return <td key={b} className="p-2 text-center text-slate-300">—</td>
                return (
                  <td key={b} className={`p-2 text-center rounded font-mono ${getBg(cell.diRatio)}`}>
                    <div className="text-xs font-bold">{(cell.selectionRate * 100).toFixed(1)}%</div>
                    <div className="text-[10px] opacity-75">DI {cell.diRatio.toFixed(2)}</div>
                    <div className="text-[10px] opacity-75">n={cell.count}</div>
                  </td>
                )
              })}
            </tr>
          ))}
        </tbody>
      </table>
      <div className="flex items-center gap-3 mt-3 text-xs text-slate-500">
        <div className="flex items-center gap-1"><div className="w-3 h-3 bg-emerald-100 rounded"></div> ≥ 0.90</div>
        <div className="flex items-center gap-1"><div className="w-3 h-3 bg-amber-100 rounded"></div> ≥ 0.80</div>
        <div className="flex items-center gap-1"><div className="w-3 h-3 bg-red-300 rounded"></div> 0.50–0.79</div>
        <div className="flex items-center gap-1"><div className="w-3 h-3 bg-red-600 rounded"></div> &lt; 0.50</div>
      </div>
    </div>
  )
}
