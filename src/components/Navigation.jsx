import { useState } from 'react'
import { NavLink } from 'react-router-dom'
import { LayoutDashboard, Users, Send, Settings, Menu, X } from 'lucide-react'

const LINKS = [
  { to: '/', label: 'Dashboard', icon: LayoutDashboard, end: true },
  { to: '/leads', label: 'Leads', icon: Users },
  { to: '/campaign', label: 'Campaign', icon: Send },
  { to: '/settings', label: 'Settings', icon: Settings },
]

const desktopClass = ({ isActive }) =>
  `relative flex items-center gap-2 rounded-lg px-3.5 py-2 text-sm font-medium transition-colors ${
    isActive ? 'bg-teal-50 text-teal-700' : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900'
  }`

const mobileClass = ({ isActive }) =>
  `flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors ${
    isActive ? 'bg-teal-50 text-teal-700' : 'text-slate-600 hover:bg-slate-50 hover:text-slate-900'
  }`

// Primary navigation: horizontal pills on desktop, hamburger menu on mobile.
export default function Navigation() {
  const [open, setOpen] = useState(false)
  const close = () => setOpen(false)

  return (
    <nav className="border-b border-slate-200/80 bg-white">
      <div className="mx-auto flex max-w-7xl items-center px-4 sm:px-6">
        {/* Desktop */}
        <div className="hidden items-center gap-1 py-2 md:flex">
          {LINKS.map(({ to, label, icon: Icon, end }) => (
            <NavLink key={to} to={to} end={end} className={desktopClass}>
              <Icon className="h-4 w-4" />
              {label}
            </NavLink>
          ))}
        </div>

        {/* Mobile toggle */}
        <div className="flex w-full items-center justify-between py-2 md:hidden">
          <span className="text-sm font-semibold text-slate-700">Menu</span>
          <button
            onClick={() => setOpen((prev) => !prev)}
            className="cursor-pointer rounded-lg p-2 text-slate-600 transition hover:bg-slate-100"
            aria-label="Toggle navigation menu"
            aria-expanded={open}
          >
            {open ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
          </button>
        </div>
      </div>

      {/* Mobile menu */}
      {open && (
        <div className="border-t border-slate-100 bg-white md:hidden">
          <div className="mx-auto max-w-7xl space-y-1 px-4 py-3 sm:px-6">
            {LINKS.map(({ to, label, icon: Icon, end }) => (
              <NavLink key={to} to={to} end={end} className={mobileClass} onClick={close}>
                <Icon className="h-5 w-5" />
                {label}
              </NavLink>
            ))}
          </div>
        </div>
      )}
    </nav>
  )
}
