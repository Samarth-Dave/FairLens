import { NavLink } from 'react-router-dom'
import { LayoutDashboard, FolderOpen, Database, ChartBar, Wand2, FileText, Activity, Bot } from 'lucide-react'
import { cn } from '../../lib/utils'

const navItems = [
  { to: '/app/dashboard', icon: LayoutDashboard, label: 'Dashboard' },
  { to: '/app/projects', icon: FolderOpen, label: 'Projects' },
  { to: '/app/llm-audit', icon: Bot, label: 'LLM Audit' },
  { to: '/app/reports', icon: FileText, label: 'Reports' },
  { to: '/app/monitoring', icon: Activity, label: 'Monitoring' },
]

export default function Sidebar() {
  return (
    <aside className="w-56 bg-white border-r border-slate-200 flex-shrink-0 hidden md:flex flex-col py-4">
      <nav className="flex-1 px-3 space-y-0.5">
        {navItems.map(({ to, icon: Icon, label }) => (
          <NavLink
            key={to}
            to={to}
            className={({ isActive }) =>
              cn(
                'flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-colors',
                isActive
                  ? 'bg-primary-50 text-primary-700'
                  : 'text-slate-600 hover:bg-slate-50 hover:text-slate-900',
              )
            }
          >
            <Icon size={18} />
            {label}
          </NavLink>
        ))}
      </nav>
      <div className="px-4 py-3 border-t border-slate-100">
        <p className="text-xs text-slate-400 leading-relaxed">
          FairLens v1.0 — Google Solution Challenge 2026
        </p>
      </div>
    </aside>
  )
}
