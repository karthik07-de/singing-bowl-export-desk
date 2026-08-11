import { useState } from 'react'
import { Send, Loader2, CheckCircle2, Users } from 'lucide-react'
import Modal from './Modal'
import { useApp } from '../context/AppContext'

// Confirmation modal for sending the campaign to all selected leads.
export default function BulkEmailModal({ open, onClose }) {
  const { selectedIds, sendBulkEmail, clearSelection, addToast } = useApp()
  const [sending, setSending] = useState(false)
  const [done, setDone] = useState(false)
  const [sentCount, setSentCount] = useState(0)
  const count = selectedIds.length

  const handleConfirm = async () => {
    setSending(true)
    try {
      const sent = await sendBulkEmail(selectedIds)
      setSentCount(sent)
      setDone(true)
      clearSelection()
      addToast('Campaign completed successfully.')
    } catch (error) {
      addToast(error?.message || 'Something went wrong.', 'error')
    } finally {
      setSending(false)
    }
  }

  const handleClose = () => {
    if (sending) return
    onClose()
    setDone(false)
  }

  return (
    <Modal
      open={open}
      onClose={handleClose}
      title={done ? 'Campaign sent' : 'Send Campaign'}
      subtitle={done ? undefined : `Bulk email to ${count} selected lead${count === 1 ? '' : 's'}`}
      maxWidth="max-w-md"
    >
      {done ? (
        <div className="py-4 text-center">
          <CheckCircle2 className="mx-auto h-12 w-12 text-emerald-500" />
          <p className="mt-3 text-base font-semibold text-slate-900">Campaign completed successfully.</p>
          <p className="mt-1 text-sm text-slate-500">
            Your catalog campaign was sent to {sentCount} lead{sentCount === 1 ? '' : 's'}.
          </p>
          <button onClick={handleClose} className="btn-primary mt-6 w-full">
            Done
          </button>
        </div>
      ) : sending ? (
        <div className="flex flex-col items-center py-6 text-center">
          <Loader2 className="h-8 w-8 animate-spin text-teal-600" />
          <p className="mt-3 text-sm font-medium text-slate-700">Sending emails...</p>
          <div className="mt-4 h-1.5 w-full max-w-xs overflow-hidden rounded-full bg-slate-100">
            <div className="h-full w-1/3 animate-progress rounded-full bg-teal-500" />
          </div>
          <p className="mt-2 text-xs text-slate-400">Do not close this window</p>
        </div>
      ) : (
        <div>
          <div className="flex items-start gap-3 rounded-xl bg-slate-50 px-4 py-3.5">
            <div className="rounded-lg bg-teal-50 p-2 text-teal-600">
              <Users className="h-4 w-4" />
            </div>
            <p className="text-sm text-slate-600">
              You are about to send this campaign to{' '}
              <span className="font-semibold text-slate-900">
                {count} lead{count === 1 ? '' : 's'}
              </span>
              . Emails will be sent individually to each selected business.
            </p>
          </div>
          <div className="mt-6 flex justify-end gap-3">
            <button onClick={handleClose} className="btn-secondary">
              Cancel
            </button>
            <button onClick={handleConfirm} className="btn-primary">
              <Send className="h-4 w-4" />
              Send Campaign
            </button>
          </div>
        </div>
      )}
    </Modal>
  )
}
