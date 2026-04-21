import type { SensitivityMapEntry } from '../../types'
import { Badge } from '../ui/Badge'
import { ShieldCheck, ShieldAlert } from 'lucide-react'

export default function SensitivityMap({ entries }: { entries: SensitivityMapEntry[] }) {
  const sensitive = entries.filter(e => e.isSensitive)
  const nonSensitive = entries.filter(e => !e.isSensitive)

  return (
    <div className="space-y-4">
      {sensitive.length > 0 && (
        <div>
          <h4 className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-2">
            Sensitive Attributes Detected ({sensitive.length})
          </h4>
          <div className="space-y-2">
            {sensitive.map(e => (
              <div key={e.column} className="flex items-center justify-between p-3 bg-amber-50 border border-amber-200 rounded-lg">
                <div className="flex items-center gap-2">
                  <ShieldAlert size={16} className="text-amber-600" />
                  <span className="text-sm font-medium font-mono text-slate-800">{e.column}</span>
                  {e.category && <Badge variant="medium">{e.category}</Badge>}
                </div>
                <div className="flex items-center gap-2">
                  <span className="text-xs text-slate-400">{e.source}</span>
                  <span className="text-xs font-medium text-slate-600">{(e.confidence * 100).toFixed(0)}%</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {nonSensitive.length > 0 && (
        <div>
          <h4 className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-2">
            Non-Sensitive ({nonSensitive.length})
          </h4>
          <div className="flex flex-wrap gap-2">
            {nonSensitive.map(e => (
              <div key={e.column} className="flex items-center gap-1.5 px-3 py-1.5 bg-slate-100 rounded-lg text-xs text-slate-600">
                <ShieldCheck size={12} className="text-emerald-500" />
                <span className="font-mono">{e.column}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
