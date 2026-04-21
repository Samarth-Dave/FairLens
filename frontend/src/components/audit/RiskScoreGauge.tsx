import { riskScoreLabel } from '../../lib/utils'

interface RiskScoreGaugeProps {
  score: number
}

export default function RiskScoreGauge({ score }: RiskScoreGaugeProps) {
  const { label, color } = riskScoreLabel(score)

  // SVG arc parameters
  const r = 60
  const cx = 75
  const cy = 75
  const startAngle = -180
  const endAngle = 0
  const range = endAngle - startAngle
  const angle = startAngle + (range * score) / 100

  function polar(cx: number, cy: number, r: number, deg: number) {
    const rad = ((deg - 90) * Math.PI) / 180
    return { x: cx + r * Math.cos(rad), y: cy + r * Math.sin(rad) }
  }

  const arc = (a: number) => {
    const p = polar(cx, cy, r, a)
    return `${p.x},${p.y}`
  }

  const trackD = `M ${arc(startAngle)} A ${r} ${r} 0 1 1 ${arc(endAngle)}`

  const fillAngle = Math.min(angle, endAngle - 0.01)
  const largeArcFlag = score > 50 ? 1 : 0
  const fillD = `M ${arc(startAngle)} A ${r} ${r} 0 ${largeArcFlag} 1 ${arc(fillAngle)}`

  const gaugeColor = score >= 60 ? '#DC2626' : score >= 30 ? '#F59E0B' : '#059669'
  const needle = polar(cx, cy, r - 8, angle)

  return (
    <div className="flex flex-col items-center">
      <svg viewBox="0 0 150 90" className="w-48">
        {/* Track */}
        <path d={trackD} fill="none" stroke="#E2E8F0" strokeWidth="14" strokeLinecap="round" />
        {/* Fill */}
        <path d={fillD} fill="none" stroke={gaugeColor} strokeWidth="14" strokeLinecap="round" />
        {/* Needle */}
        <line x1={cx} y1={cy} x2={needle.x} y2={needle.y} stroke={gaugeColor} strokeWidth="2.5" strokeLinecap="round" />
        <circle cx={cx} cy={cy} r="4" fill={gaugeColor} />
        {/* Score */}
        <text x={cx} y={cy + 18} textAnchor="middle" className="text-slate-900 font-bold" fontSize="18" fontWeight="700" fill="#0F172A">
          {score}
        </text>
      </svg>
      <p className={`text-sm font-semibold mt-1 ${color}`}>{label}</p>
    </div>
  )
}
