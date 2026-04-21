import { Sparkles } from 'lucide-react'

interface GeminiExplanationProps {
  text: string
  loading?: boolean
  title?: string
}

export default function GeminiExplanation({ text, loading = false, title = 'Gemini AI Analysis' }: GeminiExplanationProps) {
  return (
    <div className="gemini-card">
      <div className="flex items-center gap-2 mb-3">
        <div className="w-7 h-7 bg-gradient-to-br from-indigo-500 to-violet-500 rounded-lg flex items-center justify-center">
          <Sparkles size={14} className="text-white" />
        </div>
        <span className="text-sm font-semibold text-indigo-800">{title}</span>
      </div>
      {loading ? (
        <div className="space-y-2">
          <div className="skeleton h-4 w-full rounded" />
          <div className="skeleton h-4 w-5/6 rounded" />
          <div className="skeleton h-4 w-4/6 rounded" />
        </div>
      ) : (
        <p className="text-sm text-slate-700 leading-relaxed">{text || 'No explanation available.'}</p>
      )}
    </div>
  )
}
