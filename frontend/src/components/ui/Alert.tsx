import { AlertTriangle, CheckCircle, Info, XCircle } from 'lucide-react'
import { cn } from '../../lib/utils'

type AlertVariant = 'info' | 'success' | 'warning' | 'error'

const config: Record<AlertVariant, { icon: React.ElementType; cls: string }> = {
  info: { icon: Info, cls: 'bg-blue-50 border-blue-200 text-blue-800' },
  success: { icon: CheckCircle, cls: 'bg-emerald-50 border-emerald-200 text-emerald-800' },
  warning: { icon: AlertTriangle, cls: 'bg-amber-50 border-amber-200 text-amber-800' },
  error: { icon: XCircle, cls: 'bg-red-50 border-red-200 text-red-800' },
}

export function Alert({ variant = 'info', title, children }: { variant?: AlertVariant; title?: string; children: React.ReactNode }) {
  const { icon: Icon, cls } = config[variant]
  return (
    <div className={cn('flex gap-3 p-4 rounded-lg border text-sm', cls)}>
      <Icon className="w-5 h-5 flex-shrink-0 mt-0.5" />
      <div>
        {title && <p className="font-semibold mb-1">{title}</p>}
        <div>{children}</div>
      </div>
    </div>
  )
}
