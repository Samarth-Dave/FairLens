import { Link } from 'react-router-dom'
import { useAuth } from '../../hooks/useAuth'
import { LogOut, User } from 'lucide-react'

export default function Navbar() {
  const { user, signOut } = useAuth()

  return (
    <header className="h-16 bg-white border-b border-slate-200 flex items-center justify-between px-6 sticky top-0 z-40">
      <Link to="/app/dashboard" className="flex items-center gap-2.5">
        <div className="w-8 h-8 bg-gradient-to-br from-primary-600 to-accent-600 rounded-xl flex items-center justify-center">
          <span className="text-white font-bold text-sm">FL</span>
        </div>
        <span className="font-semibold text-slate-900 text-lg">FairLens</span>
        <span className="hidden sm:inline text-xs bg-primary-100 text-primary-700 px-2 py-0.5 rounded-full font-medium">Beta</span>
      </Link>

      <div className="flex items-center gap-3">
        {user && (
          <>
            <div className="hidden sm:flex items-center gap-2 text-sm text-slate-600">
              <User size={16} />
              <span>{user.displayName || user.email}</span>
            </div>
            <button
              onClick={signOut}
              className="flex items-center gap-1.5 text-sm text-slate-500 hover:text-slate-800 hover:bg-slate-100 px-3 py-1.5 rounded-lg transition-colors"
            >
              <LogOut size={16} />
              <span className="hidden sm:inline">Sign out</span>
            </button>
          </>
        )}
      </div>
    </header>
  )
}
