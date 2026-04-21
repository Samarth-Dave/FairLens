import { cn } from '../../lib/utils'

type BadgeVariant = 'high' | 'medium' | 'low' | 'pass' | 'fail' | 'info' | 'default'

const variantClasses: Record<BadgeVariant, string> = {
  high: 'badge-high',
  medium: 'badge-medium',
  low: 'badge-low',
  pass: 'badge-pass',
  fail: 'badge-fail',
  info: 'inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-700',
  default: 'inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-slate-100 text-slate-700',
}

interface BadgeProps {
  variant?: BadgeVariant
  children: React.ReactNode
  className?: string
}

export function Badge({ variant = 'default', children, className }: BadgeProps) {
  return <span className={cn(variantClasses[variant], className)}>{children}</span>
}
