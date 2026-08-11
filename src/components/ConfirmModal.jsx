import { AlertTriangle, Loader2 } from 'lucide-react'
import Modal from './Modal'

// Generic confirmation dialog with optional warning box and async loading state.
export default function ConfirmModal({
  open,
  onClose,
  onConfirm,
  title = 'Are you sure?',
  message,
  warning,
  children,
  confirmLabel = 'Confirm',
  loadingLabel = 'Working...',
  danger = true,
  loading = false,
}) {
  return (
    <Modal open={open} onClose={onClose} title={title}>
      <div className="flex items-start gap-3">
        <div
          className={`mt-0.5 shrink-0 rounded-full p-2 ${danger ? 'bg-red-50 text-red-500' : 'bg-amber-50 text-amber-500'}`}
        >
          <AlertTriangle className="h-5 w-5" />
        </div>
        <p className="text-sm text-slate-600">{message}</p>
      </div>

      {warning && (
        <div className="mt-4 rounded-xl border border-amber-100 bg-amber-50 px-4 py-3 text-sm text-amber-800">
          {warning}
        </div>
      )}

      {children}

      <div className="mt-6 flex justify-end gap-3">
        <button onClick={onClose} disabled={loading} className="btn-secondary">
          Cancel
        </button>
        <button onClick={onConfirm} disabled={loading} className={danger ? 'btn-danger' : 'btn-primary'}>
          {loading && <Loader2 className="h-4 w-4 animate-spin" />}
          {loading ? loadingLabel : confirmLabel}
        </button>
      </div>
    </Modal>
  )
}
