import { NavLink } from 'react-router-dom'
import { ShieldCheckIcon, MagnifyingGlassIcon, ClockIcon, ChartBarIcon } from '@heroicons/react/24/outline'
import { motion } from 'framer-motion'

const nav = [
  { to: '/', label: 'Dashboard', icon: ChartBarIcon },
  { to: '/scan', label: 'Scan Email', icon: MagnifyingGlassIcon },
  { to: '/history', label: 'History', icon: ClockIcon },
]

export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <div className="min-h-screen bg-cyber-bg bg-grid flex">
      {/* Sidebar */}
      <aside className="w-64 bg-cyber-card border-r border-cyber-border flex flex-col shrink-0">
        {/* Logo */}
        <div className="p-6 border-b border-cyber-border">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-cyber-accent/10 rounded-lg">
              <ShieldCheckIcon className="w-7 h-7 text-cyber-accent" />
            </div>
            <div>
              <h1 className="font-bold text-white text-sm leading-tight">PhishGuard</h1>
              <p className="text-cyber-text text-xs">AI Detector</p>
            </div>
          </div>
        </div>

        {/* Nav */}
        <nav className="flex-1 p-4 space-y-1">
          {nav.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              end={to === '/'}
              className={({ isActive }) =>
                `flex items-center gap-3 px-4 py-3 rounded-lg text-sm font-medium transition-all duration-200 ${
                  isActive
                    ? 'bg-cyber-accent/10 text-cyber-accent border border-cyber-accent/20'
                    : 'text-cyber-text hover:text-white hover:bg-cyber-border'
                }`
              }
            >
              <Icon className="w-5 h-5" />
              {label}
            </NavLink>
          ))}
        </nav>

        {/* Footer */}
        <div className="p-4 border-t border-cyber-border">
          <div className="flex items-center gap-2">
            <span className="w-2 h-2 rounded-full bg-cyber-green animate-pulse" />
            <span className="text-xs text-cyber-text">System Online</span>
          </div>
        </div>
      </aside>

      {/* Main */}
      <main className="flex-1 overflow-auto">
        <motion.div
          initial={{ opacity: 0, y: 8 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.3 }}
          className="p-8"
        >
          {children}
        </motion.div>
      </main>
    </div>
  )
}
