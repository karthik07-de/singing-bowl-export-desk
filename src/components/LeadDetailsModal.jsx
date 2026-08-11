import { User, Mail, Phone, MapPin, Globe, Hash, Send, Building2 } from 'lucide-react'
import Modal from './Modal'

function DetailItem({ icon: Icon, label, value }) {
  return (
    <div className="flex items-start gap-3 rounded-xl bg-slate-50 px-4 py-3">
      <div className="mt-0.5 rounded-lg bg-white p-1.5 text-teal-600 shadow-sm">
        <Icon className="h-4 w-4" />
      </div>
      <div className="min-w-0">
        <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-400">{label}</p>
        <p className="mt-0.5 truncate text-sm font-medium text-slate-800" title={value}>
          {value}
        </p>
      </div>
    </div>
  )
}

// Full lead details modal. `onSendEmail` receives the lead so the caller can
// hand off to the send-email flow.
export default function LeadDetailsModal({ lead, onClose, onSendEmail }) {
  if (!lead) return null

  return (
    <Modal open={!!lead} onClose={onClose} title={lead.business} subtitle="Lead details" maxWidth="max-w-lg">
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
        <DetailItem icon={User} label="Owner" value={lead.owner} />
        <DetailItem icon={Mail} label="Email" value={lead.email} />
        <DetailItem icon={Phone} label="Phone" value={lead.phone} />
        <DetailItem icon={MapPin} label="Country" value={lead.country} />
        <DetailItem icon={Globe} label="Website" value={lead.website || '-'} />
        <DetailItem icon={Hash} label="Source" value={lead.source} />
      </div>

      <div className="mt-4 grid grid-cols-2 gap-3">
        <div className="rounded-xl bg-emerald-50 px-4 py-3.5">
          <p className="text-[11px] font-semibold uppercase tracking-wider text-emerald-600">
            Lead Score
          </p>
          <p className="mt-1 text-2xl font-bold text-emerald-700">{lead.score}</p>
        </div>
        <div className="rounded-xl bg-slate-50 px-4 py-3.5">
          <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-400">
            Contacted
          </p>
          <p
            className={`mt-1.5 text-sm font-semibold ${
              lead.contacted ? 'text-emerald-600' : 'text-slate-500'
            }`}
          >
            {lead.contacted ? 'Yes' : 'No'}
          </p>
        </div>
      </div>

      <div className="mt-6 flex flex-col-reverse justify-end gap-3 sm:flex-row">
        <button onClick={onClose} className="btn-secondary">
          Close
        </button>
        <button onClick={() => onSendEmail(lead)} className="btn-primary">
          <Send className="h-4 w-4" />
          Send Email
        </button>
      </div>
    </Modal>
  )
}
