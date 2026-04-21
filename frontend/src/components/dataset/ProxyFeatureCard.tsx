import type { ProxyFinding } from '../../types'
import { Badge } from '../ui/Badge'
import GeminiExplanation from '../gemini/GeminiExplanation'
import { TrendingUp, AlertTriangle } from 'lucide-react'
import { cn } from '../../lib/utils'

interface ProxyFeatureCardProps {
  finding: ProxyFinding
  onAction?: (action: 'remove' | 'transform' | 'flag') => void
}

const riskConfig = {
  HIGH: { badge: 'high' as const, bg: 'border-red-200 bg-red-50/50', icon: '🚨' },
  MEDIUM: { badge: 'medium' as const, bg: 'border-amber-200 bg-amber-50/50', icon: '⚠️' },
  LOW: { badge: 'low' as const, bg: 'border-slate-200', icon: '✓' },
}

export default function ProxyFeatureCard({ finding, onAction }: ProxyFeatureCardProps) {
  const cfg = riskConfig[finding.riskLevel] || riskConfig.LOW
  const statLabel = finding.statisticType === 'cramers_v' ? "Cramér's V" : finding.statisticType === 'eta_squared' ? 'η²' : 'MI'

  return (
    <div className={cn('card border rounded-xl p-5 space-y-3', cfg.bg)}>
      <div className="flex items-start justify-between">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <span className="text-base">{cfg.icon}</span>
            <h3 className="font-semibold text-slate-900 font-mono text-sm">{finding.feature}</h3>
            <Badge variant={cfg.badge}>{finding.riskLevel} RISK</Badge>
          </div>
          <p className="text-xs text-slate-500">
            Correlates with <span className="font-medium text-slate-700">{finding.sensitiveAttribute}</span>
          </p>
        </div>
        <div className="text-right">
          <p className="text-lg font-bold text-slate-800">{finding.statistic.toFixed(3)}</p>
          <p className="text-xs text-slate-400">{statLabel}</p>
        </div>
      </div>

      <GeminiExplanation text={finding.explanation} title="Why this matters" />

      {onAction && (
        <div className="flex gap-2 pt-1">
          <button
            onClick={() => onAction('remove')}
            className="text-xs px-3 py-1.5 rounded-lg border border-red-200 text-red-700 hover:bg-red-50 transition-colors"
          >
            Remove feature
          </button>
          <button
            onClick={() => onAction('transform')}
            className="text-xs px-3 py-1.5 rounded-lg border border-amber-200 text-amber-700 hover:bg-amber-50 transition-colors"
          >
            Transform
          </button>
          <button
            onClick={() => onAction('flag')}
            className="text-xs px-3 py-1.5 rounded-lg border border-slate-200 text-slate-600 hover:bg-slate-50 transition-colors"
          >
            Keep + flag
          </button>
        </div>
      )}
    </div>
  )
}
