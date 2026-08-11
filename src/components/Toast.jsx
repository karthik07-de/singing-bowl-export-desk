import { CheckCircle2, XCircle, Info, X } from 'lucide-react'
import { useApp } from '../context/AppContext'

const ICONS = { success: CheckCircle2, error: XCircle, info: Info }
const ICON_COLOR = { success: 'text-emerald-500', error: 'text-red-500', info: 'text-sky-500' }
const BORDER = { success: 'border-emerald-100', error: 'border-red-100', info: 'border-sky-100' }

// Toast container — rendered once at app root, reads toasts from context.
export default function Toast() {
  const { toasts, removeToast } = useApp()

  if (toasts.length === 0) return null

  return (
    <div className="pointer-events-none fixed inset-x-4 top-4 z-[100] flex flex-col items-end gap-2.5 sm:inset-x-auto sm:right-6">
      {toasts.map((toast) => {
        const Icon = ICONS[toast.type] || Info
        return (
          <div
            key={toast.id}
            className={`pointer-events-auto flex w-full max-w-sm items-start gap-3 rounded-xl border bg-white p-4 shadow-lg animate-toast-in ${BORDER[toast.type] || BORDER.info}`}
            role="status"
          >
            <Icon className={`mt-0.5 h-5 w-5 shrink-0 ${ICON_COLOR[toast.type] || ICON_COLOR.info}`} />
            <p className="flex-1 text-sm font-medium text-slate-800">{toast.message}</p>
            <button
              onClick={() => removeToast(toast.id)}
              className="shrink-0 cursor-pointer text-slate-300 transition hover:text-slate-500"
              aria-label="Dismiss notification"
            >
              <X className="h-4 w-4" />
            </button>
          </div>
        )
      })}
    </div>
  )
}
