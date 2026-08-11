import { useState } from 'react'
import { Send, Trash2, SearchX, CheckCircle2, ChevronRight } from 'lucide-react'
import { useApp } from '../context/AppContext'
import EmailModal from './EmailModal'
import BulkEmailModal from './BulkEmailModal'
import LeadDetailsModal from './LeadDetailsModal'
import ConfirmModal from './ConfirmModal'

// Leads table with row selection, per-row actions, and the empty state.
export default function LeadsTable() {
  const { leads, selectedIds, toggleSelect, toggleSelectAll, deleteLead, addToast } = useApp()
  const [emailTarget, setEmailTarget] = useState(null)
  const [bulkOpen, setBulkOpen] = useState(false)
  const [detailLead, setDetailLead] = useState(null)
  const [deleteTarget, setDeleteTarget] = useState(null)
  const [deleting, setDeleting] = useState(false)

  const allSelected = leads.length > 0 && selectedIds.length === leads.length
  const hasSelection = selectedIds.length > 0

  const handleDelete = async () => {
    if (!deleteTarget) return
    setDeleting(true)
    try {
      await deleteLead(deleteTarget.id)
      addToast('Lead deleted successfully.')
      setDeleteTarget(null)
    } catch (error) {
      addToast(error?.message || 'Something went wrong.', 'error')
    } finally {
      setDeleting(false)
    }
  }

  if (leads.length === 0) {
    return (
      <section className="card flex flex-col items-center justify-center px-6 py-16 text-center">
        <div className="rounded-2xl bg-slate-100 p-4">
          <SearchX className="h-10 w-10 text-slate-400" />
        </div>
        <h3 className="mt-4 text-lg font-semibold text-slate-900">No leads found</h3>
        <p className="mt-1 max-w-sm text-sm text-slate-500">
          Start by searching for businesses using the search form above.
        </p>
      </section>
    )
  }

  return (
    <>
      <section className="card overflow-hidden">
        {/* Toolbar */}
        <div className="flex flex-wrap items-center gap-x-4 gap-y-3 border-b border-slate-100 px-5 py-4">
          <label className="flex cursor-pointer items-center gap-2 text-sm font-medium text-slate-700">
            <input
              type="checkbox"
              checked={allSelected}
              onChange={() => toggleSelectAll(leads.map((lead) => lead.id))}
              className="h-4 w-4 cursor-pointer accent-teal-600"
            />
            Select All
          </label>

          {hasSelection ? (
            <span className="text-sm text-slate-500">
              <span className="font-semibold text-teal-700">Selected: {selectedIds.length} leads</span>
            </span>
          ) : (
            <span className="text-sm text-slate-400">Select leads to send bulk email</span>
          )}

          {hasSelection && (
            <button
              onClick={() => setBulkOpen(true)}
              className="ml-auto inline-flex cursor-pointer items-center gap-1.5 rounded-lg bg-teal-600 px-3.5 py-2 text-xs font-semibold text-white shadow-sm transition-colors hover:bg-teal-700"
            >
              <Send className="h-3.5 w-3.5" />
              Send Bulk Email
            </button>
          )}
        </div>

        {/* Table */}
        <div className="thin-scroll overflow-x-auto">
          <table className="w-full min-w-[1024px] text-left text-sm">
            <thead>
              <tr className="border-b border-slate-100 bg-slate-50 text-[11px] uppercase tracking-wider text-slate-500">
                <th className="w-12 px-5 py-3 font-semibold">
                  <span className="sr-only">Select</span>
                </th>
                <th className="px-3 py-3 font-semibold">Business</th>
                <th className="px-3 py-3 font-semibold">Owner</th>
                <th className="px-3 py-3 font-semibold">Email</th>
                <th className="px-3 py-3 font-semibold">Phone</th>
                <th className="px-3 py-3 font-semibold">Country</th>
                <th className="px-3 py-3 font-semibold">Source</th>
                <th className="px-3 py-3 font-semibold">Score</th>
                <th className="px-3 py-3 font-semibold">Contacted</th>
                <th className="px-3 py-3 font-semibold">Mail</th>
                <th className="px-3 py-3 font-semibold">Delete</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {leads.map((lead) => {
                const isSelected = selectedIds.includes(lead.id)
                return (
                  <tr
                    key={lead.id}
                    className={`transition-colors hover:bg-slate-50/80 ${isSelected ? 'bg-teal-50/40' : ''}`}
                  >
                    <td className="px-5 py-3.5">
                      <input
                        type="checkbox"
                        checked={isSelected}
                        onChange={() => toggleSelect(lead.id)}
                        className="h-4 w-4 cursor-pointer accent-teal-600"
                      />
                    </td>
                    <td className="px-3 py-3.5">
                      <button
                        onClick={() => setDetailLead(lead)}
                        className="group inline-flex cursor-pointer items-center gap-1 font-semibold text-slate-900 transition-colors hover:text-teal-700"
                      >
                        {lead.business}
                        <ChevronRight className="h-3.5 w-3.5 text-slate-300 transition-transform group-hover:translate-x-0.5 group-hover:text-teal-500" />
                      </button>
                    </td>
                    <td className="px-3 py-3.5 text-slate-600">{lead.owner}</td>
                    <td className="px-3 py-3.5 text-slate-600">{lead.email}</td>
                    <td className="px-3 py-3.5 whitespace-nowrap text-slate-600">{lead.phone}</td>
                    <td className="px-3 py-3.5">
                      <span className="rounded-md bg-slate-100 px-2 py-0.5 text-xs font-medium text-slate-600">
                        {lead.country}
                      </span>
                    </td>
                    <td className="px-3 py-3.5 font-mono text-xs text-slate-500">{lead.source}</td>
                    <td className="px-3 py-3.5">
                      <span className="rounded-full bg-emerald-50 px-2 py-0.5 text-xs font-semibold text-emerald-700">
                        {lead.score}
                      </span>
                    </td>
                    <td className="px-3 py-3.5">
                      <span
                        className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-semibold ${
                          lead.contacted
                            ? 'bg-emerald-50 text-emerald-700'
                            : 'bg-slate-100 text-slate-500'
                        }`}
                      >
                        {lead.contacted && <CheckCircle2 className="h-3.5 w-3.5" />}
                        {lead.contacted ? 'Yes' : 'No'}
                      </span>
                    </td>
                    <td className="px-3 py-3.5">
                      <button
                        onClick={() => setEmailTarget(lead)}
                        className="inline-flex cursor-pointer items-center gap-1.5 rounded-lg bg-teal-50 px-2.5 py-1.5 text-xs font-semibold text-teal-700 transition-colors hover:bg-teal-600 hover:text-white"
                      >
                        <Send className="h-3.5 w-3.5" />
                        Send
                      </button>
                    </td>
                    <td className="px-3 py-3.5">
                      <button
                        onClick={() => setDeleteTarget(lead)}
                        className="inline-flex cursor-pointer items-center gap-1.5 rounded-lg bg-red-50 px-2.5 py-1.5 text-xs font-semibold text-red-600 transition-colors hover:bg-red-600 hover:text-white"
                      >
                        <Trash2 className="h-3.5 w-3.5" />
                        Delete
                      </button>
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      </section>

      <EmailModal lead={emailTarget} onClose={() => setEmailTarget(null)} />
      <BulkEmailModal open={bulkOpen} onClose={() => setBulkOpen(false)} />
      <LeadDetailsModal
        lead={detailLead}
        onClose={() => setDetailLead(null)}
        onSendEmail={(lead) => {
          setDetailLead(null)
          setEmailTarget(lead)
        }}
      />
      <ConfirmModal
        open={!!deleteTarget}
        onClose={() => setDeleteTarget(null)}
        onConfirm={handleDelete}
        loading={deleting}
        loadingLabel="Deleting..."
        title="Delete Lead"
        message="Are you sure you want to delete this lead?"
        confirmLabel="Delete"
      >
        <p className="mt-4 text-sm text-slate-500">
          This will permanently remove{' '}
          <span className="font-semibold text-slate-700">{deleteTarget?.business}</span> from your
          leads. This action cannot be undone.
        </p>
      </ConfirmModal>
    </>
  )
}
