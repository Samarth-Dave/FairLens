import type { LabelBiasResult } from '../../types'
import { Badge } from '../ui/Badge'
import { CheckCircle, XCircle } from 'lucide-react'

export default function LabelBiasPanel({ data }: { data: LabelBiasResult }) {
  const pass = data.passFourFifths

  return (
    <div className="space-y-4">
      <div className={`flex items-center gap-3 p-4 rounded-xl border ${pass ? 'bg-emerald-50 border-emerald-200' : 'bg-red-50 border-red-200'}`}>
        {pass ? <CheckCircle className="text-emerald-600 flex-shrink-0" size={22} /> : <XCircle className="text-red-600 flex-shrink-0" size={22} />}
        <div>
          <p className={`font-semibold ${pass ? 'text-emerald-800' : 'text-red-800'}`}>
            4/5ths Rule: {pass ? 'PASS ✓' : 'FAIL ✗'}
          </p>
          <p className="text-sm text-slate-600">
            Minimum impact ratio: <strong>{data.min_ratio.toFixed(3)}</strong> (threshold: 0.80)
          </p>
          <p className="text-sm text-slate-600">Reference group (highest rate): <strong>{data.reference}</strong></p>
        </div>
      </div>

      <div className="space-y-2">
        {Object.entries(data.rates).map(([group, rate]) => {
          const ratio = data.ratios[group] ?? 0
          const groupPass = ratio >= 0.8
          return (
            <div key={group} className="flex items-center justify-between p-3 rounded-lg bg-slate-50 border border-slate-200">
              <span className="text-sm text-slate-700 font-medium">{group}</span>
              <div className="flex items-center gap-3">
                <span className="text-sm text-slate-600">{(rate * 100).toFixed(1)}% positive rate</span>
                <span className="text-sm font-semibold">ratio: {ratio.toFixed(3)}</span>
                <Badge variant={groupPass ? 'pass' : 'fail'}>{groupPass ? 'OK' : 'FAIL'}</Badge>
              </div>
            </div>
          )
        })}
      </div>
    </div>
  )
}
