import type { AuditStatus } from '../../types'
import { Spinner } from '../ui/Spinner'
import { CheckCircle, XCircle, Clock } from 'lucide-react'

interface ProgressTrackerProps {
  status: AuditStatus
  progress: number
  label?: string
  error?: string | null
}

export default function ProgressTracker({ status, progress, label, error }: ProgressTrackerProps) {
  const pct = Math.round(progress * 100)

  return (
    <div className="space-y-3">
      <div className="flex items-center justify-between text-sm">
        <div className="flex items-center gap-2">
          {status === 'running' && <Spinner size="sm" />}
          {status === 'completed' && <CheckCircle size={18} className="text-emerald-600" />}
          {status === 'failed' && <XCircle size={18} className="text-red-600" />}
          {status === 'pending' && <Clock size={18} className="text-slate-400" />}
          <span className="font-medium text-slate-700 capitalize">
            {label || status}
          </span>
        </div>
        <span className="text-slate-500">{pct}%</span>
      </div>

      <div className="w-full h-2 bg-slate-100 rounded-full overflow-hidden">
        <div
          className={`h-2 rounded-full transition-all duration-700 ${
            status === 'failed' ? 'bg-red-500' :
            status === 'completed' ? 'bg-emerald-500' :
            'bg-primary-500'
          } ${status === 'running' && pct < 100 ? 'animate-pulse' : ''}`}
          style={{ width: `${pct}%` }}
        />
      </div>

      {error && (
        <p className="text-xs text-red-600 bg-red-50 border border-red-200 rounded-lg px-3 py-2">
          {error}
        </p>
      )}
    </div>
  )
}
