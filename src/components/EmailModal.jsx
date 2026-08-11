import { useState } from 'react'
import { Send, Loader2, CheckCircle2, Mail } from 'lucide-react'
import Modal from './Modal'
import { useApp } from '../context/AppContext'

// Confirmation modal for sending a single email to a lead.
export default function EmailModal({ lead, onClose }) {
  const { sendEmail, addToast } = useApp()
  const [sending, setSending] = useState(false)
  const [done, setDone] = useState(false)

  if (!lead) return null

  const handleSend = async () => {
    setSending(true)
    try {
      await sendEmail(lead.id)
      setDone(true)
      addToast('Email sent successfully.')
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
      open={!!lead}
      onClose={handleClose}
      title={done ? 'Email sent' : 'Send Email'}
      subtitle={done ? undefined : 'Confirm the recipient before sending'}
      maxWidth="max-w-md"
    >
      {done ? (
        <div className="py-4 text-center">
          <CheckCircle2 className="mx-auto h-12 w-12 text-emerald-500" />
          <p className="mt-3 text-base font-semibold text-slate-900">Email sent successfully.</p>
          <p className="mt-1 text-sm text-slate-500">Your message was queued to {lead.email}.</p>
          <button onClick={handleClose} className="btn-primary mt-6 w-full">
            Done
          </button>
        </div>
      ) : sending ? (
        <div className="flex flex-col items-center py-6 text-center">
          <Loader2 className="h-8 w-8 animate-spin text-teal-600" />
          <p className="mt-3 text-sm font-medium text-slate-700">Sending email...</p>
        </div>
      ) : (
        <div>
          <div className="flex items-start gap-3 rounded-xl bg-slate-50 px-4 py-3.5">
            <div className="rounded-lg bg-teal-50 p-2 text-teal-600">
              <Mail className="h-4 w-4" />
            </div>
            <div className="min-w-0">
              <p className="text-xs font-medium uppercase tracking-wider text-slate-500">
                Send email to
              </p>
              <p className="mt-0.5 truncate text-sm font-semibold text-slate-900">{lead.email}</p>
              <p className="mt-0.5 text-xs text-slate-500">
                Recipient: {lead.business} · Subject: Handcrafted Singing Bowl Export Catalog
              </p>
            </div>
          </div>
          <div className="mt-6 flex justify-end gap-3">
            <button onClick={handleClose} className="btn-secondary">
              Cancel
            </button>
            <button onClick={handleSend} className="btn-primary">
              <Send className="h-4 w-4" />
              Send Email
            </button>
          </div>
        </div>
      )}
    </Modal>
  )
}
