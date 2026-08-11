import { Download, RotateCcw } from 'lucide-react'
import { useApp } from '../context/AppContext'
import { exportLeadsToCsv } from '../utils/csv'

// Top app header: brand, tagline, and the global Export CSV / Reset Database actions.
export default function Header({ onReset }) {
  const { leads, addToast } = useApp()

  const handleExport = () => {
    if (leads.length === 0) {
      addToast('No leads to export yet.', 'info')
      return
    }
    exportLeadsToCsv(leads)
    addToast('CSV exported successfully.')
  }

  return (
    <header className="border-b border-slate-200/80 bg-white/95 backdrop-blur">
      <div className="mx-auto flex max-w-7xl items-center justify-between gap-3 px-4 py-3 sm:px-6">
        <div className="flex min-w-0 items-center gap-3">
          <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-gradient-to-br from-amber-400 to-amber-600 text-lg font-extrabold text-white shadow-md shadow-amber-500/25">
            SB
          </div>
          <div className="min-w-0">
            <h1 className="truncate text-base font-bold text-slate-900 sm:text-lg">
              Singing Bowl Export Desk
            </h1>
            <p className="hidden truncate text-xs text-slate-500 md:block">
              Find real business emails, manage buyer leads, and send focused catalog outreach from
              one clean dashboard.
            </p>
          </div>
        </div>

        <div className="flex shrink-0 items-center gap-2">
          <button
            onClick={handleExport}
            className="btn-secondary px-3 py-2 text-xs sm:px-4 sm:py-2.5 sm:text-sm"
          >
            <Download className="h-4 w-4" />
            <span className="hidden sm:inline">Export CSV</span>
            <span className="sm:hidden">CSV</span>
          </button>
          <button
            onClick={onReset}
            className="inline-flex cursor-pointer items-center justify-center gap-2 rounded-lg border border-red-200 bg-white px-3 py-2 text-xs font-semibold text-red-600 shadow-sm transition-colors duration-150 hover:bg-red-50 focus:outline-none focus:ring-2 focus:ring-red-200 focus:ring-offset-1 sm:px-4 sm:py-2.5 sm:text-sm"
          >
            <RotateCcw className="h-4 w-4" />
            <span className="hidden sm:inline">Reset Database</span>
            <span className="sm:hidden">Reset</span>
          </button>
        </div>
      </div>
    </header>
  )
}
